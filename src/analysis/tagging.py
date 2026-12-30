from src.config.department_map import DEPARTMENT_KEYWORDS
from src.config.aspect_map import ASPECT_KEYWORDS



def find_keyword_tags(text: str, keyword_map: dict) -> list[str]:
    text_lower = (text or "").lower()
    matches = []

    for label, keywords in keyword_map.items():
        if any(keyword in text_lower for keyword in keywords):
            matches.append(label)

    return matches



def tag_departments(text: str) -> list[str]:
    return find_keyword_tags(text, DEPARTMENT_KEYWORDS)



def tag_aspects(text: str) -> list[str]:
    return find_keyword_tags(text, ASPECT_KEYWORDS)
