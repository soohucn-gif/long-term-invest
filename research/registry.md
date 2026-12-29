# 投研标的覆盖注册表 (Target Company Coverage Registry)

> **单一事实来源（Single Source of Truth）**：本表统一维护 `long-term-invest` 仓库中全部研究标的的立项状态、报告基准日、上市/私募属性、公允价值区间与分周期投资评级。跨标的组合配置与相关性对比见 [`research/portfolio_comparison.md`](portfolio_comparison.md)。  
> **方法论依据**：[`framework/research_methodology.md`](../framework/research_methodology.md) | **最后更新**：2026-12-28  
> **数据纪律**：未经 **Stage 2 独立审计闸门（Gate 2）** 放行及 **Stage 3 IC 备忘录（`00_investment_memo.md`）** 定稿前，相应字段必须标记为 `待核实`、`待建模` 或 `待定`，严禁预填未经证实的估值或评级结论。

---

## 1. 标的覆盖队列总表

| 编号 | 公司 | 行业赛道 | 研究状态 | 报告日期 | 上市/私募状态 | 公允价值区间 | 短期(0-6M)/中期(6-24M)/长期(3-10Y)评级 | 报告目录 |
| :---: | :--- | :--- | :--- | :---: | :--- | :--- | :--- | :--- |
| **#1** | **SpaceX** | 商业航天 / 低轨卫星通信 / 国防太空 / AI 算力 (Aerospace, LEO Satcom, Defense & SI) | `已完成 (Completed)` | 2026-12-28 | 已上市 (`NASDAQ: SPCX`, 2026-06-12 IPO @ \$135) | \$55.90–\$109.61/股 *(Base DCF–主表SOTP折后; 审慎SOTP中枢 \$72.89; 全情景 \$7.29–\$221.47)* | 短期: 减持/回避 / 中期: 持有/观察 / 长期: 持有/观察 *(总分 6.18/10)* | [`research/companies/spacex/`](companies/spacex/) |
| **#2** | **Anthropic** | 前沿基础模型 / 企业级 AI (Frontier AI / Foundation Models) | `已完成 (Completed)` | 2026-12-28 | 已上市 (`NASDAQ: ANT`, 2026-11-19 IPO @ \$83) | \$43.80–\$50.90/股 *(Post-GS FD 18.292B; MC中位–审慎SOTP折后; Base DCF \$45.38; 宽口径含主表SOTP \$45.38–\$68.61; 01 SOM底 \$32.61; 全情景 \$9.76–\$176.10)* | 短期: 减持/回避 / 中期: 持有/观察 / 长期: 持有/观察 *(总分 5.92/10)* | [`research/companies/anthropic/`](companies/anthropic/) |

---

## 2. 研究状态生命周期定义

| 状态标签 | 含义 | 允许的更新时机 |
| :--- | :--- | :--- |
| `排队中 (Queued)` | 已确定纳入覆盖队列，分配编号与目录 `<slug>`，尚未启动 Stage 1 尽调 | 立项登记时 |
| `进行中 (In Progress)` | Stage 1 并行尽调或 Stage 2 建模/红队推进中 | 投研团队启动 Stage 1 时 |
| `审计中 (In Audit)` | 01–09 报告与量化模型已提交，正在由 Dept 10 执行事实核查与 Gate 2 审计 | Stage 2 末段 |
| `已完成 (Completed)` | Gate 2 审计通过（`PASS` / `PASS WITH NOTES`），`00_investment_memo.md` 已定稿并回填本表 | Stage 3 IC 终稿发布后 |
| `定期复盘 (Monitoring)` | 已完成深度报告，持续跟踪催化剂日历、财报/融资节点与 Kill-Switches | 后续季度/重大事件更新时 |
| `已归档 (Archived)` | 标的不再跟踪（如已被全现金并购退市或战略移出观察池） | IC 决议归档时 |

---

## 3. 新增标的（#3 及以后）接入标准作业程序 (Onboarding SOP)

每当决定覆盖第 **#3 家及后续目标公司**时，按以下 7 步标准流程接入：

### Step 1：分配编号与目录命名（`<slug>`）
- 顺延分配唯一编号（`#3`, `#4`, ...）。
- 确定 `<slug>`：全小写英文、数字或连字符，简洁无歧义（例如 `tsmc`、`nvidia`、`anduril`、`databricks`）。
- 目标目录路径统一为 `research/companies/<slug>/` 及子目录 `model/outputs/`。

