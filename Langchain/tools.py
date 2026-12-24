
from langchain_core.tools import tool
from datetime import datetime
from zoneinfo import ZoneInfo

@tool
def current_time() -> str:
    """Return the current date and time in Indian Standard Time."""
    return datetime.now(
        ZoneInfo("Asia/Kolkata")
    ).strftime("%d-%m-%Y %I:%M:%S %p")


@tool
def roll_dice():
    """Roll a six-sided dice."""
    import random
    return random.randint(1,6)

@tool

def generate_password(length:int=12)->str:
    """Generate a random password"""
    import secrets
    import string
    characters=(
        string.ascii_letters+string.digits+string.punctuation
    )
    password=""
    for _ in range(length):
        password+=secrets.choice(characters)
    return password