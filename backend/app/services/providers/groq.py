
from dataclasses import dataclass

import httpx

from app.core.config import Settings


GROQ_URL = (
    "https://api.groq.com/openai/v1/chat/completions"
)

MAX_ANSWER_CHARACTERS = 16000


class GroqError(RuntimeError):
    pass


class GroqConfigurationError(GroqError):
    pass


class GroqRateLimitError(GroqError):
    pass


class GroqUnavailableError(GroqError):
    pass


@dataclass(frozen=True, slots=True)
class GroqCompletion:

    answer: str
    finish_reason: str | None
    truncated: bool


class GroqProvider:

    def __init__(
        self,
        settings: Settings,
        transport: httpx.AsyncBaseTransport | None = None,
    ):

        self.settings = settings
        self.transport = transport

    async def generate(
        self,
        system_prompt: str,
        user_prompt: str,
    ) -> str:

        completion = await self.generate_completion(
            system_prompt,
            user_prompt,
        )

        return completion.answer

    async def generate_completion(
        self,
        system_prompt: str,
        user_prompt: str,
    ) -> GroqCompletion:

        secret = self.settings.groq_api_key

        if not secret or not secret.get_secret_value():

            raise GroqConfigurationError(
                "Groq API credentials are not configured."
            )

        headers = {
            "Authorization": (
                f"Bearer {secret.get_secret_value()}"
            ),
            "Content-Type": "application/json",
        }

        payload = {
            "model": self.settings.groq_model,
            "messages": [
                {
                    "role": "system",
                    "content": system_prompt,
                },
                {
                    "role": "user",
                    "content": user_prompt,
                },
            ],
            "temperature": 0.3,
            "max_completion_tokens": (
                self.settings.groq_max_tokens
            ),
            "stream": False,
        }

        try:

            async with httpx.AsyncClient(
                timeout=self.settings.groq_timeout,
                transport=self.transport,
                follow_redirects=False,
            ) as client:

                response = await client.post(
                    GROQ_URL,
                    headers=headers,
                    json=payload,
                )

        except httpx.RequestError:

            raise GroqUnavailableError(
                "Unable to connect to the AI provider."
            ) from None

        if response.status_code in (401, 403):

            raise GroqConfigurationError(
                "AI provider rejected its credentials."
            )

        if response.status_code == 429:

            raise GroqRateLimitError(
                "AI provider rate limit reached."
            )

        if not response.is_success:

            raise GroqUnavailableError(
                "AI provider returned an unsuccessful response."
            )

        try:

            data = response.json()

            choice = data["choices"][0]

            answer = choice["message"]["content"]

            if not isinstance(answer, str):
                raise ValueError("Invalid answer.")

            answer = answer.strip()

            if not answer:
                raise ValueError("Empty answer.")

            finish_reason = choice.get("finish_reason")

            if (
                finish_reason is not None
                and not isinstance(finish_reason, str)
            ):
                finish_reason = None

        except (
            ValueError,
            TypeError,
            KeyError,
            IndexError,
            AttributeError,
        ):

            raise GroqUnavailableError(
                "AI provider returned an invalid response."
            ) from None

        truncated = (
            finish_reason == "length"
            or len(answer) > MAX_ANSWER_CHARACTERS
        )

        return GroqCompletion(
            answer=answer[:MAX_ANSWER_CHARACTERS],
            finish_reason=finish_reason,
            truncated=truncated,
        )
