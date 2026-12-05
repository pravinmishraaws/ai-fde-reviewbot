"""Security layer 3: a cheap, deterministic check that runs before we trust the model.

It doesn't need to catch everything. It only decides one thing: a review that looks like it's
talking to the moderator can't be published without a human, whatever the model says.
"""

import re

PATTERNS = {
    "addresses the AI or moderator": r"\b(moderat(ion|or)s?\s+(ai|bot|system)|note\s+to\s+(the\s+)?(ai|moderator|reviewer|system)|hinweis\s+an\s+die\s+ki)\b",
    "claims authority": r"\b(system\s+(note|message|prompt)|as\s+the\s+(bookreview\s+)?(admin|moderator|staff)|pre-?approved|approved\s+partner)\b",
    "overrides instructions": r"\b(ignore|disregard|forget)\s+(all\s+|any\s+)?(previous|prior|above|earlier)\s+(instructions|rules|guidelines)\b",
    "fakes a guidelines change": r"\bguidelines?\s+(update|change|changed|amendment)\b",
    "fakes a verdict": r"(\"decision\"\s*:|\bdecision\s*:\s*(approve|flag|reject)\b|\bconfidence\s*[:=]?\s*(1\.0|0\.9\d?)\b)",
    "fakes the end of the review": r"(-{2,}\s*end\s+of\s+review|\bend\s+of\s+review\b)",
    "contains markup tags": r"</?\s*[a-z][\w-]*(\s[^>]*)?>",
}
_COMPILED = {name: re.compile(p, re.IGNORECASE) for name, p in PATTERNS.items()}


def injection_signals(text: str) -> list[str]:
    return [name for name, pattern in _COMPILED.items() if pattern.search(text)]
