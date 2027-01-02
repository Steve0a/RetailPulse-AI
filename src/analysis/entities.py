"""Conservative, auditable first-name dictionary for potential staff references."""
import re

EXCLUDED = set("sam walton idk raytown alex cashier chicken".split())
NAMES = {n.casefold(): n for n in """
Kim Charles James Steven Christen Kendra Ronnell Flo Richard Marcus Maria Mary
John Mike Michael Sarah David Michelle Ashley Jennifer Robert Chris Jessica
Brian Kevin Amanda William Daniel Lisa Angela Rachel Amy Anthony Christopher
Linda Karen Patricia Susan Jacob Emily Jason Matthew Joseph Eric Steve Brandon
Joshua Andrew Samantha Tyler Tiffany Hannah Melissa Stephanie Nicole Justin
Elizabeth Megan Nicole Thomas Paul Mark George Anna Ryan Laura Scott Nancy
Jack Josh James Chris Tina Kelly Larry Taylor Aaron Jessica Donna Janet
""".split() if n.casefold() not in EXCLUDED}
ROLE_NAME = re.compile(
    r"\b(?:associate|cashier|employee|manager|pharmacist|clerk|named|name (?:is|was)|"
    r"thanks to|shout out to|helped by|assisted by)\s+([a-z]+)\b", re.I)
NAME_VERB = re.compile(r"\b([A-Z][a-z]+)\s+(?:helped|assisted|went above|at the register|in the \w+ department)\b")


def extract_person_entities(text):
    found = []
    for pattern in (ROLE_NAME, NAME_VERB):
        for candidate in pattern.findall(text or ""):
            name = NAMES.get(candidate.casefold())
            if name and name not in found:
                found.append(name)
    return found


def get_spacy_model_status_message():
    return "Staff names use a limited dictionary and context clues."


def is_spacy_available():
    return False
