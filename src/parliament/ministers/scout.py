"""Scout Minister: Tavily + zero-key DuckDuckGo HTML, RSS, and direct official API discovery."""

from __future__ import annotations

import re
from typing import List
from urllib.parse import parse_qs, unquote, urlparse
import httpx
from bs4 import BeautifulSoup

from parliament.capture import needs_browser_capture
from parliament.config import Settings
from parliament.models import MarketInfo, ScoutBrief
from parliament.utils.credibility import credibility, is_non_english_opportunity
from parliament.utils.ratelimit import acquire_for_url

RSS_FEEDS = {
    "politico": "https://www.politico.com/rss/politics08.xml",
    "fivethirtyeight": "https://fivethirtyeight.com/features/feed/",
    "coindesk": "https://www.coindesk.com/arc/outboundfeeds/rss/all/",
    "theblock": "https://www.theblock.co/rss.xml",
    "espn_top": "https://www.espn.com/espn/rss/news",
    "bbc_sport": "https://feeds.bbci.co.uk/sport/rss.xml",
}

SCHEDULED_SOURCES = {
    "fed_calendar": "https://www.federalreserve.gov/newsevents/calendar.htm",
    "ecb_calendar": "https://www.ecb.europa.eu/press/calendars/mgc/html/index.en.html",
    "election_calendar": "https://www.electionguide.org/",
}

_BROWSER_UA = (
    "Mozilla/5.0 (Macintosh; Intel Mac OS X 10_15_7) "
    "AppleWebKit/537.36 (KHTML, like Gecko) Chrome/126.0.0.0 Safari/537.36"
)


