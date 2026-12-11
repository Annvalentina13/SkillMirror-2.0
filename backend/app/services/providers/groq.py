import httpx

from app.core.config import Settings


GROQ_URL = (
    "https://api.groq.com/openai/v1/chat/completions"
)


class GroqError(RuntimeError):
    pass


class GroqConfigurationError(GroqError):
    pass


class GroqRateLimitError(GroqError):
    pass


class GroqUnavailableError(GroqError):
    pass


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

            answer = data["choices"][0]["message"]["content"]

            if not isinstance(answer, str):
                raise ValueError("Invalid answer.")

            answer = answer.strip()

            if not answer:
                raise ValueError("Empty answer.")

        except (
            ValueError,
            TypeError,
            KeyError,
            IndexError,
        ):

            raise GroqUnavailableError(
                "AI provider returned an invalid response."
            ) from None

        return answer[:16000]