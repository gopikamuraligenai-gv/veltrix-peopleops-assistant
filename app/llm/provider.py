
import os

from dotenv import load_dotenv
from openai import OpenAI


load_dotenv()


class LLMProvider:

    def __init__(self):
        self.provider = os.getenv("LLM_PROVIDER", "openai").lower()

        if self.provider != "openai":
            raise ValueError(
                f"Unsupported LLM provider: {self.provider}"
            )

        self.api_key = os.getenv("OPENAI_API_KEY")
        self.model = os.getenv(
            "OPENAI_MODEL",
            "gpt-4.1-mini"
        )

        self.client = None

        if self.api_key:
            self.client = OpenAI(api_key=self.api_key)

    def generate_response(
        self,
        system_prompt: str,
        user_prompt: str
    ) -> str:

        if self.client is None:
            raise RuntimeError(
                "OPENAI_API_KEY is not configured."
            )

        response = self.client.chat.completions.create(
            model=self.model,
            messages=[
                {
                    "role": "system",
                    "content": system_prompt
                },
                {
                    "role": "user",
                    "content": user_prompt
                }
            ],
            temperature=0.2
        )

        return response.choices[0].message.content or ""

    def generate_with_tools(self, messages, tools):
        """
        Send conversation messages and available tools to OpenAI.
        OpenAI may return either a normal answer or a tool call.
        """

        if self.client is None:
            raise RuntimeError("OPENAI_API_KEY is not configured.")

        response = self.client.chat.completions.create(
            model=self.model,
            messages=messages,
            tools=tools,
            tool_choice="auto",
            temperature=0.2,
        )

        return response.choices[0].message
