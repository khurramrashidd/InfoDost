"""The 13 Wikipedia languages InfoDost works with."""

from __future__ import annotations

import re
from dataclasses import dataclass


@dataclass(frozen=True)
class Language:
    code: str
    name: str  # English name
    autonym: str  # name in the language itself
    speech: str  # BCP-47 tag for the browser's read-aloud
    script: str  # main script (used for fonts and checks)
    rtl: bool = False
    indian: bool = False

    @property
    def label(self) -> str:
        return self.name if self.autonym == self.name else f"{self.autonym} · {self.name}"


LANGS: dict[str, Language] = {
    lang.code: lang
    for lang in (
        Language("en", "English", "English", "en-IN", "Latin"),
        Language("hi", "Hindi", "हिन्दी", "hi-IN", "Devanagari", indian=True),
        Language("mr", "Marathi", "मराठी", "mr-IN", "Devanagari", indian=True),
        Language("bn", "Bengali", "বাংলা", "bn-IN", "Bengali", indian=True),
        Language("ta", "Tamil", "தமிழ்", "ta-IN", "Tamil", indian=True),
        Language("te", "Telugu", "తెలుగు", "te-IN", "Telugu", indian=True),
        Language("ur", "Urdu", "اردو", "ur-IN", "Arabic", rtl=True, indian=True),
        Language("gu", "Gujarati", "ગુજરાતી", "gu-IN", "Gujarati", indian=True),
        Language("kn", "Kannada", "ಕನ್ನಡ", "kn-IN", "Kannada", indian=True),
        Language("ml", "Malayalam", "മലയാളം", "ml-IN", "Malayalam", indian=True),
        Language("pa", "Punjabi", "ਪੰਜਾਬੀ", "pa-IN", "Gurmukhi", indian=True),
        Language("es", "Spanish", "Español", "es-ES", "Latin"),
        Language("fr", "French", "Français", "fr-FR", "Latin"),
    )
}
CODES = list(LANGS)
INDIAN = [c for c, lang in LANGS.items() if lang.indian]

# Unicode blocks, used to check that a translation really is in the target script.
SCRIPT_RANGES = {
    "Devanagari": r"ऀ-ॿ",
    "Bengali": r"ঀ-৿",
    "Gurmukhi": r"਀-੿",
    "Gujarati": r"઀-૿",
    "Tamil": r"஀-௿",
    "Telugu": r"ఀ-౿",
    "Kannada": r"ಀ-೿",
    "Malayalam": r"ഀ-ൿ",
    "Arabic": r"؀-ۿݐ-ݿﭐ-﷿ﹰ-﻿",
}


def get(code: str | None) -> Language:
    return LANGS.get((code or "en").lower(), LANGS["en"])


def valid(code: str | None) -> str:
    code = (code or "en").strip().lower()
    return code if code in LANGS else "en"


def name(code: str | None) -> str:
    return get(code).name


def script_share(text: str, script: str) -> float:
    """Share of letters in `text` that belong to `script` (0..1)."""
    letters = [ch for ch in text if ch.isalpha()]
    if not letters:
        return 0.0
    if script == "Latin":
        hits = sum(1 for ch in letters if ord(ch) < 0x0250)
    else:
        rng = SCRIPT_RANGES.get(script)
        if not rng:
            return 1.0
        pattern = re.compile(f"[{rng}]")
        hits = sum(1 for ch in letters if pattern.match(ch))
    return hits / len(letters)


def guess(text: str) -> str:
    """Best guess of a language code from the script of `text` (Latin -> en,
    Devanagari -> hi, Arabic -> ur ...)."""
    best, best_share = "en", 0.0
    for code in ("hi", "bn", "ta", "te", "ur", "gu", "kn", "ml", "pa"):
        share = script_share(text, LANGS[code].script)
        if share > best_share:
            best, best_share = code, share
    return best if best_share >= 0.3 else "en"
