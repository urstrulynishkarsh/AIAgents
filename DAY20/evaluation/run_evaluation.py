import asyncio
from agent import create_agent_instance
from test_cases import test_cases


def check_tool(result, expected_tool):
    messages = result.get("messages", [])

    for message in messages:
        if hasattr(message, "tool_calls"):
            for tool_call in message.tool_calls:
                if tool_call["name"] == expected_tool:
                    return True

    return False


async def main():
    agent = await create_agent_instance()

    passed = 0
    failed = 0

    for test_case in test_cases:

        result = await agent.ainvoke(
            {
                "messages": [
                    {
                        "role": "user",
                        "content": test_case["question"]
                    }
                ]
            }
        )

        expected_tool = test_case["expected_tool"]

        passes = check_tool(result, expected_tool)

        if passes:
            passed += 1
            print(f"PASS: {test_case['question']}")
        else:
            failed += 1
            print(f"FAIL: {test_case['question']}")

    print("\n========== EVALUATION RESULTS ==========")
    print(f"Total tests : {len(test_cases)}")
    print(f"Passed      : {passed}")
    print(f"Failed      : {failed}")

    accuracy = (passed / len(test_cases)) * 100 if test_cases else 0

    print(f"Accuracy    : {accuracy:.2f}%")


if __name__ == "__main__":
    asyncio.run(main())