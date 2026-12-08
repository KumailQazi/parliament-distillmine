"""Unit tests for 5-tier source credibility taxonomy and non-English ccTLD routing."""

from __future__ import annotations

from parliament.utils.credibility import credibility, domain_of, is_non_english_opportunity


def test_domain_of_strips_www() -> None:
    assert domain_of("https://www.reuters.com/world/story") == "reuters.com"
    assert domain_of("https://bls.gov/cpi") == "bls.gov"
    assert domain_of("not-a-url") == ""


def test_credibility_tiers_1_to_5() -> None:
    assert credibility("https://www.federalreserve.gov/newsevents.htm")[0] == 1
    assert credibility("https://www.reuters.com/markets")[0] == 2
    assert credibility("https://defillama.com/protocol/aave")[0] == 3
    assert credibility("https://localherald.example/news")[0] == 4
    assert credibility("https://x.com/someuser/status/123")[0] == 5


def test_tier1_outranks_tier5() -> None:
    _, s_gov, _ = credibility("https://europa.eu/eurostat")
    _, s_soc, _ = credibility("https://reddit.com/r/economics")
    assert s_gov > s_soc


def test_non_english_cctld_detection() -> None:
    assert is_non_english_opportunity("https://www.boj.or.jp/statistics/") is True
    assert is_non_english_opportunity("https://www.bundesbank.de/de") is True
    assert is_non_english_opportunity("https://www.bls.gov/cpi") is False
