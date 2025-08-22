import re
import nltk
import difflib
from nltk.corpus import stopwords
from textblob import Word

nltk.download("punkt", quiet=True)
nltk.download("stopwords", quiet=True)

WHITELIST = {
    "sql", "python", "fintech", "cpo", "manager", "analytics", "data", "project",
    "transformation", "monitor", "product", "relationship", "task"
}

COMMON_TITLES = {"analyst", "engineer", "scientist", "developer", "consultant", "lead", "director"}


def clean_job_description(text: str) -> str:
    if not text or str(text).strip().lower() in ("", "nan", "none"):
        return ""

    text = str(text).lower().replace("_", " ")

    # Remove emails, recruiter names, contact phrases
    text = re.sub(r"\S+@\S+", " ", text)
    text = re.sub(r"(email|contact|apply|send resume|reach out)\s*:?.*?(?=\s|$)", " ", text)
    text = re.sub(r"madisonhaberl|michaelpageuscom", " ", text)

    # Remove HTML tags, non-alphanumeric
    text = re.sub(r"<[^>]+>", " ", text)
    text = re.sub(r"[^a-z0-9\s]", " ", text)

    # Normalize frequent phrases and fix concatenations
    replacements = {
        "dataanalytics": "data analytics",
        "datamanagement": "data management",
        "projectmanagement": "project management",
        "businessintelligence": "business intelligence",
        "sqlpython": "sql python",
        "yoes": "years",
        "yrs": "years",
        "exp": "experience",
        "mgr": "manager"
    }
    for k, v in replacements.items():
        text = re.sub(k, v, text)

    # Remove boilerplate / legal / filler phrases
    boilerplate_patterns = [
        r"mpi does not discriminate.*?qualified applicants",
        r"equal opportunity employer",
        r"compensation is competitive.*?",
        r"apply (now|online|today)",
        r"\b(full[\s-]?time|part[\s-]?time|contract|remote|hybrid|onsite)\b",
        r"summary of your relevant experience",
        r"summary relevant experience",
        r"based upon",
    ]
    for p in boilerplate_patterns:
        text = re.sub(p, " ", text, flags=re.IGNORECASE | re.DOTALL)

    # Tokenize
    tokens = text.split()

    # Fix duplicate-like tokens (experienceerience → experience)
    def fix_duplicates(tok):
        candidates = ["experience", "manager", "transformation", "analytics", "project", "relationship"]
        for cand in candidates:
            if cand in tok and tok != cand:
                return cand
        match = difflib.get_close_matches(tok, candidates, n=1, cutoff=0.8)
        return match[0] if match else tok

    tokens = [fix_duplicates(t) for t in tokens]

    # Remove stopwords but keep whitelist
    stop_words = set(stopwords.words("english"))
    tokens = [t for t in tokens if (t in WHITELIST or t not in stop_words) and len(t) > 2]

    # Controlled spell correction
    def safe_correct(tok: str) -> str:
        if tok in WHITELIST or tok in COMMON_TITLES or len(tok) > 12:
            return tok
        suggestion = Word(tok).spellcheck()
        if suggestion and suggestion[0][1] > 0.9:
            return suggestion[0][0]
        return tok

    tokens = [safe_correct(t) for t in tokens]

    # Remove duplicates while preserving order
    seen, result = set(), []
    for t in tokens:
        if t not in seen:
            seen.add(t)
            result.append(t)

    return " ".join(result)
