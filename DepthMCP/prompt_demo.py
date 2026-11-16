import asyncio
from fastmcp import Client

# Start the server first (in another terminal):  python weather-mcp-server/server.py
SERVER_URL = "http://127.0.0.1:8765/mcp"


async def main():
    async with Client(SERVER_URL) as client:
        prompts = await client.list_prompts()
        print("\nAvailable Prompts")
        print("----------------------")
        for prompt in prompts:
            args = [a.name for a in prompt.arguments or []]
            print(f"{prompt.name}({', '.join(args)}) - {prompt.description}")

        result = await client.get_prompt("weather_report", {"city": "Paris"})
        print("\nPrompt Messages")
        print("-------------------")
        for message in result.messages:
            print(f"[{message.role}] {message.content.text}")


if __name__ == "__main__":
    asyncio.run(main())
