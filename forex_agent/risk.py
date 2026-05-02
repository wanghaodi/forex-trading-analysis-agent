from __future__ import annotations

from .models import TradeIdea, RiskResult


def default_contract_size(symbol: str) -> float:
    """Return a practical default contract size for 1 standard lot.

    These are common conventions, but brokers may differ:
    - XAUUSD: 100 oz per standard lot
    - Most FX pairs: 100,000 base currency units per standard lot
    """
    s = symbol.upper().replace("/", "")
    if s in {"XAUUSD", "GOLD"}:
        return 100.0
    return 100_000.0


def calculate_risk(symbol: str, idea: TradeIdea) -> RiskResult:
    warnings: list[str] = []
    if idea.account_size <= 0:
        warnings.append("账户资金未设置或不合法，无法计算真实风险金额。")
    if idea.risk_percent <= 0 or idea.risk_percent > 5:
        warnings.append("单笔风险比例异常，建议大多数情况下控制在 0.5%–2%。")

    price_risk = abs(idea.entry - idea.stop)
    if price_risk <= 0:
        warnings.append("入场价与止损价相同，无法计算仓位。")
        price_risk = 1e-9

    risk_amount = idea.account_size * idea.risk_percent / 100
    contract_size = idea.contract_size or default_contract_size(symbol)

    # units means underlying units. lots_estimate = units / contract_size.
    # For XAUUSD, unit can be ounce; for FX, unit can be base currency unit.
    position_units = risk_amount / price_risk if risk_amount > 0 else 0
    lots_estimate = position_units / contract_size

    rr = None
    if idea.target is not None:
        reward = abs(idea.target - idea.entry)
        rr = reward / price_risk if price_risk > 0 else None
        if rr is not None and rr < 1:
            warnings.append("当前盈亏比低于 1:1，除非胜率极高，否则不建议执行。")
        elif rr is not None and rr < 1.5:
            warnings.append("当前盈亏比偏低，建议等待更好的入场位置或优化止盈/止损。")

    if idea.risk_percent > 2:
        warnings.append("单笔风险超过 2%，对高杠杆外汇账户来说偏激进。")

    return RiskResult(
        risk_amount=round(risk_amount, 2),
        price_risk=round(price_risk, 5),
        position_units=round(position_units, 4),
        lots_estimate=round(lots_estimate, 4),
        reward_risk_ratio=round(rr, 2) if rr is not None else None,
        warnings=warnings,
    )
