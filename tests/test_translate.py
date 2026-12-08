"""Unit tests for translation confidence and numeric/date entity alignment."""

from __future__ import annotations

from parliament.utils.translate import alignment_score, build_packet


def test_alignment_perfect_translation() -> None:
    orig = "Eurostat reported 2.6% inflation in 2026 across Brussels."
    trans = "Eurostat reported 2.6% inflation in 2026 across Brussels."
    score, detail = alignment_score(orig, trans)
    assert score == 1.0
    assert detail["missing_numbers"] == []


def test_alignment_detects_dropped_number() -> None:
    orig = "CPI rose 3.4% in 2026."
    trans = "CPI rose in 2026."
    score, detail = alignment_score(orig, trans)
    assert "3.4%" in detail["missing_numbers"]
    assert score < 0.85


def test_build_packet_rejects_misaligned_translation() -> None:
    pkt = build_packet("GDP grew 4.1% in 2026.", "GDP grew in 2026.", "ja")
    assert pkt["entities_aligned"] is False


def test_build_packet_accepts_faithful_translation() -> None:
    pkt = build_packet("GDP grew 4.1% in 2026 in Tokyo.", "GDP grew 4.1% in 2026 in Tokyo.", "ja")
    assert pkt["entities_aligned"] is True
    assert pkt["translation_confidence"] >= 0.85
