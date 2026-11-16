import asyncio
from fastmcp import Client

# Start the server first (in another terminal):  python weather-mcp-server/server.py
SERVER_URL = "http://127.0.0.1:8765/mcp"


async def main():
    async with Client(SERVER_URL) as client:
        resources = await client.list_resources()
        print("\nAvailable Resources")
        print("----------------------")
        for resource in resources:
            print(resource.uri, "-", resource.name)

        result = await client.read_resource("weather://cities")
        print("\nResource Content")
        print("-------------------")
        for content in result:
            print(content.text)


if __name__ == "__main__":
    asyncio.run(main())
