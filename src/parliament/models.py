"""Pydantic data models shared across the five ministers and MNEMO-lite memory."""

from __future__ import annotations

from datetime import datetime, timezone
from enum import Enum
from pathlib import Path
from typing import Any, Dict, List, Optional
from pydantic import BaseModel, Field


class Stance(str, Enum):
    YES = "YES"
    NO = "NO"
    NEUTRAL = "NEUTRAL"


class MarketInfo(BaseModel):
    market_address: str
    question: str
    category: str = "general"
    yes_probability: float = 0.5
    reward_pot_usdc: float = 0.0
    cutoff_at: Optional[datetime] = None
    close_at: Optional[datetime] = None
    submissions_used: int = 0
    max_submissions: int = 3
    opportunity_score: float = 0.0


class ScoutBrief(BaseModel):
    market_address: str
    source_url: str
    title: str
    language: str = "en"
    published_at: Optional[str] = None
    raw_excerpt: str
    requires_browser_capture: bool = False
    discovered_at: datetime = Field(default_factory=lambda: datetime.now(timezone.utc))


class EvidenceClaim(BaseModel):
    market_address: str
    claim_text: str
    quantitative_margin: Optional[str] = None
    stance: Stance
    source_url: str
    published_at: Optional[str] = None
    source_tier: str = "primary"  # primary | secondary | social
    confidence: float = 0.0
    fingerprint: str = ""


class CriticVerdict(BaseModel):
    approved: bool
    reason: str
    baseline_already_knows: bool = False
    estimated_delta_p: float = 0.0
    is_duplicate: bool = False
    cancels_prior_stance: bool = False
    matched_rules: List[str] = Field(default_factory=list)


class EvidenceBundle(BaseModel):
    market_address: str
    stance: Stance = Stance.NEUTRAL
    note_markdown: str
    links: List[str] = Field(default_factory=list)
    attachment_paths: List[Path] = Field(default_factory=list)
    manifest_path: Optional[Path] = None
    idempotency_key: str
    claim_fingerprint: str = ""


class SubmissionReceipt(BaseModel):
    submission_id: str
    market_address: str
    status: str
    verdict: Optional[str] = None
    rationale: Optional[str] = None
    judgment_reward_usdc: float = 0.0
    settlement_reward_usdc: float = 0.0
    raw_payload: Dict[str, Any] = Field(default_factory=dict)


class FeedbackEvent(BaseModel):
    event_type: str  # api_error | judge_fetch_fail | source_block | translation_issue | edge_case
    market_id: Optional[str] = None
    claim: Optional[str] = None
    source_url: str = ""
    error_message: str = ""
    screenshot_path: Optional[str] = None
    suggested_fix: str = ""
    severity: str = "major"  # critical | major | minor | info
    created_at: datetime = Field(default_factory=lambda: datetime.now(timezone.utc))