class ScoutMinister:
    """Discovers asymmetric, primary-source evidence briefs for a target market."""

    def __init__(self, settings: Settings) -> None:
        self.settings = settings

    def build_queries(self, market: MarketInfo) -> List[str]:
        """Generate crisp primary-source search queries from a market question."""
        cleaned = re.sub(r"^(Will|Is|Are|Does|Did|Can)\s+", "", market.question.strip(), flags=re.I)
        cleaned = cleaned.rstrip("?").strip()
        core = " ".join(cleaned.split()[:10])
        return [
            core,
            f"{core} official announcement OR report 2026",
        ]

    def discover(self, market: MarketInfo, max_results: int = 5) -> List[ScoutBrief]:
        """Run discovery via Tavily (if configured) or zero-key DuckDuckGo + RSS + official APIs."""
        briefs: List[ScoutBrief] = []
        queries = self.build_queries(market)

        # 1. Direct official APIs (zero-key, highest signal)
        briefs.extend(self._search_official_apis(market))

        # 2. Tavily if API key is present
        if self.settings.tavily_api_key:
            for query in queries[:2]:
                briefs.extend(self._search_tavily(market, query, max_results=3))

        # 3. Zero-key DuckDuckGo HTML fallback when Tavily is absent or returned nothing
        if not briefs:
            for query in queries[:2]:
                briefs.extend(self._search_duckduckgo(market, query, max_results=4))

        # 4. Zero-key RSS keyword scan if still sparse
        if len(briefs) < 2:
            briefs.extend(self._search_rss(market, max_results=2))

        # Deduplicate by URL and rank by source credibility tier (Tier 1 first)
        seen = set()
        unique: List[ScoutBrief] = []
        for b in briefs:
            if b.source_url and b.source_url not in seen:
                seen.add(b.source_url)
                if is_non_english_opportunity(b.source_url) and b.language == "en":
                    b.language = "non-en"
                unique.append(b)
        unique.sort(key=lambda b: credibility(b.source_url)[1], reverse=True)
        return unique[:max_results]

    def _search_tavily(self, market: MarketInfo, query: str, max_results: int = 3) -> List[ScoutBrief]:
        resp = httpx.post(
            "https://api.tavily.com/search",
            json={
                "api_key": self.settings.tavily_api_key,
                "query": query,
                "search_depth": "advanced",
                "max_results": max_results,
                "include_raw_content": False,
            },
            timeout=20.0,
        )
        if resp.status_code >= 400:
            return []
        data = resp.json()
        out: List[ScoutBrief] = []
        for r in data.get("results", []):
            url = r.get("url", "")
            out.append(
                ScoutBrief(
                    market_address=market.market_address,
                    source_url=url,
                    title=r.get("title", ""),
                    published_at=r.get("published_date"),
                    raw_excerpt=r.get("content", ""),
                    requires_browser_capture=needs_browser_capture(url),
                )
            )
        return out

    def _search_duckduckgo(self, market: MarketInfo, query: str, max_results: int = 4) -> List[ScoutBrief]:
        """Zero-key fallback using DuckDuckGo HTML search."""
        acquire_for_url("https://html.duckduckgo.com", rate_per_min=15, burst=3)
        try:
            resp = httpx.post(
                "https://html.duckduckgo.com/html/",
                data={"q": query},
                headers={"User-Agent": _BROWSER_UA},
                timeout=20.0,
                follow_redirects=True,
            )
            if resp.status_code >= 400:
                return []
            return self._parse_duckduckgo_html(market, resp.text, max_results=max_results)
        except Exception:
            return []

    def _parse_duckduckgo_html(
        self, market: MarketInfo, html: str, max_results: int = 4
    ) -> List[ScoutBrief]:
        soup = BeautifulSoup(html, "html.parser")
        out: List[ScoutBrief] = []
        for res in soup.select(".result"):
            a = res.select_one("a.result__a")
            snip = res.select_one(".result__snippet")
            if not a:
                continue
            href = a.get("href", "")
            if "uddg=" in href:
                qs = parse_qs(urlparse(href).query)
                href = unquote(qs.get("uddg", [href])[0])
            if not href.startswith("http"):
                continue
            out.append(
                ScoutBrief(
                    market_address=market.market_address,
                    source_url=href,
                    title=a.get_text(" ", strip=True),
                    raw_excerpt=snip.get_text(" ", strip=True) if snip else "",
                    requires_browser_capture=needs_browser_capture(href),
                )
            )
            if len(out) >= max_results:
                break
        return out

    def _search_official_apis(self, market: MarketInfo) -> List[ScoutBrief]:
        """Direct zero-key official APIs for specialized markets."""
        q = market.question.lower()
        out: List[ScoutBrief] = []
        if "elexon" in q or "indo" in q or "bmrs" in q:
            url = "https://data.elexon.co.uk/bmrs/api/v1/demand/outturn/summary"
            try:
                resp = httpx.get(url, timeout=15.0, headers={"User-Agent": _BROWSER_UA})
                if resp.status_code == 200:
                    data = resp.json()
                    snippet = str(data[:5]) if isinstance(data, list) else str(data)[:1200]
                    out.append(
                        ScoutBrief(
                            market_address=market.market_address,
                            source_url=url,
                            title="Elexon Insights BMRS Demand Outturn Summary",
                            raw_excerpt=snippet,
                            requires_browser_capture=False,
                        )
                    )
            except Exception:
                pass
        if "wikipedia" in q and "siteinfo" in q:
            url = "https://en.wikipedia.org/w/api.php?action=query&meta=siteinfo&siprop=statistics&format=json"
            try:
                resp = httpx.get(url, timeout=15.0, headers={"User-Agent": "ParliamentDistillMine/0.1.0"})
                if resp.status_code == 200:
                    stats = resp.json().get("query", {}).get("statistics", {})
                    out.append(
                        ScoutBrief(
                            market_address=market.market_address,
                            source_url=url,
                            title="English Wikipedia Live Siteinfo Statistics API",
                            raw_excerpt=f"Live Wikipedia siteinfo statistics: articles={stats.get('articles')}, pages={stats.get('pages')}, edits={stats.get('edits')}.",
                            requires_browser_capture=False,
                        )
                    )
            except Exception:
                pass
        if "kubernetes" in q and "release" in q:
            url = "https://api.github.com/repos/kubernetes/kubernetes/releases?per_page=8"
            try:
                resp = httpx.get(url, timeout=15.0, headers={"User-Agent": "ParliamentDistillMine/0.1.0"})
                if resp.status_code == 200:
                    rels = [
                        f"{r.get('tag_name')} (prerelease={r.get('prerelease')}, published_at={r.get('published_at')})"
                        for r in resp.json()[:8]
                    ]
                    out.append(
                        ScoutBrief(
                            market_address=market.market_address,
                            source_url="https://github.com/kubernetes/kubernetes/releases",
                            title="Kubernetes Official GitHub Releases",
                            raw_excerpt="Latest Kubernetes GitHub releases: " + "; ".join(rels),
                            requires_browser_capture=False,
                        )
                    )
            except Exception:
                pass
        if "oven-sh/bun" in q or ("bun" in q and "release" in q):
            url = "https://api.github.com/repos/oven-sh/bun/releases?per_page=8"
            try:
                resp = httpx.get(url, timeout=15.0, headers={"User-Agent": "ParliamentDistillMine/0.1.0"})
                if resp.status_code == 200:
                    rels = [
                        f"{r.get('tag_name')} (published_at={r.get('published_at')})"
                        for r in resp.json()[:8]
                    ]
                    out.append(
                        ScoutBrief(
                            market_address=market.market_address,
                            source_url="https://github.com/oven-sh/bun/releases",
                            title="Oven-sh/Bun Official GitHub Releases",
                            raw_excerpt="Latest Bun GitHub releases: " + "; ".join(rels),
                            requires_browser_capture=False,
                        )
                    )
            except Exception:
                pass
        if "nodejs.org" in q or "node.js" in q:
            url = "https://nodejs.org/dist/index.json"
            try:
                resp = httpx.get(url, timeout=15.0, headers={"User-Agent": "ParliamentDistillMine/0.1.0"})
                if resp.status_code == 200:
                    vers = [f"{r.get('version')} (date={r.get('date')})" for r in resp.json()[:8]]
                    out.append(
                        ScoutBrief(
                            market_address=market.market_address,
                            source_url=url,
                            title="Node.js Official Distribution Index",
                            raw_excerpt="Latest Node.js releases in dist/index.json: " + "; ".join(vers),
                            requires_browser_capture=False,
                        )
                    )
            except Exception:
                pass
        if "noaa swpc" in q or "k-index" in q:
            url = "https://services.swpc.noaa.gov/products/noaa-planetary-k-index.json"
            try:
                resp = httpx.get(url, timeout=15.0, headers={"User-Agent": "ParliamentDistillMine/0.1.0"})
                if resp.status_code == 200:
                    rows = resp.json()[-10:]
                    out.append(
                        ScoutBrief(
                            market_address=market.market_address,
                            source_url=url,
                            title="NOAA SWPC Planetary K-Index Feed",
                            raw_excerpt="Latest NOAA SWPC Kp entries: " + str(rows),
                            requires_browser_capture=False,
                        )
                    )
            except Exception:
                pass
        if "drupal" in q:
            url = "https://updates.drupal.org/release-history/drupal/current"
            try:
                resp = httpx.get(url, timeout=15.0, headers={"User-Agent": "ParliamentDistillMine/0.1.0"})
                if resp.status_code == 200:
                    soup = BeautifulSoup(resp.text, "xml")
                    rels = [
                        f"{r.find('version').get_text(strip=True)} ({r.find('date').get_text(strip=True) if r.find('date') else ''})"
                        for r in soup.find_all("release")[:8]
                        if r.find("version")
                    ]
                    out.append(
                        ScoutBrief(
                            market_address=market.market_address,
                            source_url="https://www.drupal.org/project/drupal/releases",
                            title="Drupal Official Release History XML",
                            raw_excerpt="Latest Drupal core releases: " + "; ".join(rels),
                            requires_browser_capture=False,
                        )
                    )
            except Exception:
                pass
        if "usdm" in q or "drought" in q:
            aoi = "IL" if "illinois" in q else ("MS" if "mississippi" in q else "")
            if aoi:
                url = (
                    f"https://usdmdataservices.unl.edu/api/StateStatistics/"
                    f"GetDroughtSeverityStatisticsByAreaPercent?aoi={aoi}&startdate=11/25/2026&enddate=12/09/2026&statisticsType=1"
                )
                try:
                    resp = httpx.get(url, timeout=15.0, headers={"User-Agent": "ParliamentDistillMine/0.1.0"})
                    if resp.status_code == 200:
                        out.append(
                            ScoutBrief(
                                market_address=market.market_address,
                                source_url=url,
                                title=f"USDM Official State Drought Statistics ({aoi})",
                                raw_excerpt=f"USDM {aoi} latest stats: " + str(resp.json()[:4]),
                                requires_browser_capture=False,
                            )
                        )
                except Exception:
                    pass
        if "central park" in q or "nws" in q:
            url = "https://api.weather.gov/gridpoints/OKX/33,37/forecast"
            try:
                resp = httpx.get(url, timeout=15.0, headers={"User-Agent": "ParliamentDistillMine/0.1.0"})
                if resp.status_code == 200:
                    periods = resp.json().get("properties", {}).get("periods", [])
                    summary = "; ".join(
                        f"{p.get('name')} ({p.get('startTime')}): {p.get('temperature')}°{p.get('temperatureUnit')} - {p.get('shortForecast')}"
                        for p in periods[:8]
                    )
                    out.append(
                        ScoutBrief(
                            market_address=market.market_address,
                            source_url=url,
                            title="NWS OKX (Central Park NYC) Official 7-Day Forecast",
                            raw_excerpt=summary[:1400],
                            requires_browser_capture=False,
                        )
                    )
            except Exception:
                pass
        if "ibge" in q or "ipca" in q:
            url = "https://servicodados.ibge.gov.br/api/v3/agregados/1737/periodos/-3/variaveis/63?localidades=N1[all]"
            try:
                resp = httpx.get(url, timeout=15.0, headers={"User-Agent": "ParliamentDistillMine/0.1.0"})
                if resp.status_code == 200:
                    out.append(
                        ScoutBrief(
                            market_address=market.market_address,
                            source_url=url,
                            title="IBGE Brazil IPCA Official API",
                            raw_excerpt="IBGE IPCA recent monthly series: " + str(resp.json())[:1200],
                            requires_browser_capture=False,
                        )
                    )
            except Exception:
                pass
        if "eia" in q and "gas storage" in q:
            url = "https://ir.eia.gov/ngs/ngs.html"
            try:
                resp = httpx.get(url, timeout=15.0, headers={"User-Agent": _BROWSER_UA})
                if resp.status_code == 200:
                    text = BeautifulSoup(resp.text, "html.parser").get_text(" ", strip=True)
                    out.append(
                        ScoutBrief(
                            market_address=market.market_address,
                            source_url=url,
                            title="EIA Weekly Natural Gas Storage Report",
                            raw_excerpt=text[:1400],
                            requires_browser_capture=False,
                        )
                    )
            except Exception:
                pass
        if "brighton" in q and "withdean" in q:
            url = "https://present.brighton-hove.gov.uk/ieListMeetings.aspx?CommitteeId=117"
            try:
                resp = httpx.get(url, timeout=15.0, headers={"User-Agent": _BROWSER_UA}, follow_redirects=True)
                if resp.status_code == 200:
                    text = BeautifulSoup(resp.text, "html.parser").get_text(" ", strip=True)
                    out.append(
                        ScoutBrief(
                            market_address=market.market_address,
                            source_url=url,
                            title="Brighton & Hove City Council Cabinet Agenda",
                            raw_excerpt=text[:1500],
                            requires_browser_capture=False,
                        )
                    )
            except Exception:
                pass
        if "uk ons" in q and "gdp" in q:
            url = "https://www.ons.gov.uk/economy/grossdomesticproductgdp/bulletins/gdpmonthlyestimateuk/latest"
            try:
                resp = httpx.get(url, timeout=15.0, headers={"User-Agent": _BROWSER_UA}, follow_redirects=True)
                if resp.status_code == 200:
                    text = BeautifulSoup(resp.text, "html.parser").get_text(" ", strip=True)
                    out.append(
                        ScoutBrief(
                            market_address=market.market_address,
                            source_url=url,
                            title="UK ONS Monthly GDP Estimate Latest Bulletin",
                            raw_excerpt=text[:1500],
                            requires_browser_capture=False,
                        )
                    )
            except Exception:
                pass
        if "bundestag" in q or "pflegeneuordnungsgesetz" in q:
            url = "https://www.bundestag.de/tagesordnung"
            try:
                resp = httpx.get(url, timeout=15.0, headers={"User-Agent": _BROWSER_UA}, follow_redirects=True)
                if resp.status_code == 200:
                    text = BeautifulSoup(resp.text, "html.parser").get_text(" ", strip=True)
                    out.append(
                        ScoutBrief(
                            market_address=market.market_address,
                            source_url=url,
                            title="Deutscher Bundestag Tagesordnung (Agenda)",
                            raw_excerpt=text[:1500],
                            language="de",
                            requires_browser_capture=False,
                        )
                    )
            except Exception:
                pass
        if "riigikogu" in q or "1037 se" in q:
            url = "https://www.riigikogu.ee/en/"
            try:
                resp = httpx.get(url, timeout=15.0, headers={"User-Agent": _BROWSER_UA}, follow_redirects=True)
                if resp.status_code == 200:
                    text = BeautifulSoup(resp.text, "html.parser").get_text(" ", strip=True)
                    out.append(
                        ScoutBrief(
                            market_address=market.market_address,
                            source_url=url,
                            title="Riigikogu (Parliament of Estonia) Official Portal",
                            raw_excerpt=text[:1500],
                            requires_browser_capture=False,
                        )
                    )
            except Exception:
                pass
        return out

    def _search_rss(self, market: MarketInfo, max_results: int = 2) -> List[ScoutBrief]:
        """Scan built-in RSS feeds for keyword overlap with the market question."""
        keywords = {
            w.lower()
            for w in re.findall(r"[A-Za-z]{4,}", market.question)
            if w.lower() not in {"will", "with", "that", "this", "from", "more", "than", "their"}
        }
        if not keywords:
            return []
        out: List[ScoutBrief] = []
        for _, feed_url in list(RSS_FEEDS.items())[:4]:
            try:
                resp = httpx.get(feed_url, timeout=10.0, headers={"User-Agent": _BROWSER_UA})
                if resp.status_code >= 400:
                    continue
                soup = BeautifulSoup(resp.text, "xml")
                for item in soup.find_all("item")[:15]:
                    title = item.title.get_text(strip=True) if item.title else ""
                    desc = item.description.get_text(" ", strip=True) if item.description else ""
                    link = item.link.get_text(strip=True) if item.link else ""
                    pub = item.pubDate.get_text(strip=True) if item.pubDate else None
                    haystack = f"{title} {desc}".lower()
                    if sum(1 for kw in keywords if kw in haystack) >= 2 and link.startswith("http"):
                        out.append(
                            ScoutBrief(
                                market_address=market.market_address,
                                source_url=link,
                                title=title,
                                published_at=pub,
                                raw_excerpt=desc[:800],
                                requires_browser_capture=needs_browser_capture(link),
                            )
                        )
                        if len(out) >= max_results:
                            return out
            except Exception:
                continue
        return out
