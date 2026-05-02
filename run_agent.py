from __future__ import annotations

import argparse
from pathlib import Path

from rich.console import Console
from rich.markdown import Markdown

from forex_agent.models import MarketContext, TradeIdea
from forex_agent.orchestrator import ForexAnalysisOrchestrator
from forex_agent.utils import ensure_outputs_dir, report_filename


def parse_args() -> argparse.Namespace:
    parser = argparse.ArgumentParser(description="Forex & Gold multi-agent analysis tool")
    parser.add_argument("--symbol", default="XAUUSD", help="交易品种，例如 XAUUSD、AUDUSD、EURUSD")
    parser.add_argument("--account", type=float, required=True, help="账户资金，单位 USD")
    parser.add_argument("--risk", type=float, default=1.0, help="单笔风险百分比，例如 1 表示 1%")
    parser.add_argument("--entry", type=float, required=True, help="计划入场价")
    parser.add_argument("--stop", type=float, required=True, help="止损价")
    parser.add_argument("--target", type=float, default=None, help="止盈价")
    parser.add_argument("--session", default="auto", choices=["asia", "europe", "us", "auto"], help="交易时段")
    parser.add_argument("--bias", default="neutral", choices=["bullish", "bearish", "neutral"], help="人工方向偏好")
    parser.add_argument("--dxy", default="未提供", help="美元指数背景")
    parser.add_argument("--events", default="未提供", help="重要财经事件")
    parser.add_argument("--related", default="未提供", help="相关品种信息")
    parser.add_argument("--notes", default="", help="补充备注")
    parser.add_argument("--use-llm", action="store_true", help="使用 OpenAI API 增强分析，需要 .env 中配置 OPENAI_API_KEY")
    return parser.parse_args()


def main() -> None:
    args = parse_args()
    ctx = MarketContext(
        symbol=args.symbol,
        session=args.session,
        bias=args.bias,
        notes=args.notes,
        dxy_context=args.dxy,
        macro_events=args.events,
        related_assets=args.related,
    )
    idea = TradeIdea(
        entry=args.entry,
        stop=args.stop,
        target=args.target,
        account_size=args.account,
        risk_percent=args.risk,
    )
    orchestrator = ForexAnalysisOrchestrator()
    results = orchestrator.run(ctx, idea, use_llm=args.use_llm)
    report = orchestrator.render_markdown(ctx, idea, results)

    out_dir = ensure_outputs_dir()
    path: Path = out_dir / report_filename(args.symbol)
    path.write_text(report, encoding="utf-8")

    console = Console()
    console.print(Markdown(report))
    console.print(f"\n[green]报告已保存：{path}[/green]")


if __name__ == "__main__":
    main()
