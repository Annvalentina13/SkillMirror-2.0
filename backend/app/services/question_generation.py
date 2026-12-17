"""Shared Groq question generation service."""

import json

from pydantic import ValidationError

from app.core.config import Settings, get_settings

from app.schemas.assessment import QuestionRequest

from app.schemas.generated_question import (
    GeneratedAssessmentBatch,
    GeneratedInterviewBatch,
    GeneratedAssessmentQuestion,
    GeneratedInterviewQuestion,
    QuestionType,
    normalize_text,
)

from app.services.providers.groq import (
    GroqProvider,
    GroqError,
)

from app.services.question_prompts import (
    ASSESSMENT_SYSTEM_PROMPT,
    INTERVIEW_SYSTEM_PROMPT,
)


BATCH_SIZE = 5
MAX_ATTEMPTS_PER_BATCH = 2
MAX_SKILL_LENGTH = 150


class QuestionGenerationError(RuntimeError):
    """Question generation could not be completed."""


def prepare_skills(
    skills: list[str],
) -> list[str]:

    result = []
    seen = set()

    for skill in skills:

        cleaned = " ".join(skill.split())

        if not cleaned:
            continue

        if len(cleaned) > MAX_SKILL_LENGTH:
            raise ValueError(
                "Skill names cannot exceed 150 characters."
            )

        normalized = normalize_text(cleaned)

        if normalized not in seen:
            result.append(cleaned)
            seen.add(normalized)

    return result


def parse_json_response(answer: str) -> dict:

    content = answer.strip()

    if content.startswith("```"):

        lines = content.splitlines()

        if len(lines) < 3 or lines[-1].strip() != "```":
            raise QuestionGenerationError(
                "Incomplete JSON response."
            )

        content = "\n".join(lines[1:-1])

    try:
        data = json.loads(content)

    except json.JSONDecodeError:
        raise QuestionGenerationError(
            "AI provider returned invalid JSON."
        ) from None

    if not isinstance(data, dict):
        raise QuestionGenerationError(
            "Expected a JSON object."
        )

    return data


class QuestionGenerationService:

    def __init__(
        self,
        settings: Settings | None = None,
        provider: GroqProvider | None = None,
    ):

        self.settings = settings or get_settings()

        self.provider = (
            provider or GroqProvider(self.settings)
        )

    async def generate(
        self,
        request: QuestionRequest,
        question_type: QuestionType,
    ) -> list[
        GeneratedAssessmentQuestion
        | GeneratedInterviewQuestion
    ]:

        if question_type not in (
            "assessment",
            "interview",
        ):
            raise ValueError("Unsupported question type.")

        skills = prepare_skills(request.skills)

        if not skills:
            raise ValueError(
                "Select at least one skill for AI generation."
            )

        allowed_skills = {
            normalize_text(skill)
            for skill in skills
        }

        system_prompt = (
            ASSESSMENT_SYSTEM_PROMPT
            if question_type == "assessment"
            else INTERVIEW_SYSTEM_PROMPT
        )

        batch_schema = (
            GeneratedAssessmentBatch
            if question_type == "assessment"
            else GeneratedInterviewBatch
        )

        results = []
        seen_prompts = set()

        while len(results) < request.count:

            target = min(
                BATCH_SIZE,
                request.count - len(results),
            )

            for _ in range(MAX_ATTEMPTS_PER_BATCH):

                user_prompt = json.dumps(
                    {
                        "skills": skills,
                        "difficulty": request.difficulty,
                        "count": target,
                        "avoid_questions": [
                            q.prompt for q in results
                        ],
                    },
                    ensure_ascii=False,
                )

                try:

                    completion = (
                        await self.provider.generate_completion(
                            system_prompt,
                            user_prompt,
                        )
                    )

                    if completion.truncated:
                        raise QuestionGenerationError(
                            "AI response was truncated."
                        )

                    data = parse_json_response(
                        completion.answer
                    )

                    batch = batch_schema.model_validate(
                        data
                    )

                    if len(batch.questions) != target:
                        raise QuestionGenerationError(
                            "Incorrect question quantity."
                        )

                    candidates = []
                    batch_seen = set()

                    for question in batch.questions:

                        if (
                            normalize_text(question.skill)
                            not in allowed_skills
                        ):
                            raise QuestionGenerationError(
                                "Unexpected generated skill."
                            )

                        if (
                            request.difficulty != "all"
                            and question.difficulty
                            != request.difficulty
                        ):
                            raise QuestionGenerationError(
                                "Incorrect question difficulty."
                            )

                        normalized = normalize_text(
                            question.prompt
                        )

                        if (
                            normalized in seen_prompts
                            or normalized in batch_seen
                        ):
                            raise QuestionGenerationError(
                                "Duplicate generated question."
                            )

                        batch_seen.add(normalized)
                        candidates.append(question)

                    results.extend(candidates)
                    seen_prompts.update(batch_seen)

                    break

                except (
                    ValidationError,
                    QuestionGenerationError,
                ):
                    continue

                except GroqError:
                    raise QuestionGenerationError(
                        "AI question provider unavailable."
                    ) from None

            else:
                raise QuestionGenerationError(
                    "Unable to generate a valid question batch."
                )

        return results
