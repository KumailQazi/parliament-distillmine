"""Translation confidence and named-entity alignment check (numbers, years, proper nouns)."""

from __future__ import annotations

import re
from typing import Any, Callable, Dict, Tuple

CONF_THRESHOLD = 0.85

_NUM_RE = re.compile(r"\d[\d,\.]*%?")
_DATE_RE = re.compile(r"\b(?:19|20)\d{2}\b")
_PROPER_RE = re.compile(r"\b[A-Z][a-zA-Z]{2,}\b")


def _entities(text: str) -> Dict[str, set]:
    return {
        "numbers": set(_NUM_RE.findall(text)),
        "years": set(_DATE_RE.findall(text)),
        "proper": {w.lower() for w in _PROPER_RE.findall(text)},
    }


def alignment_score(original: str, translation: str) -> Tuple[float, Dict[str, Any]]:
    o = _entities(original)
    t = _entities(translation)

    def ratio(a: set, b: set) -> float:
        return 1.0 if not a else len(a & b) / len(a)

    num_r = ratio(o["numbers"], t["numbers"])
    year_r = ratio(o["years"], t["years"])
    prop_r = ratio(o["proper"], t["proper"])

    score = 0.5 * num_r + 0.2 * year_r + 0.3 * prop_r
    detail = {
        "numbers_preserved": round(num_r, 3),
        "years_preserved": round(year_r, 3),
        "proper_nouns_preserved": round(prop_r, 3),
        "missing_numbers": sorted(o["numbers"] - t["numbers"])[:5],
    }
    return score, detail


def build_packet(original_text: str, translated_text: str, source_language: str) -> Dict[str, Any]:
    score, detail = alignment_score(original_text, translated_text)
    ok = score >= CONF_THRESHOLD and not detail["missing_numbers"]
    return {
        "original_text": original_text[:1500],
        "translated_text": translated_text[:1500],
        "source_language": source_language,
        "translation_confidence": round(score, 3),
        "entities_aligned": ok,
        "alignment_detail": detail,
    }


def translate(text: str, source_language: str, llm_call: Callable[[str], str]) -> Dict[str, Any]:
    prompt = (
        f"Translate the following {source_language} text to English. "
        "Preserve every number, date and proper noun exactly. "
        "Do not summarise. Output only the translation.\n\n" + text[:4000]
    )
    try:
        translated = llm_call(prompt)
    except Exception:
        return build_packet(text, "", source_language)
    return build_packet(text, translated, source_language)
