from __future__ import annotations

from .agents import MacroAgent, SessionAgent, TechnicalAgent, CorrelationAgent, RiskAgent, PlanAgent
from .models import MarketContext, TradeIdea, AgentResult


class ForexAnalysisOrchestrator:
    def __init__(self) -> None:
        self.agents = [
            MacroAgent(),
            SessionAgent(),
            TechnicalAgent(),
            CorrelationAgent(),
            RiskAgent(),
            PlanAgent(),
        ]

    def run(self, ctx: MarketContext, idea: TradeIdea, use_llm: bool = False) -> list[AgentResult]:
        return [agent.run(ctx, idea, use_llm=use_llm) for agent in self.agents]

    def render_markdown(self, ctx: MarketContext, idea: TradeIdea, results: list[AgentResult]) -> str:
        lines: list[str] = []
        lines.append(f"# {ctx.symbol} 交易分析报告")
        lines.append("")
        lines.append(f"生成时间：{ctx.timestamp}")
        lines.append("")
        lines.append("## 一、输入信息")
        lines.append("")
        lines.append(f"- 交易品种：{ctx.symbol}")
        lines.append(f"- 交易时段：{ctx.session}")
        lines.append(f"- 人工方向偏好：{ctx.bias}")
        lines.append(f"- 计划入场价：{idea.entry}")
        lines.append(f"- 止损价：{idea.stop}")
        lines.append(f"- 止盈价：{idea.target if idea.target is not None else '未设置'}")
        lines.append(f"- 账户资金：${idea.account_size:,.2f}")
        lines.append(f"- 单笔风险比例：{idea.risk_percent}%")
        if ctx.notes:
            lines.append(f"- 补充备注：{ctx.notes}")
        lines.append("")
        lines.append("## 二、多 Agent 分析结果")
        for r in results:
            lines.append("")
            lines.append(f"### {r.name}")
            lines.append("")
            lines.append(r.summary)
            lines.append("")
            for d in r.details:
                lines.append(f"- {d}")
        lines.append("")
        lines.append("## 三、最终执行清单")
        lines.append("")
        checklist = [
            "是否明确今日重大财经事件和数据公布时间？",
            "是否确认美元指数/相关品种没有明显反向信号？",
            "是否等待价格到达计划入场区，而不是追单？",
            "是否提前写清楚止损、止盈和失效条件？",
            "是否确认单笔风险不超过账户可承受范围？",
            "如果连续亏损，是否停止交易并复盘？",
        ]
        for item in checklist:
            lines.append(f"- [ ] {item}")
        lines.append("")
        lines.append("## 四、免责声明")
        lines.append("")
        lines.append("本报告仅用于交易流程管理、风险检查和学习研究，不构成任何投资建议，不保证盈利。外汇与贵金属交易具有高风险，使用者需自行承担交易结果。")
        lines.append("")
        return "\n".join(lines)
