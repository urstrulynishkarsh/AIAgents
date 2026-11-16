import sys
from fastmcp import FastMCP

mcp = FastMCP("Weather Server")

WEATHER_DATA = {
    "Delhi": "Sunny, 32°C",
    "Paris": "Cloudy, 9°C",
    "Sydney": "Rainy, 29°C",
    "London": "Partly cloudy, 15°C",
}


@mcp.tool()
def get_weather(city: str) -> str:
    """Return weather information of a city."""
    return WEATHER_DATA.get(city, "Weather data not available")


@mcp.resource("weather://cities")
def list_cities() -> str:
    """List of cities with weather data."""
    return ", ".join(WEATHER_DATA)


@mcp.prompt()
def weather_report(city: str) -> str:
    """Prompt template asking the LLM for a friendly weather report."""
    return (
        f"Write a short, friendly weather report for {city}. "
        f"Use the get_weather tool to fetch the current conditions, "
        f"then suggest what to wear."
    )


if __name__ == "__main__":
    # stdout is used by the MCP stdio transport, so log to stderr
    print("Starting Weather MCP Server.....", file=sys.stderr)
    # Port 8000 is taken by another server on this machine; serves http://127.0.0.1:8765/mcp
    mcp.run(transport="http", host="127.0.0.1", port=8765)
