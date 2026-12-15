import pytest

from app.schemas.assessment import QuestionRequest, AssessmentSubmission, InterviewSubmission
from app.services.assessment import generate_assessment, evaluate_assessment, QUESTION_INDEX
from app.services.interview import generate_interview, evaluate_interview, INTERVIEW_INDEX


@pytest.mark.parametrize("count", [1, 5, 10, 25])
@pytest.mark.parametrize("generate", [generate_assessment, generate_interview])
def test_python_quantity(count, generate):
    questions = generate(QuestionRequest(skills=["Python"], count=count))
    assert len(questions) == count
    assert len({q.id for q in questions}) == count
    assert len({" ".join(q.prompt.casefold().split()) for q in questions}) == count
    assert all(q.skill == "Python" for q in questions)


@pytest.mark.parametrize("difficulty", ["beginner", "intermediate", "advanced"])
@pytest.mark.parametrize("generate", [generate_assessment, generate_interview])
def test_python_difficulty(difficulty, generate):
    questions = generate(QuestionRequest(skills=["Python"], difficulty=difficulty, count=5))
    assert len(questions) == 5
    assert all(q.difficulty == difficulty for q in questions)


@pytest.mark.parametrize("generate", [generate_assessment, generate_interview])
def test_unavailable_skill(generate):
    assert generate(QuestionRequest(skills=["no-such-skill-quantity-test"], count=25)) == []


def test_new_assessment_can_be_scored():
    q = QUESTION_INDEX["qty-py-mcq-01"]
    result = evaluate_assessment(AssessmentSubmission(answers={q["id"]: q["correct_index"]}))
    assert result.score_percent == 100


def test_new_interview_can_be_evaluated():
    q = INTERVIEW_INDEX["qty-py-int-01"]
    result = evaluate_interview(InterviewSubmission(question_id=q["id"], answer=" ".join(q["concepts"])))
    assert result.concept_coverage_percent == 100
