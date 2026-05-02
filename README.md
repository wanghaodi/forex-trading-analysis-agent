# Forex & Gold Trading Analysis Agent

一个面向外汇与黄金交易的多 Agent 辅助分析系统，支持 XAU/USD、AUD/USD、DXY 等品种的盘前分析、交易计划生成、风控检查和交易复盘。

> 注意：本项目只做交易分析与风险控制辅助，不构成投资建议，也不会自动下单。

## 核心功能

- 宏观分析 Agent：整理美元指数、财经事件、市场情绪、利率预期等背景。
- 技术分析 Agent：识别趋势、支撑阻力、波动区间、突破/回踩结构。
- 跨品种关联 Agent：检查 XAU/USD、DXY、AUD/USD 等相关性与背离。
- 风控 Agent：根据账户资金、止损距离、风险比例计算建议仓位。
- 交易计划 Agent：输出条件化交易方案，而不是简单喊单。
- 复盘 Agent：记录交易执行情况，总结错误模式和改进建议。

## 快速开始

```bash
cd forex_agent
python -m venv .venv
source .venv/bin/activate  # Windows: .venv\\Scripts\\activate
pip install -r requirements.txt
```

复制配置文件：

```bash
cp .env.example .env
```

### 方式一：不使用大模型 API，本地规则模式运行

```bash
python run_agent.py --symbol XAUUSD --account 5000 --risk 1 --entry 2350 --stop 2342 --target 2368
```

### 方式二：使用 OpenAI API 增强分析

在 `.env` 中填写：

```bash
OPENAI_API_KEY=你的key
OPENAI_MODEL=gpt-4o-mini
```

然后运行：

```bash
python run_agent.py --symbol XAUUSD --account 5000 --risk 1 --entry 2350 --stop 2342 --target 2368 --use-llm
```

### 生成复盘

```bash
python review_trade.py --input examples/trade_review_example.json
```

## 输入说明

你可以在命令行中输入：

- `--symbol`：交易品种，如 XAUUSD、AUDUSD、EURUSD
- `--account`：账户资金，单位美元
- `--risk`：单笔风险百分比，如 1 表示 1%
- `--entry`：计划入场价
- `--stop`：止损价
- `--target`：止盈目标价
- `--session`：交易时段，可选 asia/europe/us/auto
- `--bias`：人工给定方向，可选 bullish/bearish/neutral/auto
- `--notes`：你手动补充的市场信息

## 输出

系统会在 `outputs/` 目录下生成 Markdown 分析报告。

## 项目结构

```text
forex_agent/
  forex_agent/
    agents.py          # 多 Agent 定义
    config.py          # 配置读取
    data.py            # 市场数据与手动输入封装
    models.py          # 数据结构
    orchestrator.py    # Agent 编排逻辑
    risk.py            # 仓位与风险计算
    utils.py           # 工具函数
  run_agent.py         # 盘前分析入口
  review_trade.py      # 交易复盘入口
  requirements.txt
  .env.example
  examples/
```

## 重要免责声明

本系统输出仅用于教育、研究和交易流程管理，不保证盈利，不构成任何金融投资建议。外汇与贵金属交易具有高风险，使用者需要自行承担交易风险。
