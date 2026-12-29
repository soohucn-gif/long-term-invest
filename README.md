# long-term-invest — 机构级多学科长期投资研究仓库

本仓库是一个可复用、可审计、可复现的**机构级多学科投资研究体系**（Institutional-Grade Investment Research Repository），专注于前沿硬科技、AI 与结构性长周期复合增长标的的深度基本面研究与量化估值。

---

## 核心特性

- **11 部门多学科协同（+ 框架架构师）**：整合卖方投行研究（ER/IB）、战略咨询商业尽调（CDD）、对冲/私募基本面基金、硬科技风投（Deep-Tech VC）、法律监管合规、量化估值、红队做空事前验尸（Red-Team Pre-Mortem）、独立审计复核与投资委员会（IC）PM 决策。
- **三阶段流水线与审计闸门**：`Stage 1 并行尽调 → Gate 1 口径对齐 → Stage 2 估值/红队/独立审计 → Gate 2 放行 → Stage 3 IC 综合备忘录`。
- **严格数据溯源三级标签**：所有关键指标强制标注信源、日期及 `[官方披露]`、`[权威媒体/研报估算]` 或 `[模型推算]`，拒绝无来源论断与过期数据混用。
- **分周期买卖决策框架**：解耦**短期（0–6M）**、**中期（6–24M）**与**长期（3–10Y）**三个投资维度，独立给出评级、入场/退出估值带、执行工具、仓位上限与止损证伪条件（Kill-Switches）。
- **可复现量化建模与可视化**：以 Python 脚本（SOTP / DCF / 可比倍数 / 敏感性矩阵）配合 `pytest` 自动化测试及无头英文图表（防 CJK 字体乱码）支撑全部结论。

---

## 仓库目录结构

```text
long-term-invest/
├── README.md                          # 仓库总览（本文件）
├── framework/
│   └── research_methodology.md        # 11 部门投研方法论、评分标准、审计闸门与可视化规范
└── research/
    ├── registry.md                    # 标的覆盖队列总表与新标的接入 SOP
    ├── portfolio_comparison.md        # 跨公司组合配置与相关性对比总备忘录（SPCX vs ANT）
    └── companies/
        └── <slug>/                    # 各标的独立目录（如 spacex、anthropic）
            ├── 00_investment_memo.md          # IC 最终投资备忘录（高管总入口）
            ├── 01_industry_macro.md           # 行业空间、利润池与宏观商业尽调
            ├── 02_tech_product_dd.md          # 硬科技、工程路线图与产品尽调
            ├── 03_business_competition.md     # 商业模式、护城河与竞争情报
            ├── 04_financial_analysis.md       # 财务会计、FCF 与融资估值尽调
            ├── 05_management_governance.md    # 管理层、组织文化与公司治理
            ├── 06_regulatory_legal_risk.md    # 法律合规、监管与地缘风险
            ├── 07_valuation_model.md          # 量化估值与敏感性分析报告
            ├── 08_catalysts_market_access.md  # 资本市场状态、参与通道与催化剂
            ├── 09_bear_case_red_team.md       # 红队做空论证与事前验尸（注：部分旧目录曾命名 red_team_premortem）
            ├── 10_verification_audit.md       # 独立事实核查与审计报告
            └── model/
                ├── valuation.py               # 主估值与图表生成脚本
                ├── test_valuation.py          # pytest 单元测试
                └── outputs/                   # JSON/CSV 估值结果与英文标注图表
```

---

## 核心导航

- **完整投研方法论与标准规范**：[`framework/research_methodology.md`](framework/research_methodology.md)
- **标的覆盖队列与接入 SOP**：[`research/registry.md`](research/registry.md)
- **跨公司组合配置总备忘录（SpaceX vs Anthropic）**：[`research/portfolio_comparison.md`](research/portfolio_comparison.md)
- **旗舰标的投资委员会备忘录（IC Memos）**：
  - **#1 SpaceX (`NASDAQ: SPCX`)**：[`research/companies/spacex/00_investment_memo.md`](research/companies/spacex/00_investment_memo.md)
  - **#2 Anthropic (`NASDAQ: ANT`)**：[`research/companies/anthropic/00_investment_memo.md`](research/companies/anthropic/00_investment_memo.md)