### Step 2：在本注册表登记立项
- 在第 1 节「标的覆盖队列总表」追加一行。
- 初始字段填写规范：
  - 研究状态设为 `排队中 (Queued)` 或启动当日直接设为 `进行中 (In Progress)`。
  - 报告日期设为立项基准日（`YYYY-MM-DD`）或 `待排期 (TBD)`。
  - 上市/私募状态、公允价值区间、分周期评级统一填入 `待核实` / `待建模` / `待定`。

### Step 3：锁定环境与基准日
- 确认所有参与部门使用**同一报告基准日（As-Of Date）**，确保时效性一致（避免不同报告引用不同月份的股价或估值锚）。
- 检查 Python 量化环境可用性：
  ```bash
  /home/antigravity/.venv/bin/python -c "import pandas, numpy, yfinance, matplotlib, pytest; print('ENV OK')"
  ```

### Step 4：启动 Stage 1 并行尽调（7 份基础报告）
- 为每位部门负责人划定**唯一文件所有权**，避免多人并发修改同一文件：
  - Dept 01 → `01_industry_macro.md`
  - Dept 02 → `02_tech_product_dd.md`
  - Dept 03 → `03_business_competition.md`
  - Dept 04 → `04_financial_analysis.md`
  - Dept 05 → `05_management_governance.md`
  - Dept 06 → `06_regulatory_legal_risk.md`
  - Dept 08 → `08_catalysts_market_access.md`（优先核验最新上市/私募/IPO/并购状态与定价锚）
- 强制执行三级置信度标签：`[官方披露]`、`[权威媒体/研报估算]`、`[模型推算]`，每项关键数据附来源与日期。

### Step 5：通过 Gate 1 并执行 Stage 2（量化 + 红队 + 审计）
- 确认 Stage 1 核心输入与口径齐备后：
  - Dept 07 编写 `model/valuation.py`、`model/test_valuation.py`、生成 `model/outputs/`（`valuation_summary.json`、敏感性 CSV、全英文标注 PNG 图表，启用 `matplotlib.use("Agg")`），并撰写 `07_valuation_model.md`。
  - Dept 09 独立撰写 `09_red_team_premortem.md`（Steelman 做空论证 + 事前验尸）。
  - Dept 10 独立执行全量事实核查、跨文档数字对账与代码验证，运行：
    ```bash
    /home/antigravity/.venv/bin/python research/companies/<slug>/model/valuation.py
    /home/antigravity/.venv/bin/pytest research/companies/<slug>/model/test_valuation.py -v
    ```
    产出 `10_verification_audit.md` 并给出 `PASS` / `PASS WITH NOTES` / `FAIL` 结论。
- 将注册表状态更新为 `审计中 (In Audit)`；若审计结论为 `FAIL`，退回对应部门完成 P0 错误闭环后方可推进。

### Step 6：执行 Stage 3 IC 综合与注册表回填
- Dept 11 综合 `01`–`10` 报告产出 `00_investment_memo.md`，含 10 分制加权评分明细、分周期评级、入场/退出带、执行工具、仓位上限与 Kill-Switches。
- 核对 `00_investment_memo.md`、`07_valuation_model.md`、`10_verification_audit.md` 与 `model/outputs/valuation_summary.json` 核心数字 100% 一致后，更新本注册表对应行的：
  - **研究状态** → `已完成 (Completed)`
  - **报告日期** → 定稿基准日
  - **上市/私募状态** → 已核实状态（如 `上市 (NASDAQ: XXXX)` 或 `私募 (Pre-IPO)`）
  - **公允价值区间** → `Bear–Bull` 区间（括号标注 Base 基准值及币种/每股或总市值口径）
  - **短期/中期/长期评级** → 标准化评级标签（如 `持有 / 增持 / 强力买入`）

### Step 7：持续追踪与定期复盘
- 对已完成标的按催化剂日历或重大财报/融资/监管事件触发局部更新，每次重大修订须同步记录更新日期与版本变更日志，保持注册表实时准确。

---

## 4. 新标的立项快速核对清单 (Checklist)

- [ ] `<slug>` 唯一且符合全小写/数字/连字符规范
- [ ] 已在本表新增编号行，且未预填未经核实的估值或评级
- [ ] 已明确报告基准日（As-Of Date）与最新上市/私募核验任务
- [ ] 文件所有权已按部门严格切分，无人越界编辑他人文件
- [ ] Python 量化环境检查通过，准备执行 `valuation.py` 与 `pytest`
- [ ] 图表脚本强制声明 `matplotlib.use("Agg")` 且图内标签全英文
