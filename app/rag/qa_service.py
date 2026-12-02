
import json
import tiktoken

from app.rag.retriever import retrieve_documents
from app.llm.provider import LLMProvider
from app.tools.tool_registry import TOOLS, execute_tool


# Tokenizer configuration
ENCODING = tiktoken.get_encoding("cl100k_base")
MAX_CONTEXT_TOKENS = 3000


# --------------------------------------------------
# 1. Build Token-Limited Context
# --------------------------------------------------

def build_context(chunks: list) -> tuple[str, list]:

    context_parts = []
    citations = []

    for index, chunk in enumerate(chunks, start=1):

        content = chunk["content"]

        current_context = "\n\n".join(
            context_parts + [content]
        )

        current_tokens = ENCODING.encode(current_context)

        if len(current_tokens) <= MAX_CONTEXT_TOKENS:

            context_parts.append(content)

            metadata = chunk["metadata"]

            citations.append({
                "citation_id": index,
                "title": metadata["title"],
                "doc_id": metadata["doc_id"],
                "effective_date": metadata["effective_date"],
            })

        else:

            remaining = (
                MAX_CONTEXT_TOKENS
                - len(
                    ENCODING.encode(
                        "\n\n".join(context_parts)
                    )
                )
            )

            if remaining <= 0:
                break

            truncated_tokens = (
                ENCODING.encode(content)[:remaining]
            )

            truncated_content = ENCODING.decode(
                truncated_tokens
            )

            context_parts.append(truncated_content)

            metadata = chunk["metadata"]

            citations.append({
                "citation_id": index,
                "title": metadata["title"],
                "doc_id": metadata["doc_id"],
                "effective_date": metadata["effective_date"],
            })

            break

    context = "\n\n".join(context_parts)

    if len(ENCODING.encode(context)) > MAX_CONTEXT_TOKENS:
        raise ValueError(
            "LLM context exceeds the 3000-token limit."
        )

    return context, citations


# --------------------------------------------------
# 2. Answer Question Using RAG + OpenAI Tools
# --------------------------------------------------

def answer_question(query: str, employee: dict):

    if not query or not query.strip():
        raise ValueError("Question cannot be empty.")

    # Step 1: Retrieve authorized HR documents
    retrieved_chunks = retrieve_documents(
        query=query,
        employee=employee,
        n_results=10,
    )

    # Step 2: Build token-limited context
    context, citations = build_context(
        retrieved_chunks
    )

    # Step 3: System instructions
    system_prompt = """
You are Veltrix PeopleOps Assistant.

Answer employee HR questions accurately using authorized
document context and available tools.

Rules:
- Use tools for leave balance, leave requests, team leave,
  applying for leave, and cancelling leave.
- Never invent employee information or leave balances.
- Respect the employee's role and region.
- Never claim a leave application or cancellation is completed
  when it is only awaiting confirmation.
- For apply_leave and cancel_leave, explain that confirmation
  is required before the action is completed.
- Use document citations when answering from HR documents.
- If a tool returns an error, explain the error clearly.
"""

    # Step 4: User message
    user_prompt = f"""
Employee ID: {employee["employee_id"]}
Employee role: {employee["role"]}
Employee region: {employee["region"]}

Question:
{query}

Authorized HR document context:
{context}

If the question requires employee or leave data,
use the appropriate available tool.
"""

    messages = [
        {
            "role": "system",
            "content": system_prompt,
        },
        {
            "role": "user",
            "content": user_prompt,
        },
    ]

    # Step 5: Initialize LLM provider
    llm = LLMProvider()

    # Step 6: OpenAI tool-calling loop
    for _ in range(5):

        response_message = llm.generate_with_tools(
            messages=messages,
            tools=TOOLS,
        )

        # If no tool is requested, return final answer
        if not response_message.tool_calls:

            return {
                "answer": response_message.content or "",
                "citations": citations,
            }

        # Add assistant tool-call message
        messages.append(
            response_message.model_dump(
                exclude_none=True
            )
        )

        # Step 7: Execute requested tools
        for tool_call in response_message.tool_calls:

            tool_name = tool_call.function.name

            try:

                arguments = json.loads(
                    tool_call.function.arguments or "{}"
                )

                tool_result = execute_tool(
                    tool_name=tool_name,
                    arguments=arguments,
                    employee=employee,
                )

                result_content = json.dumps(
                    tool_result,
                    default=lambda value: (
                        dict(value)
                        if hasattr(value, "keys")
                        else str(value)
                    ),
                )

            except (
                ValueError,
                PermissionError,
                KeyError,
                TypeError,
            ) as error:

                result_content = json.dumps({
                    "error": str(error)
                })

            # Send tool result back to OpenAI
            messages.append({
                "role": "tool",
                "tool_call_id": tool_call.id,
                "content": result_content,
            })

    # Step 8: Prevent unlimited tool execution
    raise RuntimeError(
        "The assistant exceeded the maximum tool-calling steps."
    )
