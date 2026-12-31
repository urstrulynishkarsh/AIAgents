"""Connects to the model API. The settings come from the .env file in this folder."""

import os
from pathlib import Path

from dotenv import load_dotenv
from openai import OpenAI

load_dotenv(Path(__file__).resolve().parent / ".env")


def get_setting(name):
    value = os.getenv(name, "").strip()

    if not value:
        raise RuntimeError(f"{name} is empty. Set it in DAY21/.env")

    return value


MODEL = get_setting("MODEL")

client = OpenAI(
    base_url=get_setting("BASE_URL"),
    api_key=get_setting("API_KEY"),
    timeout=120
)


def chat(**options):
    """Send one chat request. The answer is in .message of the returned object."""
    response = client.chat.completions.create(**options)
    return response.choices[0]
