import random
import secrets
import string
from datetime import datetime


class Tools:
    def __init__(self):
        pass

    @staticmethod
    def get_current_time() -> str:
        """return current date time"""
        return datetime.now().strftime("%d-%m-%Y %l:%M:%S %p")

    @staticmethod
    def roll_dice() -> int:
        """return random roll dice"""
        return random.randint(1, 6)

    @staticmethod
    def generate_password(length: int = 12) -> str:
        """generate random password"""
        character = (string.ascii_letters + string.digits + string.punctuation)
        password = "".join(secrets.choice(character) for _ in range(length))
        return password

    @staticmethod
    def tool_execute(user_input: str) -> str | int | None:
        match user_input.lower().strip():
            case "time" | "clock":
                return Tools.get_current_time()
            case "password" | "passcode" | "pin":
                return Tools.generate_password()
            case "dice" | "roll":
                return Tools.roll_dice()
            case _:
                return None

    @staticmethod
    def read_from_file(file_name):
        try:
            with open(file_name, "r", encoding="utf-8") as file:
                return file.read()
        except FileNotFoundError as error:
            print(f"File error: {error}")
