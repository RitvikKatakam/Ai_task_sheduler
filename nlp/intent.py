import re
from datetime import datetime, timedelta

# Optional spaCy import — fall back to regex-based extraction if not available
try:
    import spacy  # type: ignore
    SPACY_AVAILABLE = True
except Exception:
    spacy = None
    SPACY_AVAILABLE = False

_spacy_nlp = None

def _get_spacy():
    global _spacy_nlp, SPACY_AVAILABLE
    if not SPACY_AVAILABLE:
        return None
    if _spacy_nlp is None:
        try:
            _spacy_nlp = spacy.load("en_core_web_sm")
        except Exception:
            SPACY_AVAILABLE = False
            _spacy_nlp = None
    return _spacy_nlp


def classify_intent(text: str) -> str:
    """Return standardized intent tokens: 'ADD' or 'COMPLETE'"""
    text = (text or "").lower()
    if any(w in text for w in ["done", "complete", "finished", "finish"]):
        return "COMPLETE"
    return "ADD"


def extract_entities(text: str) -> dict:
    """Extract simple entities: priority and due_date (YYYY-MM-DD or None).
    Uses spaCy NER if available, otherwise regex-based heuristics.
    """
    text = (text or "").lower()
    priority = "medium"
    for p in ["high", "medium", "low"]:
        if p in text:
            priority = p
            break

    due_date = None

    # First: explicit YYYY-MM-DD
    m = re.search(r"(\d{4}-\d{2}-\d{2})", text)
    if m:
        due_date = m.group(1)
        return {"priority": priority, "due_date": due_date}

    # Today / tomorrow
    if "today" in text:
        due_date = datetime.now().strftime("%Y-%m-%d")
        return {"priority": priority, "due_date": due_date}
    if "tomorrow" in text:
        due_date = (datetime.now() + timedelta(days=1)).strftime("%Y-%m-%d")
        return {"priority": priority, "due_date": due_date}

    # Try spaCy NER for dates if available
    nlp = _get_spacy()
    if nlp is not None:
        try:
            doc = nlp(text)
            for ent in doc.ents:
                if ent.label_.lower() in ("date", "time"):
                    # We won't try to parse complex text here — return raw ent text
                    # and leave parsing to later components if needed
                    return {"priority": priority, "due_date": ent.text}
        except Exception:
            pass

    # Fallback: look for words like 'next monday' or simple time (e.g., 'by Friday') — keep None
    return {"priority": priority, "due_date": due_date}
