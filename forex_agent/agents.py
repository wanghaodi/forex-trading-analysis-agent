from __future__ import annotations

from typing import Optional

try:
    from openai import OpenAI
except ImportError:  # optional dependency; only needed when --use-llm is enabled
    OpenAI = None

from .config import get_settings
from .models import MarketContext, TradeIdea, AgentResult
from .risk import calculate_risk


def call_llm(system: str, user: str) -> Optional[str]:
    settings = get_settings()
    if not settings.openai_api_key:
        return None
    if OpenAI is None:
        return "未安装 openai 包，已跳过 LLM 增强分析。请先 pip install -r requirements.txt。"
    client = OpenAI(api_key=settings.openai_api_key)
    resp = client.chat.completions.create(
        model=settings.openai_model,
        messages=[{"role": "system", "content": system}, {"role": "user", "content": user}],
        temperature=0.3,
    )
    return resp.choices[0].message.content


class BaseAgent:
    name = "BaseAgent"

    def run(self, ctx: MarketContext, idea: TradeIdea, use_llm: bool = False) -> AgentResult:
        raise NotImplementedError


class MacroAgent(BaseAgent):
    name = "宏观分析 Agent"

    def run(self, ctx: MarketContext, idea: TradeIdea, use_llm: bool = False) -> AgentResult:
        details = [
            f"目标品种：{ctx.symbol}",
            f"美元指数背景：{ctx.dxy_context}",
            f"重要事件：{ctx.macro_events}",
            "检查重点：是否临近 CPI、非农、FOMC、央行利率决议、PMI 等高波动事件。",
        ]
        summary = "宏观层面优先判断美元方向、风险偏好和重大数据窗口，避免在高不确定性时段盲目进场。"
        if use_llm:
            llm = call_llm(
                "你是谨慎的外汇宏观分析助手，只做风险提示，不做保证收益的建议。",
                f"请分析以下外汇交易宏观背景，并给出谨慎结论：{ctx}",
            )
            if llm:
                summary = llm
        return AgentResult(self.name, summary, details, score=1)


class SessionAgent(BaseAgent):
    name = "交易时段 Agent"

    def run(self, ctx: MarketContext, idea: TradeIdea, use_llm: bool = False) -> AgentResult:
        session_map = {
            "asia": "亚洲盘通常波动较温和，适合观察区间和假突破，不宜过度追单。",
            "europe": "欧洲盘流动性开始增强，容易出现方向试探、突破或回踩确认。",
            "us": "美盘波动通常较强，特别是数据公布和美股开盘前后，需要控制滑点与止损。",
            "auto": "未指定时段，建议结合当前本地时间和财经日历判断流动性窗口。",
        }
        return AgentResult(
            self.name,
            session_map.get(ctx.session, session_map["auto"]),
            ["检查当前是否处于重大数据公布前后 15–30 分钟。", "检查点差是否扩大，避免在流动性不足时强行进场。"],
            score=1,
        )


class TechnicalAgent(BaseAgent):
    name = "技术结构 Agent"

    def run(self, ctx: MarketContext, idea: TradeIdea, use_llm: bool = False) -> AgentResult:
        direction = "多头" if idea.target and idea.target > idea.entry else "空头或震荡"
        details = [
            f"计划方向初判：{direction}",
            f"入场价：{idea.entry}",
            f"止损价：{idea.stop}",
            f"止盈价：{idea.target if idea.target is not None else '未设置'}",
            "建议人工标注：前高/前低、支撑阻力、趋势线、FVG、BOS、CHOCH、流动性扫单区域。",
        ]
        summary = "技术层面应确认价格是否处于关键区间附近；若已经远离入场区，优先等待回踩或重新评估盈亏比。"
        if use_llm:
            llm = call_llm(
                "你是外汇技术分析助手。输出条件化计划，不要直接喊单。",
                f"交易品种 {ctx.symbol}，入场 {idea.entry}，止损 {idea.stop}，止盈 {idea.target}，补充信息：{ctx.notes}。请分析技术结构。",
            )
            if llm:
                summary = llm
        return AgentResult(self.name, summary, details, score=1)


class CorrelationAgent(BaseAgent):
    name = "跨品种关联 Agent"

    def run(self, ctx: MarketContext, idea: TradeIdea, use_llm: bool = False) -> AgentResult:
        details = [
            f"相关品种信息：{ctx.related_assets}",
            "XAU/USD 通常需要同步观察 DXY、美债收益率和风险偏好。",
            "AUD/USD 通常需要关注美元方向、商品情绪、中国相关数据和风险资产表现。",
        ]
        summary = "若目标品种方向与美元指数或相关品种信号明显背离，应降低信心或等待确认。"
        return AgentResult(self.name, summary, details, score=1)


class RiskAgent(BaseAgent):
    name = "风控 Agent"

    def run(self, ctx: MarketContext, idea: TradeIdea, use_llm: bool = False) -> AgentResult:
        rr = calculate_risk(ctx.symbol, idea)
        details = [
            f"账户资金：${idea.account_size:,.2f}",
            f"单笔风险：{idea.risk_percent}% ≈ ${rr.risk_amount:,.2f}",
            f"价格止损距离：{rr.price_risk}",
            f"估算持仓单位：{rr.position_units}",
            f"估算标准手数：{rr.lots_estimate}",
            f"盈亏比：{rr.reward_risk_ratio if rr.reward_risk_ratio is not None else '未计算'}",
        ]
        details.extend([f"风险提示：{w}" for w in rr.warnings])
        summary = "风控优先级高于方向判断。只有当止损、仓位和盈亏比都可接受时，交易计划才进入可执行状态。"
        return AgentResult(self.name, summary, details, score=2)


class PlanAgent(BaseAgent):
    name = "交易计划 Agent"

    def run(self, ctx: MarketContext, idea: TradeIdea, use_llm: bool = False) -> AgentResult:
        long_plan = idea.target is not None and idea.target > idea.entry
        if long_plan:
            scenario = [
                f"多头方案：只有当价格在 {idea.entry} 附近获得支撑并出现确认信号时，才考虑执行。",
                f"失效条件：价格跌破 {idea.stop} 或突破后快速回落，说明原多头逻辑失效。",
                f"目标区域：优先观察 {idea.target} 附近是否出现减仓或止盈条件。",
            ]
        else:
            scenario = [
                f"空头/防守方案：只有当价格在 {idea.entry} 附近承压并出现确认信号时，才考虑执行。",
                f"失效条件：价格上破 {idea.stop} 或回踩不破，说明原空头逻辑失效。",
                f"目标区域：优先观察 {idea.target if idea.target else '下方支撑'} 附近的止盈条件。",
            ]
        details = scenario + [
            "观望条件：重大数据公布前、点差异常扩大、价格已经远离计划入场区、盈亏比不足。",
            "执行纪律：不因临时情绪追单；未到入场条件不交易；触发失效条件直接放弃原计划。",
        ]
        summary = "最终计划采用条件化表达：先定义入场前提，再定义失效条件，最后定义止盈和观望条件。"
        return AgentResult(self.name, summary, details, score=2)
