from __future__ import annotations

from dataclasses import dataclass, field
from datetime import datetime
from typing import Literal, Optional

Direction = Literal["bullish", "bearish", "neutral"]
Session = Literal["asia", "europe", "us", "auto"]


@dataclass
class MarketContext:
    symbol: str
    session: Session = "auto"
    bias: Direction = "neutral"
    notes: str = ""
    dxy_context: str = "未提供美元指数信息"
    macro_events: str = "未提供财经日历/宏观事件"
    related_assets: str = "未提供相关品种信息"
    timestamp: str = field(default_factory=lambda: datetime.now().strftime("%Y-%m-%d %H:%M:%S"))


@dataclass
class TradeIdea:
    entry: float
    stop: float
    target: Optional[float] = None
    account_size: float = 0.0
    risk_percent: float = 1.0
    contract_size: Optional[float] = None


@dataclass
class AgentResult:
    name: str
    summary: str
    details: list[str] = field(default_factory=list)
    score: int = 0


@dataclass
class RiskResult:
    risk_amount: float
    price_risk: float
    position_units: float
    lots_estimate: float
    reward_risk_ratio: Optional[float]
    warnings: list[str]
