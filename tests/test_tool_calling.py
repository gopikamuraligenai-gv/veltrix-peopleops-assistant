
import json

from types import SimpleNamespace

from app.db.database import get_employee_by_id
from app.rag import qa_service


class FakeAssistantMessage:
    def __init__(self, content=None, tool_calls=None):
        self.content = content
        self.tool_calls = tool_calls or []

    def model_dump(self, exclude_none=True):
        if not self.tool_calls:
            return {
                "role": "assistant",
                "content": self.content
            }

        return {
            "role": "assistant",
            "content": None,
            "tool_calls": [
                {
                    "id": call.id,
                    "type": "function",
                    "function": {
                        "name": call.function.name,
                        "arguments": call.function.arguments
                    }
                }
                for call in self.tool_calls
            ]
        }


class FakeLLMProvider:
    def __init__(self):
        self.call_count = 0
        self.messages_received = []

    def generate_with_tools(self, messages, tools):
        self.call_count += 1
        self.messages_received.append(messages.copy())

        if self.call_count == 1:
            tool_call = SimpleNamespace(
                id="test_tool_call_001",
                function=SimpleNamespace(
                    name="get_leave_balance",
                    arguments="{}"
                )
            )

            return FakeAssistantMessage(
                tool_calls=[tool_call]
            )

        return FakeAssistantMessage(
            content="Your leave balance is available."
        )


def test_openai_tool_calling_flow(monkeypatch):

    employee = get_employee_by_id("E2004")
    assert employee is not None

    monkeypatch.setattr(
        qa_service,
        "retrieve_documents",
        lambda **kwargs: []
    )

    fake_llm = FakeLLMProvider()

    monkeypatch.setattr(
        qa_service,
        "LLMProvider",
        lambda: fake_llm
    )

    result = qa_service.answer_question(
        query="What is my leave balance?",
        employee=employee
    )

    assert fake_llm.call_count == 2

    assert result["answer"] == "Your leave balance is available."

    second_call_messages = fake_llm.messages_received[1]

    tool_messages = [
        message for message in second_call_messages
        if message.get("role") == "tool"
    ]

    assert len(tool_messages) == 1

    tool_result = json.loads(tool_messages[0]["content"])

    assert any(
        balance["leave_type"] == "annual"
        for balance in tool_result
    )
