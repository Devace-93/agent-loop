# agent-loop

A hand-written agent loop on the Claude Messages API. Python, no framework.

I built this to understand what an "agent" is underneath the libraries: a `while` loop, a list of messages, and a dictionary of functions.

## What it does

The program asks Claude a math question and gives it three tools: `add`, `multiply` and `divide`. Claude decides which tools to call and in what order. The program runs them and sends the results back until Claude has a final answer.

```
$ uv run agent-loop
tool_use
tool_use
end_turn
{'result': 35, 'explanation': 'First, 3 + 4 = 7 using the add tool. Then, 7 * 5 = 35 using the multiply tool.'}
35 <class 'int'>
```

## How it works

1. Send the conversation and the tool definitions to the model.
2. Read `stop_reason`:
   - `end_turn`: the model is done, so leave the loop.
   - `tool_use`: the model wants one or more tools run.
   - anything else: stop with an error.
3. Run each requested tool and collect one `tool_result` per request, matched by `tool_use_id`.
4. Append the model's message and the results to the conversation, then go back to step 1.

The model has no memory between calls. The `messages` list is the only state, and the program owns it.

## Features

- Loop driven by `stop_reason`, capped at `MAX_TURNS` (10) so a runaway loop cannot burn credits.
- Tools dispatched by name from a dictionary, so adding a tool does not change the loop.
- Tool failures and unknown tools go back to the model as `is_error` results instead of crashing the program.
- Final answer as JSON that follows a schema (`output_config` with `json_schema`).

## What I learned

- The model never runs anything. It asks, and my program does the work.
- Independent steps arrive together in one response. Dependent steps take one turn each.
- A correct-looking answer does not prove the agent worked. I forgot to register `divide`, a broad `except` hid the `KeyError`, and the model still explained division by zero convincingly without the tool ever running. Printing tool errors locally made the bug visible.

### Python, coming from JavaScript

This was also my first real Python program. The differences that tripped me up:

- Objects and dictionaries are not interchangeable: `block.type` for an object attribute, `block.input["a"]` for a dictionary key.
- Indentation is the block structure. There are no braces, so one wrong indent moved my code inside the loop.
- There is no `number` type. `json.loads` gives an `int` for `35` and a `float` for `35.0`.
- Logical operators are the words `and`, `or` and `not`. `&` and `|` are bitwise.
- `try` / `except` and `raise` instead of `try` / `catch` and `throw`.
- A variable assigned inside a loop still exists after it. There is no block scope.

## Run it

Requires [uv](https://docs.astral.sh/uv/) and Python 3.15.

```bash
git clone https://github.com/Devace-93/agent-loop
cd agent-loop
ant auth login   # or set ANTHROPIC_API_KEY, ant CLI: https://platform.claude.com/docs/en/cli-sdks-libraries/cli/quickstart
uv run agent-loop
```

The question is hard-coded in `src/agent_loop/__init__.py`. Change it there to try other inputs.

## Next

- An eval suite that checks the process (which tools ran, with what results), not only the final answer.
