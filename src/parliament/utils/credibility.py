"""Source credibility taxonomy (5-tier domain scoring) & non-English TLD detection."""

from __future__ import annotations

from typing import Tuple
from urllib.parse import urlparse

TIER_1_TLDS = (
    ".gov", ".gov.uk", ".gc.ca", ".gouv.fr", ".bund.de",
    ".go.jp", ".go.kr", ".gov.in", ".gov.br", ".gov.au", ".mil",
)

TIER_1_DOMAINS = {
    "europa.eu", "ecb.europa.eu", "who.int", "worldbank.org", "imf.org", "oecd.org",
    "federalreserve.gov", "bls.gov", "bea.gov", "census.gov", "treasury.gov",
    "sec.gov", "ftc.gov", "whitehouse.gov", "congress.gov",
    "bankofengland.co.uk", "boj.or.jp", "bankofcanada.ca", "rba.gov.au",
    "un.org", "nato.int", "courtlistener.com", "supremecourt.gov",
    "nba.com", "nfl.com", "mlb.com", "premierleague.com", "fifa.com", "uefa.com",
    "espncricinfo.com", "olympics.com",
}

TIER_2_DOMAINS = {
    "reuters.com", "apnews.com", "afp.com", "bloomberg.com", "ft.com",
    "wsj.com", "nytimes.com", "washingtonpost.com", "economist.com",
    "bbc.co.uk", "bbc.com", "npr.org", "cnbc.com", "nikkei.com",
    "lemonde.fr", "spiegel.de", "faz.net", "zeit.de", "asahi.com",
    "scmp.com", "theguardian.com", "telegraph.co.uk", "aljazeera.com",
}

TIER_3_DOMAINS = {
    "coinmarketcap.com", "coingecko.com", "defillama.com", "etherscan.io",
    "dune.com", "glassnode.com", "messari.io", "theblock.co", "coindesk.com",
    "arxiv.org", "ssrn.com", "nature.com", "science.org", "nejm.org",
    "statista.com", "ourworldindata.org", "fivethirtyeight.com",
    "pitchbook.com", "crunchbase.com",
}

TIER_4_HINTS = (
    "local", "regional", "times", "herald", "gazette", "tribune",
    "daily", "post", "press", "journal", "news",
)

TIER_5_DOMAINS = {
    "twitter.com", "x.com", "reddit.com", "facebook.com", "instagram.com",
    "tiktok.com", "linkedin.com", "medium.com", "substack.com", "quora.com",
    "youtube.com", "telegram.org", "discord.com",
}


def domain_of(url: str) -> str:
    try:
        netloc = urlparse(url).netloc.lower()
        return netloc[4:] if netloc.startswith("www.") else netloc
    except Exception:
        return ""


def credibility(url: str) -> Tuple[int, float, str]:
    """Return (tier 1-5, score 0-1, label)."""
    d = domain_of(url)
    if not d:
        return 5, 0.10, "unknown-domain"

    if d.endswith(TIER_1_TLDS) or d in TIER_1_DOMAINS or any(
        d.endswith("." + x) for x in TIER_1_DOMAINS
    ):
        return 1, 1.00, "official-primary"

    for x in TIER_2_DOMAINS:
        if d == x or d.endswith("." + x):
            return 2, 0.85, "major-press"

    for x in TIER_3_DOMAINS:
        if d == x or d.endswith("." + x):
            return 3, 0.70, "specialist-data"

    if d in TIER_5_DOMAINS or any(d.endswith("." + x) for x in TIER_5_DOMAINS):
        return 5, 0.25, "social-unverified"

    if any(h in d for h in TIER_4_HINTS):
        return 4, 0.55, "regional-niche"

    return 4, 0.50, "unclassified"


def is_non_english_opportunity(url: str) -> bool:
    """TLD heuristic for local-language primary sources."""
    d = domain_of(url)
    cctlds = (
        ".jp", ".kr", ".de", ".fr", ".it", ".es", ".br", ".mx", ".id",
        ".cn", ".ru", ".nl", ".pl", ".tr", ".vn", ".th", ".in", ".sa", ".ae",
    )
    return d.endswith(cctlds)
