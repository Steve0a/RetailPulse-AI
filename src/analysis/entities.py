SPACY_MODEL_NAME = "en_core_web_sm"
SPACY_MODEL_ERROR = None


def load_spacy_model():
    global SPACY_MODEL_ERROR
    try:
        import spacy
        return spacy.load(SPACY_MODEL_NAME)
    except (ImportError, OSError):
        SPACY_MODEL_ERROR = (
            "Name detection is currently unavailable. Other review insights are still available."
        )
        return None


nlp = load_spacy_model()


def get_spacy_model_status_message() -> str | None:
    return SPACY_MODEL_ERROR


def is_spacy_available() -> bool:
    return nlp is not None


def extract_person_entities(text: str) -> list[str]:
    if nlp is None:
        return []

    doc = nlp(text or "")
    people = []

    for ent in doc.ents:
        if ent.label_ == "PERSON":
            name = ent.text.strip()
            if name and name not in people:
                people.append(name)

    return people
