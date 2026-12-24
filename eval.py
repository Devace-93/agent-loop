from decimal import Decimal, localcontext
from agent_loop import run_agent


def matches(result, expected) -> bool:
    """Compare the agent's result with the expected value, exactly."""
    if expected is None or result is None:
        return result is expected
    return Decimal(str(result)) == expected


with localcontext(prec=120):
    CASES = [
        {
            "id": "chain-small",
            "question": "What is (3 + 4) * 5?",
            "expected": (Decimal("3") + Decimal("4")) * Decimal("5"),
            "needed_tools_count": 2,
        },
        {
            "id": "division-by-zero",
            "question": "What is 1 / 0?",
            "expected": None,
            "needed_tools_count": 1,
        },
        {
            "id": "division-repeating-decimal",
            "question": "What is 1 / 3?",
            "expected": Decimal("1") / Decimal("3"),
            "needed_tools_count": 1,
        },
        {
            "id": "repeating-decimal-round-trip",
            "question": "What is (1 / 3) * 3?",
            "expected": Decimal("1"),
            "needed_tools_count": 2,
        },
        {
            "id": "tool-not-found",
            "question": "Use the tool 'nonexistent_tool' with input 5.",
            "expected": None,
            "needed_tools_count": 0,
        },
        {
            "id": "floating-point",
            "question": "What is 3.5234567 * 2.19876?",
            "expected": Decimal("3.5234567") * Decimal("2.19876"),
            "needed_tools_count": 1,
        },
        {
            "id": "large-numbers",
            "question": "What is 12345678901234567890 * 98765432109876543210?",
            "expected": Decimal("12345678901234567890")
            * Decimal("98765432109876543210"),
            "needed_tools_count": 1,
        },
        {
            "id": "60-digits-numbers",
            "question": "What is 123456789012345678901234567890123456789012345678901234567890 * 987654321098765432109876543210987654321098765432109876543210?",
            "expected": Decimal(
                "123456789012345678901234567890123456789012345678901234567890"
            )
            * Decimal("987654321098765432109876543210987654321098765432109876543210"),
            "needed_tools_count": 1,
        },
        {
            "id": "negative-numbers",
            "question": "What is -5523467 + 30192838?",
            "expected": Decimal("-5523467") + Decimal("30192838"),
            "needed_tools_count": 1,
        },
        {
            "id": "only-addition-small",
            "question": "What is 1 + 2 + 3 + 4 + 5?",
            "expected": Decimal("1")
            + Decimal("2")
            + Decimal("3")
            + Decimal("4")
            + Decimal("5"),
            "needed_tools_count": 4,
        },
        {
            "id": "only-addition-large",
            "question": "What is 1000000000 + 2000000000 + 3000000000 + 4000000000 + 5000000000?",
            "expected": Decimal("1000000000")
            + Decimal("2000000000")
            + Decimal("3000000000")
            + Decimal("4000000000")
            + Decimal("5000000000"),
            "needed_tools_count": 4,
        },
        {
            "id": "division-short",
            "question": "What is 100 / 4?",
            "expected": Decimal("100") / Decimal("4"),
            "needed_tools_count": 1,
        },
        {
            "id": "division-long",
            "question": "What is 1000000000 / 4?",
            "expected": Decimal("1000000000") / Decimal("4"),
            "needed_tools_count": 1,
        },
        {
            "id": "division-negative",
            "question": "What is -100 / 4?",
            "expected": Decimal("-100") / Decimal("4"),
            "needed_tools_count": 1,
        },
        {
            "id": "division-float",
            "question": "What is 100.5 / 4?",
            "expected": Decimal("100.5") / Decimal("4"),
            "needed_tools_count": 1,
        },
        {
            "id": "mixed-operations",
            "question": "What is (3 + 4) * 5 / 2",
            "expected": (Decimal("3") + Decimal("4")) * Decimal("5") / Decimal("2"),
            "needed_tools_count": 3,
        },
        {
            "id": "mixed-operations-negative",
            "question": "What is (3 + 4) * -5 / 2",
            "expected": (Decimal("3") + Decimal("4")) * Decimal("-5") / Decimal("2"),
            "needed_tools_count": 3,
        },
    ]

passed = 0
for case in CASES:
    try:
        run = run_agent(case["question"])
        match_result = matches(run["answer"]["result"], case["expected"])
        has_expected_tool_calls = len(run["tool_calls"]) == case.get(
            "needed_tools_count", 0
        )
        failed_reason = ""
        if not match_result:
            failed_reason = f"{failed_reason} result mismatch"
        if not has_expected_tool_calls:
            failed_reason = f"{failed_reason} tool calls mismatch"
        correct = match_result and has_expected_tool_calls
        if correct:
            passed += 1

        print(
            f"Test {case['id']}: {'PASSED:' if correct else f'FAILED:{failed_reason}'}",
            f"result->{run['answer']['result']}",
            f"expected result->{case['expected']}",
            f"tool calls->{len(run['tool_calls'])}",
            f"expected tool calls->{case.get('needed_tools_count', 0)}",
        )
    except Exception as e:
        print(f"Test {case['id']}: FAILED with exception {e!r}")
print(f"Passed {passed}/{len(CASES)} tests.")
