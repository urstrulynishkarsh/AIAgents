from datetime import datetime
import random
import secrets
import string
from zoneinfo import ZoneInfo
def get_current_time():
    india_time = datetime.now(ZoneInfo("Asia/Kolkata"))
    return india_time.strftime("%d-%m-%Y %I:%M:%S %p")

def roll_dice():
    return random.randint(1,6)

def generate_password(length=12):
    characters=(
        string.ascii_letters+string.digits+string.punctuation
    )
    password=""
    for _ in range(length):
        password+=secrets.choice(characters)
    return password

def read_text_file(filename):
    try:
        with open(filename,"r") as file:
            content=file.read()
        return content
    except FileNotFoundError:
        return "Error: File Not Found "



