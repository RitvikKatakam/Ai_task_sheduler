import re
from datetime import datetime, timedelta

# Optional spaCy import — don't raise if unavailable or incompatible
try:
    import spacy  # type: ignore
    SPACY_AVAILABLE = True
except Exception:
    spacy = None
    SPACY_AVAILABLE = False

_spacy_nlp = None

def _get_spacy():
    """Lazily load spaCy model if available and return the nlp object, else None."""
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


def extract_entities(text: str) -> dict:
    """Extract priority and a due datetime (ISO string) from the given text.

    Uses regex heuristics and falls back to spaCy NER if available.
    Returns keys: {"priority": "low|medium|high", "due_datetime": ISO-str or None}
    """
    txt = (text or "").lower()
    entities = {"priority": "medium", "due_datetime": None}

    # Priority
    if "high" in txt:
        entities["priority"] = "high"
    elif "low" in txt:
        entities["priority"] = "low"

    # Explicit ISO date YYYY-MM-DD
    m = re.search(r"(\d{4}-\d{2}-\d{2})", txt)
    if m:
        try:
            d = datetime.strptime(m.group(1), "%Y-%m-%d")
            entities["due_datetime"] = d.isoformat()
            return entities
        except Exception:
            pass

    # today / tomorrow
    if "today" in txt:
        entities["due_datetime"] = datetime.now().isoformat()
        return entities
    if "tomorrow" in txt:
        entities["due_datetime"] = (datetime.now() + timedelta(days=1)).isoformat()
        return entities

    # Time like "6 pm", "10:30 am" -> attach to today's date
    time_match = re.search(r"(\d{1,2})(:\d{2})?\s*(am|pm)", txt)
    if time_match:
        hour = int(time_match.group(1))
        minute = int(time_match.group(2)[1:]) if time_match.group(2) else 0
        if time_match.group(3) == "pm" and hour != 12:
            hour += 12
        now = datetime.now()
        dt = now.replace(hour=hour, minute=minute, second=0, microsecond=0)
        entities["due_datetime"] = dt.isoformat()
        return entities

    # Try spaCy NER for dates/times if available
    nlp = _get_spacy()
    if nlp is not None:
        try:
            doc = nlp(text)
            for ent in doc.ents:
                if ent.label_.lower() in ("date", "time"):
                    # Return raw entity text (could be 'next monday' etc.)
                    entities["due_datetime"] = ent.text
                    return entities
        except Exception:
            pass

    return entities
