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