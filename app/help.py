from datetime import datetime, timezone
from typing import Literal
import os
import binascii

def is_logged(session: dict) -> bool:
    return session.get("id") is not None

def is_animateur(session: dict) -> bool:
    role = session.get("permission")
    return role in ("animateur", "directeur")

def mdp_securise(mdp: str) -> bool:
    lower = mdp.upper() != mdp
    upper = mdp.lower() != mdp
    length = len(mdp) >= 12
    digit = False
    special = False

    for char in mdp:
        if char.isdigit():
            digit = True
        if char in "@#$%^&+=.!?_":
            special = True

    return lower and upper and length and digit and special

def get_current_datetime():
    utc = datetime.now(timezone.utc)
    return utc.strftime("%Y-%m-%d %H:%M:%S")

def format_date(date: str, mode: Literal["slash", "verbose"]) -> str:
    months = ["janvier", "février", "mars", "avril", "mai", "juin", "juillet", "août", "septembre", "octobre", "novembre", "décembre"]

    date, time = date.split(" ")

    year, month, day = date.split("-")
    hour, minutes, seconds = time.split(":")

    if mode == "slash":
        return f"{int(day)}/{int(month)}/{int(year)} à {hour}h{"" if minutes == "00" else minutes}"

    else:
        return f"{int(day)} {months[int(month) - 1]} {int(year)} à {int(hour)}h{"" if minutes == "00" else minutes}"

def format_minutes(minutes: int) -> str:
    hours = minutes // 60
    minutes = minutes % 60
    return f"{hours}h{"" if not minutes else minutes}"

def generate_token() -> str:
    return binascii.hexlify(os.urandom(20)).decode()