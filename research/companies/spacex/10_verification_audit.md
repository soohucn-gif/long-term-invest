# SpaceX（NASDAQ: `SPCX`）独立研究合规与事实核验审计报告

> **审计部门**：10 Research Compliance & Fact-Verification Auditor（`spx-verifier`）  
> **审计对象**：SpaceX 投研报告套件 `01`–`09`、[valuation.py](file:///home/antigravity/soohucn-gif/long-term-invest/research/companies/spacex/model/valuation.py)、[test_valuation.py](file:///home/antigravity/soohucn-gif/long-term-invest/research/companies/spacex/model/test_valuation.py)、[valuation_summary.json](file:///home/antigravity/soohucn-gif/long-term-invest/research/companies/spacex/model/outputs/valuation_summary.json) 及 3 张估值图表  
> **审计基准日**：2026年12月28日（行情定价锚：2026年12月24日收盘 **\$155.15**）  
> **置信度标签**：`[官方披露]` = SEC EDGAR（424B4 / 10-Q / 8-K / 13G）与 FCC 官方文件；`[权威媒体/研报估算]` = 实时联网抽检之权威媒体、轨道数据库与行情平台（2026年11–12月）；`[模型推算]` = 复算校验、敏感性及统计验证。

---

## 1. 审计总评与签署结论

### **签署结论：`PASS WITH DOCUMENTED CAVEATS`（附保留说明通过）**

| 审计维度 | 评级 | 核心核验结论 |
| :--- | :---: | :--- |
| **1. 估值模型复跑与自动化测试** | **✅ PASS** | 经 `#24` 整改发单及 `#25` 修订后，v2 [valuation.py](file:///home/antigravity/soohucn-gif/long-term-invest/research/companies/spacex/model/valuation.py) 退出码 `0`；[test_valuation.py](file:///home/antigravity/soohucn-gif/long-term-invest/research/companies/spacex/model/test_valuation.py) **`9/9 passed in 1.06s`**；26 项关键定量指标与 [07_valuation_model.md](file:///home/antigravity/soohucn-gif/long-term-invest/research/companies/spacex/07_valuation_model.md) **100% 精确同步（0 处旧值残留）**；3 张 PNG 均为高清英文图表、无缺字截断。 |
| **2. 10 大关键事实联网独立抽检** | **✅ PASS** | 全部 10 组核心 2025–2026 事实均通过实时 `google_search` 交叉核验至 SEC / FCC / 轨道追踪器 / 主流金融数据源，无重大事实捏造或方向性错配。 |
| **3. 跨报告数字一致性对账** | **⚠️ PASS (Caveats)** | 发现 10 项口径/时点差异（如股本 `13.579B` vs `13.581B`、在轨卫星 `11,188` vs `11,154`、入轨载荷 `2,008t` vs `1,900.2t`、D2C 月活 `7.4M` vs `22M+`、Q4 FCF `-\$25.5B` vs `-\$28.03B`、`DXYZ` Saba 持股 `>10.89%` vs `~12%`），均属时点或统计定义差异而非算术造假，已在第 4 节给出供 `spx-ic` 直接采信的**统一主口径**。 |
| **4. 红队 `#22` 质询裁决与闭环** | **✅ PASS (Closed)** | 独立裁决确认 3 项 Major 问题 + 2 项 Moderate/Minor 修正项，全部经 `@spx-val` 在 `#25` 闭环修复并由本席复跑确认。提示 `09` §5.5 保留的是修订前 v1 快照数据，投委会应采信 v2 [07_valuation_model.md](file:///home/antigravity/soohucn-gif/long-term-invest/research/companies/spacex/07_valuation_model.md) 数值。 |
| **5. 文档完整性与合规性** | **✅ PASS** | `01`–`09` 全部存在（单篇 32.3–65.7 KB、238–396 行、3,591–12,556 个汉字），均具规范三类置信度标签，**零占位符、零可疑/伪造 URL**。 |

> **关键保留说明（Documented Caveats，供 `spx-ic` 决策披露）**：
> 1. **尚缺首份年报（FY2026 Form 10-K）**：`Starshield` 独立营收、`Products vs Services`（2026 Q1–Q3）及精确资产负债表附注（如 GPU 分品类折旧年限）须待 2027 Q1 10-K 披露后复核；
> 2. **v1/v2 时点差异**：[09_bear_case_red_team.md](file:///home/antigravity/soohucn-gif/long-term-invest/research/companies/spacex/09_bear_case_red_team.md) §5.5 记录的是审计整改前 v1 `07` 数值（Base DCF `\$57.65` / Base SOTP `\$110.47`），**最终投委会采信基准为整改后 v2**：Base DCF GGM 折后 **`\$55.90`**（备考年末净现金 `+\$22.98B`）、主表 Base SOTP 折后 **`\$109.61`**（Q3 账面净现金 `+\$51.01B`）、可比锚定纪律化 SOTP Base 折后 **`\$72.89`**；
> 3. **2036E SI 4Y GPU 折旧税盾公式微差**：`spx-val` 压力测试保持 EBIT 不变仅上调 CapEx（`ΔFCFF = -\$35B` → `\$42.78/股`），较红队同步上调 D&A 抵税口径（`ΔFCFF = -\$27.65B` → `\$45.55–\$47.79/股`）略更保守，均属合理压力边界。

---

## 2. 估值模型复跑、测试与图表审计表

### 2.1 Python 模型与 Pytest 复跑记录（整改前 v1 vs 整改后 v2）

| 审计阶段 | 执行命令 | 退出码 | Pytest 结果 | 耗时 | 核心模型输出快照（13.581B 基础股 / 折后） |
| :--- | :--- | :---: | :---: | :---: | :--- |
| **初审 v1** | `/home/antigravity/.venv/bin/python .../model/valuation.py` + `pytest -v` | `0` | `8/8 passed` | `1.13s` | DCF(GGM): `\$8.84 / \$57.65 / \$193.90`；SOTP: `\$38.02 / \$110.47 / \$222.98`；MC 中位 `\$59.39`（`P(>\$155.15)=0.08%`） |
| **复审 v2**（`#25` 修复后） | `/home/antigravity/.venv/bin/python .../model/valuation.py` + `pytest -v` | **`0`** | **`9/9 passed`** | **`1.06s`** | DCF(GGM, YE26 净现金 `+\$22.98B`): **`\$7.29 / \$55.90 / \$192.04`**；SOTP(Q3 净现金 `+\$51.01B`): **`\$36.37 / \$109.61 / \$221.47`**；Peer-Anchored SOTP Base: **`\$72.89`**；MC 中位 **`\$57.70`**（均值 `\$60.20`，P10 `\$40.25`–P90 `\$83.13`，`P(>\$155.15)=0.06%`） |

*v2 新增通过测试*：`test_verifier_audit_reconciliations`（验证 Q4 2026 FCF 滚存、EIP/ESPP 预留池、`si_gpu_4yr_maint_stress`、Peer-Anchored SOTP、Bear Cursor `<\$60B` 及 Citi PT `\$280`）。其余 8 项测试（JSON 有限性、`Bear < Base < Bull`、SOTP 算术恒等式、DCF 配平与 2036E `CapEx/D&A`、WACC/tgr 单调性、蒙特卡洛分位数、热力图中心格精确吻合、PNG 头校验）全部通过。

### 2.2 JSON ↔ `07_valuation_model.md` 一致性核对与图表检查

- **自动数值同步检查（26/26 项精确匹配，0 项旧值残留）**：已通过 Python 脚本逐一核验 [valuation_summary.json](file:///home/antigravity/soohucn-gif/long-term-invest/research/companies/spacex/model/outputs/valuation_summary.json) 与 [07_valuation_model.md](file:///home/antigravity/soohucn-gif/long-term-invest/research/companies/spacex/07_valuation_model.md) 中的 DCF 三情景折前/折后（`9.72 / 7.29 / 65.76 / 55.90 / 213.38 / 192.04`）、Exit Memo（`12.12 / 78.04 / 232.66`）、SOTP 三情景折前/折后（`48.49 / 36.37 / 128.96 / 109.61 / 246.08 / 221.47`）、Peer-Anchored SOTP（`85.75 / 72.89`）、Reverse-DCF（`6.71% / 6.20% / 11.16% / 10.45% / 2.81x / \$1,039.2B / 3.36x / \$1,212.9B`）、GPU 4Y 压力测试（`\$48.03 / \$42.78`）、MC（`60.20 / 57.70 / 40.25 / 83.13 / 0.06%`）、EIP/ESPP 备查股（`14.2481B → \$102.81`、`15.5501B → \$94.20`）及 Citi PT `\$280`（12 家样本中位 `\$262.50` / 均值 `\$315.75`）。**无任何 v1 残留数字（`6.76%`、`2.77x`、`1,026.7`、`57.65`、`110.47`、`61.90`、`59.39`、`0.08%` 出现次数均为 0）。**

| 图表文件 | 格式与文件大小 | 分辨率 | 语言与视觉检查结论 |
| :--- | :---: | :---: | :--- |
| [football_field.png](file:///home/antigravity/soohucn-gif/long-term-invest/research/companies/spacex/model/outputs/football_field.png) | 有效 PNG（`271,234` B） | `2440×1380` | **✅ 英文标签完整、无乱码**；Exit Multiple 已改用斜线浅灰柱明确标注 `MEMO ONLY (g>GDP)`；红圆点标注 `Peer-Anch. $73`；双行脚注无截断（注：`Peer-Anch. $73` 标签紧邻 MC `\$58` 上方，无文字重叠）。 |
| [sensitivity_heatmap.png](file:///home/antigravity/soohucn-gif/long-term-invest/research/companies/spacex/model/outputs/sensitivity_heatmap.png) | 有效 PNG（`278,954` B） | `2760×1160` | **✅ 英文标签完整、色带居中精准对齐 `\$55.90`（`\$56`）**；脚注正确更新 `YE2026 PF net cash +$22.98B`。 |
| [scenario_bridge.png](file:///home/antigravity/soohucn-gif/long-term-invest/research/companies/spacex/model/outputs/scenario_bridge.png) | 有效 PNG（`326,836` B） | `2920×1220` | **✅ 英文标签完整、瀑布图总计精确配平 `\$129.0 → -\$19.3 → \$109.6`**；`X Plat.` 条柱 `+\$0.54` 因 `<\$1` 隐藏标签属干净排版；右图清晰展示 2027E 谷值与 2029E 转正拐点。 |

---

## 3. 10 大关键 2025–2026 事实独立联网抽检表

*以下全部来源均由 `spx-verifier` 于 2026年12月28日通过 `google_search` 独立检索核实。*

| # | 核验事实项目 | 报告主张值 | 联网独立核验结果 | 权威来源 URL 与日期 | 一致度 |
| :-: | :--- | :--- | :--- | :--- | :---: |
| **1** | **IPO 日期、发行价、募资额、12/24 收盘与股本** | 2026-06-12 上市 `SPCX`、`\$135`、净募 `\$85.68B`；12/24 收 `\$155.15`；市值 `\$2.107T`；股本 `13.579B` (`04`) vs `13.581B` (`05`/`07`/`08`) | **完全证实**：6/12 Nasdaq 上市，发行 555.56M+绿鞋 83.33M=**638.9M 股** @ **\$135**（总 `\$86.25B` / 净 `\$85.7B`）；12/24 收盘 **\$155.15**（52W `\$104.83–\$225.64`）；10-Q 封面（2026-10-15）为 **8,246,541,218 A + 5,334,522,491 B = 13,581,063,709 股（13.581B）**；`13.581B × 155.15 = \$2,107.10B`。 | [SEC Q3 10-Q](https://www.sec.gov/Archives/edgar/data/1181412/000162828026066880/spcx-20260930.htm) (`2026-10-22`)；[MarketChameleon](https://marketchameleon.com/Overview/SPCX/Summary/) (`2026-12-24`)；[SmartAsset](https://smartasset.com/investing/spacex-cursor-acquisition) (`2026-12-11`)；[QuiverQuant](https://www.quiverquant.com/stock/SPCX/historical-prices/) (`2026-12-24`) | **🟢 高度一致** *(0.015% 股本差系日期差)* |
| **2** | **三大并购/合并事件（xAI / Cursor / Tesla）** | 2026-02-02 收购 xAI `\$250B`；2026-08-14 收购 Cursor `\$60B`；2026-12-07 终止 Tesla 合并谈判 | **完全证实**：xAI 于 2/2 以 **\$250B** 全股票并入（SpaceX `\$1T` + xAI `\$250B`，11 位联创 3 月底前全数离职）；Cursor 于 8/14 交割（名义 **\$60B** / GAAP **\$42.5B**，商誉 `\$36.6B`）；SpaceX 特别委员会于 **12/7** 宣布终止 Tesla 合并谈判并解散委员会。 | [Wikipedia SpaceX](https://en.wikipedia.org/wiki/SpaceX)；[Okara](https://okara.ai/blog/xai-revenue-growth) (`2026-10-22`)；[Venture Atlas](https://www.ventureatlas.org/company/spacex)；[StockTitan](https://www.stocktitan.net/articles/tesla-spacex-merger-talks-end-december-2026) (`2026-12-07`) | **🟢 完全一致** |
| **3** | **FY2025 & Q3 2026 核心财务与 Apollo `\$51.3B` 租赁** | FY25 收 `\$18.67B` / 净亏 `-\$4.94B` / Adj EBITDA `\$6.58B` / CapEx `\$20.74B` / FCF `-\$13.95B`；Q3 26 收 `\$14.58B` / 净利 `\$4.40B` / EBITDA `\$8.81B` / CapEx `\$19.59B` / FCF `-\$9.96B`；现金+证券 `\$89.86B` / 债 `\$38.84B`；Apollo `\$51.3B` | **完全证实**：424B4 与 Q3 10-Q/8-K 精确一致：FY25 收 `\$18.674B`、净亏 `-\$4.937B`、OCF `\$6.8B`、CapEx `\$20.7B`、FCF `-\$14.0B`；Q3 26 收 `\$14.575B`（SI `\$7.56B`、Conn `\$5.25B`、Space `\$1.77B`）、净利 `\$4.404B`、EBITDA `\$8.809B`、CapEx `\$19.593B`、9M26 FCF `-\$34.97B`、TTM FCF `-\$39.2B`；现金 `\$51.294B`+证券 `\$38.561B`=`\$89.855B`、债及租赁 `\$38.844B`（含 Valor `\$12.9B`）；5Y CDS 中位 **`300 bps`**（IG 60 bps 之 5 倍）；12/1 签/12/4 披露 Apollo 主租赁最高 **`\$51.3B`**（预付 15% `\$7.7B`，融资 `\$43.6B`，利率 **`8.28%`**，5 年期）。 | [SEC Apollo 8-K](https://www.sec.gov/Archives/edgar/data/1181412/000162828026077444/spcx-20261201.htm) (`2026-12-04`)；[SEC-API.io](https://sec-api.io/insights/financial-analysis-of-spacex-spcx-q3-2026-earnings) (`2026-10-25`)；[Midgard Finance](https://www.midgardfinance.com/research/spacex/) (`2026-12`)；[ExplodingTopics](https://explodingtopics.com/blog/spacex-revenue) (`2026-10-21`) | **🟢 完全一致** |
| **4** | **Starlink 在轨卫星数与消费订户** | `02`: `11,188` 在轨 / `11,170` 工作；`03`: `11,154` 颗；消费订户 **`13.6M`**（ARPU `\$69`） | **完全证实并理清差异**：Q3 10-Q 披露 9/30 消费订户 **`13.6M`**（ARPU `\$69`，Q2 `12.0M / \$66`）。McDowell 数据截至 11/28 为 `11,188` 在轨（工作 `11,174` + 失效 `14`，不含 `249` 颗 Starshield），10 月中下旬快照为 `11,151–11,156` 颗——`02` 与 `03` 差 `34` 颗（`0.30%`）纯属**快照日期与口径差**。 | [AeroCorner / McDowell](https://aerocorner.com/blog/how-many-starlink-satellites-are-there/) (`2026-11-29`)；[Venture Atlas Starlink](https://www.ventureatlas.org/company/starlink) (`2026-12`)；[NewMarketPitch](https://newmarketpitch.com/blogs/news/space-economy-china-reusable-rockets) (`2026-10-21`) | **🟢 高度一致** *(时点差 34 颗)* |
| **5** | **2026 YTD 发射次数与 Starship Flight 16** | `141` 次（2025 年 `170` 次）；F16（12/21–22）首次同发双捕捉 | **完全证实**：截至 12/27，Flight Atlas 计 SpaceX **`141 / 310` 次（`45.5%`）**、入轨载荷 **`2,008 t / 2,601 t`（`77.2%`）**；2025 年为 165 次猎鹰（全成）+ 5 次星舰测试（3 次上级失利）= **`170` 次（167 次完整成功）**。Flight 16 于 **2026-12-21 21:13 UTC** 发射，Booster 23 与 Ship 43（**12-22 19:46 UTC**）均由发射塔机械臂捕捉成功，达成史上首次全复用入轨双捕捉。 | [Flight Atlas 2026](https://www.flightatlas.org/history/2026/statistics) (`2026-12-27`)；[RocketLaunch.Live F16](https://www.rocketlaunch.live/launch/starship-flight-16)；[The News PK](https://www.thenews.com.pk/latest/1429179-spacex-leads-global-launch-operators-as-first-starship-double-catch-marks-reusability-leap) (`2026-12-26`) | **🟢 完全一致** *(载荷口径差见 §4)* |
| **6** | **第 120 届美国国会结果与美联储/10Y 美债** | 民主党横扫国会（参 `56–44` / 众 `260–175`）；Fed 12/9 二次加息至 **`4.00%–4.25%`**；10Y UST **`5.02%`** | **完全证实**：2026-11-03 中期选举民主党净增 9 席拿参院 **`56–44`**、净增 45 席拿众院 **`260–175`**（1990 年来最大众院多数）。Fed 于 **2026-12-09** 以 `12–0` 加息 25 bps 至 **`4.00%–4.25%`**（继 9 月后第二次加息）；10Y 美债 12/21–24 达 **`5.02%`**（较 2025 年底升 84 bps）。 | [Ballotpedia 2026 Congress](https://ballotpedia.org/Election_results,_2026:_U.S._Congress)；[PBS NewsHour](https://www.pbs.org/newshour/politics/what-to-expect-from-the-120th-congress-starting-in-january-led-by-democrats) (`2026-12-17`)；[Admiral Markets](https://admiralmarkets.com/analytics/traders-blog/10-year-treasury-yield-5-percent-december-2026) (`2026-12-22`)；[Trading Economics](https://tradingeconomics.com/united-states/government-bond-yield) | **🟢 完全一致** |
| **7** | **Anthropic S-1/A Customer B 条款** | Q3 占 **`34.5%`**；上限 **`\$120.5B`**，2027-01/03 后可提前 **90 天**解约 | **完全证实（附归属精确标注）**：SpaceX Q3 10-Q 确认匿名 `Customer B` 占 Q3 营收 **`34.5%`**（9M `24.2%`，均在 SI）；Bloomberg（10/29）指认为 Anthropic（双方备案均未直写对方对应标签）；Anthropic S-1（10/26）及最终招股书（11/19）确认 `SpaceXAI Arrangements` 最高 **`\$120.5B`** 至 2029（满产约 `\$3.1B/月`），初始不可撤销期于 **2027 年 1 月与 3 月**届满后**任一方可提前 90 天书面终止**；而其对 Google（`\$121B`）、Amazon、MSFT 承诺为最低固定承诺无该退出权。 | [Orbit Alpha](https://www.orbitalpha.cloud/articles/anthropic-spacex-customer-b-revenue) (`2026-10-30`)；[Vantage52](https://www.vantage52.com/technology/anthropic-spacex-compute-musk-10-gigawatts-cancellation) (`2026-11-20`)；[CellCog](https://cellcog.ai/blog/anthropic-spacex-largest-customer/) (`2026-10-29`) | **🟢 完全一致** |
| **8** | **EchoStar `\$19.6B` / Grain `\$8B` / FCC Starmind `DA 26-1273`** | EchoStar `\$19.6B`（65 MHz）；Grain 约 `\$8B`（14 MHz 800 MHz）；Starmind `DA 26-1273` 批 ≤100 万颗 | **完全证实**：FCC 主席 Carr 12/16 官方总结确认 EchoStar **`\$19.6B`**（40 MHz AWS-4 + 10 MHz H-Block + 15 MHz AWS-3，`DA 26-471` 5/12 获批，二阶段目标 2027-11-30，`\$11.1B` 股票=2.618 亿股 @ `\$42.40` + `≤\$8.5B` 现金）及 Grain 14 MHz 800 MHz（**媒体估 `\$8B`**，双方未披露官方价，11/10 FCC 受理并遭 AT&T 质询）。FCC Space Bureau **2026-11-25** 颁布 **`DA 26-1273`** 有条件/部分批准最高 **100 万颗** Starmind 轨道算力星（2033-11 首星、2040-11 完毕）。 | [FCC Carr 2026 Wins](https://www.fcc.gov/chairman-carr-highlights-wins-delivered-2026) (`2026-12-16`)；[FCC DA 26-1273 PDF](https://docs.fcc.gov/public/attachments/DA-26-1273A1.pdf) (`2026-11-25`)；[NextGComm](https://www.nextgcomm.com/spacex-starlink-47050-mhz-fcc-spectrum-analysis/) (`2026-12-20`)；[Satnews](https://satnews.com/2026/12/08/spacex-is-buying-its-way-into-wireless-carriers-say-few-will-pay-for-satellite-service/) (`2026-12-08`) | **🟢 完全一致** |
| **9** | **`RKLB`–`IRDM` 交割日与 `DXYZ` NAV 折价** | `RKLB` 于 **12/17** 完成收购 `IRDM`（`~\$8B`）；`DXYZ` 折价 **35%–39%**，Saba `>10.89%` | **证实（Saba 最新比例微升）**：Rocket Lab 于 **2026-12-17** 正式交割收购 Iridium（每股 `\$27` 现金 + `0.4000` RKLB 股，6月宣布 EV 约 `\$8B`，保留 `\$1.775B` 贷款，IRDM 摘牌）。`DXYZ` 截至 11–12 月初较 9/30 NAV（`\$38.32`）折价 **`33%–39%`**；Saba Capital 持续增持（12/4 Form 4 示 5.65M 股，12/7 报道达 **`~12%`**，高于早先 13D 之 `>10.89%`）。 | [SEC RKLB Ex 99.1](https://www.sec.gov/Archives/edgar/data/1819994/000175392626002444/g086077_ex99-1.htm) (`2026-12-17`)；[247WallSt DXYZ](https://247wallst.com/investing/2026/12/07/an-activist-is-circling-destiny-tech100-dxyz-the-spacex-proxy-fund-is-down-65/) (`2026-12-07`)；[StockTitan DXYZ Form 4](https://www.stocktitan.net/sec-filings/DXYZ/form-4-destiny-tech100-inc-insider-trading-activity-7ef5918d8f9f.html) (`2026-12-07`) | **🟢 高度一致** *(Saba 更新至 ~12%)* |
| **10** | **华尔街卖方一致目标价与极值** | 均值 `\$246.77–\$266.07`；极值 BNP `\$100` – RJ `\$800`；MS `\$300`；v1 `07` 含 Citi `\$240` | **核心一致，检出 1 处过时目标价（已修）**：Macroaxis/StockAnalysis（42–43 家）均值 **`\$253.03–\$254.10`**，Tickeron（21 家）均值 **`\$270–\$272`**，范围 Exane BNP **`\$100`** (Sell) 至 RJ **`\$800`**，MS **`\$300`**、GS **`\$245`**、JPM **`\$500`**、Cantor **`\$345`**、WFC **`\$240`**（12/14 由 `\$274` 下调）。**检出 Citi 已于 11/16 由 `\$240` 上调至 `\$280`**——已通知 `@spx-val` 并在 v2 修正！ | [Macroaxis](https://www.macroaxis.com/predict/SPCX/Space-Exploration-Technologies) (`2026-12-24`)；[Tickeron](https://tickeron.com/blogs/spacex-spcx-and-the-270-question-what-would-96-upside-actually-require-63092/) (`2026-12-13`)；[Stocktwits / The Fly Citi](https://stocktwits.com/news-articles/markets/equity/spcx-stock-wells-fargo-says-starship-catch-could-accelerate-space-x-s-path-to-full-vehicle-reusability/cNb7v9aR9gf) (`2026-11-16`)；[TradingView SPCX News](https://in.tradingview.com/symbols/NASDAQ-SPCX/news/) (`2026-12`) | **🟢 修正后完全一致** |

---

## 4. 跨报告数字一致性对账表（供 `spx-ic` 统一采信）

| 指标 | 各报告披露口径 | 差异幅度与成因 | **最终推荐统一主口径（`spx-ic` 采信）** |
| :--- | :--- | :--- | :--- |
| **基础已发行总股本** | `04`: `13.579B`（9/30 BS）<br>`05`/`07`/`08`: **`13.581B`**（10/15 封面） | 差 `2M` 股（`0.015%`），系 10/1–10/15 员工股票归属 | **`13.581064B`**（Q3 10-Q 封面最新法定口径）；另注 12/21 Trump Accounts 赠股 `+9.2M` |
| **完全稀释股本池** | `07 v1`: `13.923B`（近端）/ `15.225B`（极值）<br>`09` §5.5: **`14.248B`**（含 EIP/ESPP） | 差 `0.3249B`（`2.4%`），系 6/15 8-K 新设 2024 EIP **`300.9M`** + ESPP **`24.0M`** 未授池 | **主 DCF 采用 `13.581B`（近端承诺 `13.923B`）**；**池上限 `14.248B`（含马斯克 `15.550B`）仅作备查**（防与 EBIT 已扣 SBC 重复计提） |
| **Starlink 在轨卫星数** | `02`: **`11,188` 在轨 / `11,170` 工作**（JSR 12/26）<br>`03`: `11,154` 颗（较早快照）<br>`06`: `11,148` 颗（10/26 McDowell）<br>`04`: `11,100+`（Q3 10-Q 宽口径） | 差 `34–40` 颗（`~0.3%`），系发射批次入编时点及是否含失效/离轨核准星 | **`11,188` 颗在轨 / `11,170` 颗工作**（截至 2026-12-26 JSR/KeepTrack 最新商用口径，不含 ~249 颗 Starshield） |
| **2026 YTD 入轨载荷质量** | `02`: **`2,008 t`**（`77%`，Flight Atlas 12/27）<br>`03`: `1,900.2 t`（`77.7%`，另源统计） | 差 `107.8 t`（`~5.4%`），系不同轨道统计库对 V3/星舰载荷单星质量估计差异 | **`2,008 t` / 全球 `2,601 t` = `77.2%`**（Flight Atlas 12/27 同源；2025 年财报口径 `2,213 t` vs Flight Atlas `2,330 t` 并列注释） |
| **2025 年发射次数与成功率** | `02`/`04`/`05`: **`170` 次**（165 Falcon + 5 Starship）<br>`03`: `170` 次（`167` 成，`98.2%`） | **无冲突**：165 次猎鹰 100% 成功 + 5 次星舰测试（2 成 / 3 失利）= 167/170 | **`170` 次（165 Falcon 全成 + 5 Starship，167/170 完整任务成功）**；2026 YTD 截至 12/27 为 **`141/141`（`100%`）** |
| **D2C（Starlink Mobile）月活** | S-1（3/31 数据）: **`7.4M` 设备**<br>Q3 电话会（`01`/`02`/`04`）: **`22M+`（称环比 +37%）** | 统计口径显著扩容（隐含 Q2 由 `~7.4M` 跳升至 `~16.06M`），公司未发正式重述 | **并列披露并警示口径变动**：标明“Q3 2026 电话会报 `22M+`，但与 S-1 `7.4M` 不可直接横向连线”，须待 FY26 10-K 解释 |
| **Cursor 并购增发股数** | `04` L323: `3.91 亿股`（8-K 最高发行）<br>`07` L237: `3.893 亿股`（初步转换统计） | 差 `1.7M` 股（`0.4%`），系交割 7 日均价最终调整与期权替换归集差异 | 统一表述为 **“约 `3.89–3.91 亿股` A 类股”**（名义 `\$60B` / GAAP `\$42.5B`） |
| **Q4 2026E FCF 与年末净现金** | `09` 表 5.1: Q4 FCF **`-\$25.5B`**<br>`07 v2` / `09` §5.5: Q4 FCF **`-\$28.03B`** | 差 `\$2.53B`，系 Q4 OCF 假设差异（Q4 CapEx 指引均取 `\$35–40B` 中值 `\$37.5B`） | **主 DCF 采用 `-\$28.03B`（FY26E FCF `-\$63.0B` − 9M26 `-\$34.97B`）→ 备考年末净现金 `+\$22.98B`**；披露 Q3 账面净现金 `+\$51.01B` |
| **Apollo 租赁与 EV 桥梁** | `04`/`05`/`07`/`09`: 最高 **`\$51.3B`**（预付 `\$7.7B` + 融资 `\$43.6B` @ `8.28%`） | **高度一致**；仅处理方式差异（静态 EV 扣债 vs DCF 进 2027E CapEx） | **严守防双重计提**：现价 EV 对标 Q3 报 **`\$2,056.09B`**；DCF 将 Apollo 设备计入 **2027E CapEx**（不重复扣债）；静态 SOTP 单列强扣底线（`\$101.53/股`，YE26+稀释） |
| **`DXYZ` Saba 持股比例** | `08`: `>10.89%`（早期 13D）<br>联网 12/7 报道: **`~12%`**（12/4 Form 4 = 5.65M 股） | 增持时点递进（`12/4–12/7` 继续买入） | 采信 **`~12%`**（折价 `33%–39%` 较 9/30 NAV `\$38.32`） |
| **Grain 800 MHz 对价表述** | `04`: 注明“官方未披露（参考前手 `\$2.9B+600 MHz`）”<br>`06`/`07`/`09`: 媒体估 **`~\$8.0B`** 现金 | 官方保密 vs 权威行业媒体估算 | 统一标注 **`~\$8.0B` 现金 `[权威媒体/研报估算，公司未正式披露]`**（FCC 11/10 受理审查中） |

---

## 5. 红队 `#22`（`09` §5.5）质询独立裁决与修复跟踪表

`spx-verifier` 已对 `#22` 提出的全部 5 项重点漏洞逐行核验 [valuation.py](file:///home/antigravity/soohucn-gif/long-term-invest/research/companies/spacex/model/valuation.py) 代码及数学公式，随后发单 `#24` 至 `@spx-val` 并于 `#25` 完成复跑验收：

| # | 红队 `#22` 质询事项 | `spx-verifier` 独立裁决 | 裁决依据与数学核实 | `@spx-val` `#25` 修复状态 |
| :-: | :--- | :---: | :--- | :---: |
| **1** | 漏扣 Q4 2026 FCF 缺口 `-\$28.03B` | **🔴 UPHELD（Major）** | 实测 `FY2026E_base.fcf = -\$63.00B` − 9M `-\$34.972B` = **`-\$28.028B`**，而 `NET_CASH_B` 停在 9/30、`DCF` 从 2027E 起算，确属真实时间断层（高估折前 `\$2.06/股` / 折后 `\$1.75/股`）。 | **✅ CLOSED**：新增 `ye2026_net_cash_b = +\$22.983B` 作为 DCF & MC 主锚；Base DCF GGM 折后 `\$57.65 → \$55.90`。 |
| **2** | 漏计 `0.3249B` EIP/ESPP 预留股本 | **🟡 PARTIALLY UPHELD（Minor/Memo）** | 联网核实 6/15 8-K 确预留 **`300.9M` EIP + `24.0M` ESPP = `0.3249B` 股**；但**未授予池上限不宜直接计入已扣常规 SBC 的 DCF 主股本**（否则构成双重稀释计算），适合作为备查敏感性行。 | **✅ CLOSED**：新增 `eip_espp_reserved_pool_b = 0.3249`、`14.2481B`（`\$102.81`）与 `15.5501B`（`\$94.20`）备查行并附防重提示。 |
| **3** | SOTP 倍数过高（Starlink `38x`、Cursor `18x`/Bear `\$65B`、X `10x`） | **🔴 PARTIALLY UPHELD（Major 校准）** | **X `10x`（衰退广告）** 与 **Bear Cursor `\$65B`（高于 8 月 `\$60B` 买价！）** 确属方法失当；Starlink `38x` 与 Base Cursor `\$171B` 属偏激进商业判断（可比溢价过重），须增设可比锚定纪律化对照。 | **✅ CLOSED**：X 降至 `2.0x/3.5x/5.5x`；Bear Cursor 降至 `6.5x = \$42.25B`（`<\$60B`）；新增 `peer_anchored_disciplined_sotp` Base 折后 **`\$72.89`**（并在图 1 红点标注）。 |
| **4** | 2036E SI 维护性 CapEx 少计 `~\$35B/yr` | **🟡 PARTIALLY UPHELD（Moderate/Memo）** | 独立核实红队按 `\$19.5B/GW` 与纯 4Y GPU 得出 `\$89B/yr` 略偏悲观（忽略机房/电力 15–30Y 长寿命占比及 `\$30–50/W` 爬坡），但 `07` `si_da_pct = 17%`（混合 ~6.6Y）对 GPU 为主业务确偏乐观，需单列压力测试。 | **✅ CLOSED**：新增 `si_gpu_4yr_maint_stress` 备查：`\$75B/yr → \$48.03`、`\$89B/yr → \$42.78`（较红队抵税口更严苛，注见 §1）。 |
| **5** | Exit Multiple 隐含 `g = 5.99%`（Base）/ `7.22%`（Bear）失真 | **🔴 UPHELD（Major 呈现缺陷）** | 实核 `valuation_summary.json` 确为 Base `5.99%`、Bear `7.22%`（倒挂高于 Base 且远超名义 GDP），虽正文有警示但图 1 原将其与 GGM 等权并列易误导读者锚定 `\$79.79`。 | **✅ CLOSED**：图 1 改用斜线浅灰柱明确标注 `MEMO ONLY (g>GDP)`，正文 §1.1/§5.2 降级为备查参考。 |
| **6** | *本席附带检出*：L345 注释错值与 Citi PT 过时 | **🟢 Minor 勘误** | L345 注释写 `\$141.6B`（实为 `\$146.4B`）；Citi 已于 11/16 将 PT 由 `\$240` 上调至 `\$280`（WFC `\$240` 核实为 12/14 下调后最新值）。 | **✅ CLOSED**：注释与 Citi `\$280` 均已更新（12 家样本中位 `\$262.50` / 均值 `\$315.75`）。 |

*注：红队 `#22` 中第 8 项“治理折价与 Apollo 防双重计提”经本席核验维持 `PASS`（Base `-15%` 显性折价 ≈ WACC `+119 bps`，无双重计提）。*

---

## 6. 全套交付物完整性、语言与合规检查清单

| 文件名 | 大小 (Bytes) | 行数 | 汉字数 (CJK) | `[官方披露]` | `[权威媒体]` | `[模型推算]` | 占位符/TODO | URL 数 / 可疑项 | 合规判定 |
| :--- | :---: | :---: | :---: | :---: | :---: | :---: | :---: | :---: | :---: |
| [01_industry_macro.md](file:///home/antigravity/soohucn-gif/long-term-invest/research/companies/spacex/01_industry_macro.md) | 51,971 | 277 | 9,068 | 34 | 74 | 15 | 无 | 0 / 0 | **✅ PASS** |
| [02_tech_product_dd.md](file:///home/antigravity/soohucn-gif/long-term-invest/research/companies/spacex/02_tech_product_dd.md) | 56,411 | 339 | 10,417 | 53 | 73 | 8 | 无 | 0 / 0 | **✅ PASS** |
| [03_business_competition.md](file:///home/antigravity/soohucn-gif/long-term-invest/research/companies/spacex/03_business_competition.md) | 56,883 | 238 | 9,115 | 55 | 36 | 5 | 无 | 25 / 0 | **✅ PASS** |
| [04_financial_analysis.md](file:///home/antigravity/soohucn-gif/long-term-invest/research/companies/spacex/04_financial_analysis.md) | 65,717 | 396 | 9,471 | 100 | 32 | 14 | 无 | 0 / 0 | **✅ PASS** |
| [05_management_governance.md](file:///home/antigravity/soohucn-gif/long-term-invest/research/companies/spacex/05_management_governance.md) | 62,219 | 352 | 11,505 | 91 | 88 | 14 | 无 | 0 / 0 | **✅ PASS** |
| [06_regulatory_legal_risk.md](file:///home/antigravity/soohucn-gif/long-term-invest/research/companies/spacex/06_regulatory_legal_risk.md) | 62,052 | 262 | 12,556 | 60 | 49 | 1 | 无 | 0 / 0 | **✅ PASS** |
| [07_valuation_model.md](file:///home/antigravity/soohucn-gif/long-term-invest/research/companies/spacex/07_valuation_model.md) *(v2)* | 32,278 | 292 | 3,591 | 16 | 12 | 18 | 无 | 0 / 0 | **✅ PASS** |
| [08_catalysts_market_access.md](file:///home/antigravity/soohucn-gif/long-term-invest/research/companies/spacex/08_catalysts_market_access.md) | 50,918 | 276 | 8,315 | 65 | 44 | 10 | 无 | 0 / 0 | **✅ PASS** |
| [09_bear_case_red_team.md](file:///home/antigravity/soohucn-gif/long-term-invest/research/companies/spacex/09_bear_case_red_team.md) | 64,330 | 308 | 10,859 | 29 | 22 | 18 | 无 | 0 / 0 | **✅ PASS** *(§5.5 为 v1 历史记录)* |

*(注：`07_valuation_model.md` 在 v1 体检时为 37,810 B / 317 行 / 4,916 汉字，v2 修订精简重构后为 32,278 B / 292 行 / 3,591 汉字，已全量通过 26 项 JSON 同步与旧值清零检查。`01, 02, 04–09` 正文均内嵌了具体 SEC 备案号、FCC 令号或出版物日期作为可追溯引用，未发现伪造 URL 或空引用。)*

---

**审计签署**：`spx-verifier`（10 Research Compliance & Fact-Verification Auditor）  
**签发状态**：**`PASS WITH DOCUMENTED CAVEATS`** — 全套 `01`–`09` 研究及 v2 可执行估值模型已具备提交投委会（`spx-ic`）编制最终 `00_investment_memo.md` 的合规条件。
