"""Input validation helpers: regex checks and safe console prompts."""
import re

EMAIL_RE = re.compile(r"^[\w.+-]+@[\w-]+(\.[\w-]+)+$")
MOBILE_RE = re.compile(r"^[6-9]\d{9}$")            # 10-digit Indian mobile
SKILL_RE = re.compile(r"^[A-Za-z][A-Za-z0-9+#.\- ]{0,29}$")  # e.g. python, c++, c#, node.js


def parse_skills(text):
    """Turn 'Python, SQL ,python' into ['python', 'sql']. Raises ValueError if invalid."""
    skills = []
    for part in text.split(","):
        skill = part.strip().lower()
        if not skill:
            continue
        if not SKILL_RE.match(skill):
            raise ValueError(f"Invalid skill: '{skill}'")
        if skill not in skills:
            skills.append(skill)
    if not skills:
        raise ValueError("At least one skill is required.")
    return skills


def _read(prompt, optional):
    """Keep asking until non-empty input. If optional, blank returns None."""
    while True:
        value = input(prompt).strip()
        if value:
            return value
        if optional:
            return None
        print("  Input cannot be empty.")


def ask_text(prompt, optional=False):
    return _read(prompt, optional)


def ask_int(prompt, minimum=0, maximum=None, optional=False):
    while True:
        raw = _read(prompt, optional)
        if raw is None:
            return None
        try:
            number = int(raw)
        except ValueError:
            print("  Please enter a whole number.")
            continue
        if number < minimum or (maximum is not None and number > maximum):
            limit = f"{minimum}" if maximum is None else f"{minimum}-{maximum}"
            print(f"  Value must be in range: {limit}")
            continue
        return number


def ask_email(prompt, optional=False):
    while True:
        raw = _read(prompt, optional)
        if raw is None:
            return None
        if EMAIL_RE.match(raw):
            return raw.lower()
        print("  Invalid email format.")


def ask_mobile(prompt, optional=False):
    while True:
        raw = _read(prompt, optional)
        if raw is None:
            return None
        if MOBILE_RE.match(raw):
            return raw
        print("  Mobile must be 10 digits and start with 6-9.")


def ask_skills(prompt, optional=False):
    while True:
        raw = _read(prompt, optional)
        if raw is None:
            return None
        try:
            return parse_skills(raw)
        except ValueError as err:
            print(f"  {err}")


def ask_choice(prompt, valid_choices):
    """Menu input: repeat until the choice is one of valid_choices."""
    while True:
        raw = input(prompt).strip()
        if raw in valid_choices:
            return raw
        print("  Invalid option. Try again.")
