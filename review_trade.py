from __future__ import annotations

import argparse
import json
from pathlib import Path
from datetime import datetime

from rich.console import Console
from rich.markdown import Markdown


def parse_args() -> argparse.Namespace:
    parser = argparse.ArgumentParser(description="Trade review generator")
    parser.add_argument("--input", required=True, help="复盘 JSON 文件路径")
    return parser.parse_args()


def main() -> None:
    args = parse_args()
    data = json.loads(Path(args.input).read_text(encoding="utf-8"))
    planned = data.get("planned", {})
    actual = data.get("actual", {})
    mistakes = []
    if actual.get("entry") != planned.get("entry"):
        mistakes.append("实际入场价与计划入场价不一致，需要检查是否追单或提前入场。")
    if actual.get("stop_moved"):
        mistakes.append("交易中移动止损，需要判断是否违反原计划。")
    if actual.get("overtrading"):
        mistakes.append("存在过度交易迹象，建议降低交易频率。")
    if actual.get("revenge_trade"):
        mistakes.append("存在亏损后报复性交易迹象，应暂停交易并复盘。")
    if not mistakes:
        mistakes.append("未发现明显纪律问题，但仍建议记录入场理由和执行截图。")

    report = [
        "# 交易复盘报告",
        "",
        f"生成时间：{datetime.now().strftime('%Y-%m-%d %H:%M:%S')}",
        "",
        "## 计划 vs 实际",
        "",
        f"- 计划入场：{planned.get('entry')}",
        f"- 实际入场：{actual.get('entry')}",
        f"- 计划止损：{planned.get('stop')}",
        f"- 实际结果：{actual.get('result')}",
        "",
        "## 执行问题",
        "",
    ]
    report.extend([f"- {m}" for m in mistakes])
    report.extend([
        "",
        "## 下一次改进",
        "",
        "- 下一次交易前必须写清楚入场条件、失效条件和最大亏损。",
        "- 若价格没有到达计划区域，不做临时追单。",
        "- 连续亏损后暂停交易，先完成复盘。",
    ])
    text = "\n".join(report)
    out = Path("outputs")
    out.mkdir(exist_ok=True)
    path = out / f"{datetime.now().strftime('%Y%m%d_%H%M%S')}_trade_review.md"
    path.write_text(text, encoding="utf-8")
    console = Console()
    console.print(Markdown(text))
    console.print(f"\n[green]复盘报告已保存：{path}[/green]")


if __name__ == "__main__":
    main()
