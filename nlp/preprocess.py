import re
import nltk
from nltk.tokenize import word_tokenize
from nltk.stem import WordNetLemmatizer


# Ensure required NLTK data is available. Try to download quietly if missing.
def _ensure_nltk_data():
    resources = [("corpora/wordnet", "wordnet"), ("tokenizers/punkt", "punkt")]
    for path, name in resources:
        try:
            nltk.data.find(path)
        except Exception:
            # Catch LookupError, BadZipFile, and other issues; try to download quietly
            try:
                nltk.download(name, quiet=True)
            except Exception:
                # If download fails, we'll rely on a simple fallback later
                pass


_ensure_nltk_data()

# Check whether WordNet data is available; if not, skip lemmatization.
try:
    nltk.data.find("corpora/wordnet")
    WORDNET_AVAILABLE = True
except Exception:
    # If anything goes wrong (missing, corrupted zip, permission issues), mark unavailable
    WORDNET_AVAILABLE = False

lemmatizer = WordNetLemmatizer() if WORDNET_AVAILABLE else None


def preprocess(text):
    """Lowercase, tokenize and lemmatize returning a clean string.
    If WordNet is unavailable, fall back to tokenization without lemmatization.
    """
    text = text or ""
    # First try NLTK tokenization (punkt); if not available, fallback to regex
    try:
        tokens = word_tokenize(text.lower())
    except Exception:
        tokens = re.findall(r"\w+", text.lower())

    if lemmatizer:
        try:
            lemmas = [lemmatizer.lemmatize(t) for t in tokens if t.isalnum()]
            return " ".join(lemmas)
        except Exception:
            pass

    # Fallback: return cleaned tokens without lemmatization
    clean_tokens = [t for t in tokens if t.isalnum()]
    return " ".join(clean_tokens)