### 当前覆盖队列概览

| 编号 | 公司 | 上市代码 | 行业赛道 | 研究状态 | 报告日期 | 综合评分 | 核心 IC 备忘录 | 报告目录 |
| :---: | :--- | :---: | :--- | :--- | :---: | :---: | :--- | :--- |
| **#1** | **SpaceX** | `NASDAQ: SPCX` | 商业航天 / 低轨卫星通信 / 国防太空 / AI 算力 | `已完成 (Completed)` | 2026-12-28 | **`6.18 / 10`** | [`00_investment_memo.md`](research/companies/spacex/00_investment_memo.md) | [`spacex/`](research/companies/spacex/) |
| **#2** | **Anthropic** | `NASDAQ: ANT` | 前沿基础模型 / 企业级 AI | `已完成 (Completed)` | 2026-12-28 | **`5.92 / 10`** | [`00_investment_memo.md`](research/companies/anthropic/00_investment_memo.md) | [`anthropic/`](research/companies/anthropic/) |

> 完整字段（公允价值区间、分周期评级、稀释口径及审计状态）以 [`research/registry.md`](research/registry.md) 为准；跨标的组合风险预算与配对交易见 [`research/portfolio_comparison.md`](research/portfolio_comparison.md)。

---

## Python 量化环境说明

本仓库使用 `uv` + `pyproject.toml` / `uv.lock`（并配合 `.agents/environment.json` 自动初始化）管理仓库级虚拟环境，运行量化估值、敏感性模拟、绘图与单元测试：

- **解释器路径**：`.venv/bin/python`（Python 3.12.16，执行 `uv sync` 自动创建并同步）
- **核心依赖**（锁定于 `uv.lock`）：
  - `pandas`
  - `numpy`
  - `yfinance`
  - `matplotlib`
  - `pytest`（dev dependency group）
- **图表规范**：所有绘图脚本须使用 `matplotlib.use("Agg")` 无头后端，且图内标题、坐标轴、图例与脚注统一采用英文，避免 Linux 无头环境下中文字体缺失导致乱码。

### 常用运行与验证命令

```bash
# 0. 安装/同步仓库级虚拟环境（新克隆环境首次运行，或通过 .agents/environment.json 自动完成）
uv sync

# 1. 验证量化环境依赖
uv run python -c "import pandas, numpy, yfinance, matplotlib, pytest; print('ENV OK')"

# 2. 运行指定标的估值模型并生成 outputs/（将 <slug> 替换为目标目录名，如 spacex）
uv run python research/companies/<slug>/model/valuation.py

# 3. 执行量化模型自动化审计测试
uv run pytest research/companies/<slug>/model/test_valuation.py -v
```

---

## 如何开展新标的研究

1. 阅读 [`framework/research_methodology.md`](framework/research_methodology.md) 明确 11 部门分工、三级置信度标签、10 分制评分权重与审计闸门要求。
2. 按 [`research/registry.md`](research/registry.md) 中的 **接入 SOP（#3 及以后）** 分配编号与 `<slug>`，登记队列并锁定报告基准日（As-Of Date）。
3. 依次推进 **Stage 1（并行基本面与市场尽调）** → **Stage 2（Python 估值建模、红队做空事前验尸与独立审计）** → **Stage 3（IC 备忘录定稿与注册表回填）**。
4. 交付后围绕 `08_catalysts_market_access.md` 催化剂日历与 `00_investment_memo.md` Kill-Switches 持续跟踪复盘。

---

> **免责声明**：本仓库内容为内部机构级投研分析框架与模拟研究文档，仅用于信息整理与投资方法论探讨，不构成任何公开募股、证券买卖要约或面向公众的投资建议。