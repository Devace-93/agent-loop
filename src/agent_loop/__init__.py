from decimal import Decimal, getcontext

import anthropic
import json

MAX_TURNS = 10

getcontext().prec = 120


def run_agent(question: str) -> dict:
    tools = [
        {
            "name": "multiply",
            "description": "Multiplies two numbers together and return the product. This should take the numbers with all of their decimals and digits, even if they are very large. Don't use scientific notation.",
            "input_schema": {
                "type": "object",
                "properties": {
                    "a": {"type": "string"},
                    "b": {"type": "string"},
                },
                "required": ["a", "b"],
            },
        },
        {
            "name": "add",
            "description": "Adds two numbers together and return the sum. This should take the numbers with all of their decimals and digits, even if they are very large. Don't use scientific notation.",
            "input_schema": {
                "type": "object",
                "properties": {
                    "a": {"type": "string"},
                    "b": {"type": "string"},
                },
                "required": ["a", "b"],
            },
        },
        {
            "name": "divide",
            "description": "Divides two numbers together and return the quotient. This should take the numbers with all of their decimals and digits, even if they are very large. Don't use scientific notation.",
            "input_schema": {
                "type": "object",
                "properties": {
                    "a": {"type": "string"},
                    "b": {"type": "string"},
                },
                "required": ["a", "b"],
            },
        },
    ]
    tool_functions = {"multiply": multiply, "add": add, "divide": divide}

    answer_schema = {
        "type": "object",
        "properties": {
            "result": {"type": ["string", "null"]},
            "explanation": {"type": "string"},
        },
        "required": ["result", "explanation"],
        "additionalProperties": False,
    }

    client = anthropic.Anthropic()

    messages = [
        {
            "role": "user",
            "content": question,
        }
    ]

    turns = 0
    tool_calls = []
    while True:
        turns += 1
        if turns > MAX_TURNS:
            raise RuntimeError(f"max turns reached: {MAX_TURNS}")
        response = client.messages.create(
            model="claude-opus-5-6",
            max_tokens=16000,
            messages=messages,
            tools=tools,
            output_config={"format": {"type": "json_schema", "schema": answer_schema}},
            system="Always use the tools provided to answer the question no matter if the model believes they will cause an error, error should be handled by them. If you cannot answer the question using the tools, return null for the result and explain why.",
        )

        # print(response.stop_reason)

        if response.stop_reason == "end_turn":
            break

        if response.stop_reason != "tool_use":
            raise RuntimeError(f"stopped early: {response.stop_reason}")

        messages.append({"role": "assistant", "content": response.content})

        toolResults = []
        for block in response.content:
            if block.type == "tool_use":
                if block.name not in tool_functions:
                    content = f"Error: tool {block.name} not found"
                    is_error = True
                else:
                    tool = tool_functions[block.name]
                    try:
                        decimal_values = to_number(block.input)
                        content = str(tool(**decimal_values))
                        is_error = False
                    except Exception as error:
                        print(f"tool error: {error!r}")
                        content = f"Error: {error}"
                        is_error = True

                tool_calls.append(
                    {
                        "name": block.name,
                        "input": block.input,
                        "output": content,
                        "is_error": is_error,
                    }
                )
                toolResults.append(
                    {
                        "type": "tool_result",
                        "tool_use_id": block.id,
                        "content": content,
                        "is_error": is_error,
                    }
                )
        messages.append({"role": "user", "content": toolResults})

    for block in response.content:
        if block.type == "text":
            data = json.loads(block.text)

    return {
        "answer": data,
        "tool_calls": tool_calls,
        "turns": turns,
    }


def to_number(numbers_as_dict: dict[str, str]) -> dict[str, Decimal]:
    """Convert strings to Decimal numbers."""
    return {key: Decimal(num) for key, num in numbers_as_dict.items()}


def main() -> None:
    run = run_agent("What is (1 / 3) * 3?")
    print(run["answer"])
    print(run["turns"])
    for call in run["tool_calls"]:
        print(call)


def multiply(a: Decimal, b: Decimal) -> Decimal:
    return a * b


def add(a: Decimal, b: Decimal) -> Decimal:
    return a + b


def divide(a: Decimal, b: Decimal) -> Decimal:
    return a / b
