import anthropic
import json

MAX_TURNS = 10


def main():
    tools = [
        {
            "name": "multiply",
            "description": "Multiplies two numbers together and return the product.",
            "input_schema": {
                "type": "object",
                "properties": {
                    "a": {"type": "number"},
                    "b": {"type": "number"},
                },
                "required": ["a", "b"],
            },
        },
        {
            "name": "add",
            "description": "Adds two numbers together and return the sum.",
            "input_schema": {
                "type": "object",
                "properties": {
                    "a": {"type": "number"},
                    "b": {"type": "number"},
                },
                "required": ["a", "b"],
            },
        },
        {
            "name": "divide",
            "description": "Divides two numbers together and return the quotient.",
            "input_schema": {
                "type": "object",
                "properties": {
                    "a": {"type": "number"},
                    "b": {"type": "number"},
                },
                "required": ["a", "b"],
            },
        },
    ]
    tool_functions = {"multiply": multiply, "add": add, "divide": divide}

    answer_schema = {
        "type": "object",
        "properties": {
            "result": {"type": "number"},
            "explanation": {"type": "string"},
        },
        "required": ["result", "explanation"],
        "additionalProperties": False,
    }

    client = anthropic.Anthropic()

    messages = [
        {
            "role": "user",
            "content": "What is (3 + 4) * 5? Use the tools.",
        }
    ]

    turns = 0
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
        )

        print(response.stop_reason)

        if response.stop_reason == "end_turn":
            break

        if response.stop_reason != "tool_use":
            raise RuntimeError(f"stopped early: {response.stop_reason}")

        messages.append({"role": "assistant", "content": response.content})

        toolResults = []
        for block in response.content:
            if block.type == "tool_use":
                if not block.name in tool_functions:
                    toolResults.append(
                        {
                            "type": "tool_result",
                            "tool_use_id": block.id,
                            "content": f"Error: tool {block.name} not found",
                            "is_error": True,
                        }
                    )
                    continue
                tool = tool_functions[block.name]
                try:
                    result = tool(**block.input)
                    toolResults.append(
                        {
                            "type": "tool_result",
                            "tool_use_id": block.id,
                            "content": str(result),
                        }
                    )
                except Exception as error:
                    print(f"tool error: {error!r}")
                    toolResults.append(
                        {
                            "type": "tool_result",
                            "tool_use_id": block.id,
                            "content": f"Error: {error}",
                            "is_error": True,
                        }
                    )
        messages.append({"role": "user", "content": toolResults})

    for block in response.content:
        if block.type == "text":
            data = json.loads(block.text)

    print(data)
    print(data["result"], type(data["result"]))


def multiply(a: float, b: float) -> float:
    return a * b


def add(a: float, b: float) -> float:
    return a + b


def divide(a: float, b: float) -> float:
    return a / b
