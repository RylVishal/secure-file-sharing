import re

PATTERNS = {
    "EMAIL": r"[a-zA-Z0-9_.+-]+@[a-zA-Z0-9-]+\.[a-zA-Z0-9-.]+",
    "PHONE": r"\b\d{10}\b",
    "AADHAAR": r"\b\d{4}\s?\d{4}\s?\d{4}\b",
}

KEYWORDS = ["password", "salary", "invoice", "aadhaar", "marks", "result"]
def scan_content(text):
    found = set()  # 🔁 use set instead of list

    for name, pattern in PATTERNS.items():
        if re.search(pattern, text):
            found.add(name)

    for word in KEYWORDS:
        if word.lower() in text.lower():
            found.add(word.upper())  # normalize case

    if len(found) >= 3:
        level = "HIGH"
    elif len(found) >= 1:
        level = "MEDIUM"
    else:
        level = "LOW"

    return level, list(found)
