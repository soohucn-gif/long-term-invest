# Anthropic, PBC（NASDAQ: `ANT`）研究合规、数值对账与事实验证审计报告

> **审计部门**：10 Research Compliance & Fact-Verification Auditor（`ant-verifier`）  
> **审计基准日**：2026 年 12 月 28 日（美股收盘锚定 2026 年 12 月 24 日半日市收盘价 **`$157.05`**）  
> **审计范围**：[01_industry_macro.md](file:///home/antigravity/soohucn-gif/long-term-invest/research/companies/anthropic/01_industry_macro.md) 至 [09_bear_case_red_team.md](file:///home/antigravity/soohucn-gif/long-term-invest/research/companies/anthropic/09_bear_case_red_team.md)、可执行估值引擎 [valuation.py](file:///home/antigravity/soohucn-gif/long-term-invest/research/companies/anthropic/model/valuation.py)、测试套件 [test_valuation.py](file:///home/antigravity/soohucn-gif/long-term-invest/research/companies/anthropic/model/test_valuation.py)、输出文件 [valuation_summary.json](file:///home/antigravity/soohucn-gif/long-term-invest/research/companies/anthropic/model/outputs/valuation_summary.json) 及 3 张英文图表（并与第一波 `SpaceX` 研究库交叉核验）。  
> **证据等级标签**：`[官方披露]` / `[权威媒体/研报估算]` / `[模型推算]` / `[独立联网复核]`。

---

## 1. 审计总评与签署结论

| 审计维度 | 结论 | 关键摘要 |
| :--- | :---: | :--- |
| **可执行估值模型与单元测试** | **✅ PASS** | `valuation.py` 与 `pytest -v` 复跑 **Exit Code `0`，`8 passed in 0.82s`**；修复绿鞋分子分母错配后，Table 4.2 全 10 年与 JSON **`0` 漂移**；3 张英文 PNG 完整有效、无乱码/无重叠 |
| **10 大关键事实联网独立抽检** | **✅ PASS（1 项口径注记）** | 10 项核心事实全部经 2026-11 至 2026-12 实时联网复核证实（仅卖方“33 Buy / 4 Hold”因统计时点/聚合平台存在 `29–47` 家覆盖数差异，一致指向 **`0 Sell`**） |
| **跨报告数字一致性对账** | **⚠️ PASS（附口径注记）** | 发现并裁决 6 项阶段 1–2 跨文档小口径差异（亚马逊转股 `$579.3M` vs `$612.7M`、解禁 `1.7B` vs `4.1B`、绿鞋折价 `$12.12B` vs `$12.20B`、Ramp `56.5%` vs `55.3%` 等），已在本报告第 4 节给出**唯一采信口径** |
| **红队 `#43` 质询裁决与闭环修复** | **✅ 已闭环复核** | 逐条核实 `#43` 全部 7 项质询；真实核算 Bug（绿鞋错配）、死变量、陈旧注释、Table 4.2 数值漂移及 4 项 Major 披露强化已由 `@ant-val` 一次性修复并经本组独立复跑验证通过（**注：`09` §5.5 审计表定格于修复前版本 `$45.75` 快照，IC 请一律以修复后 `Post-GS 18.292B` 版为准**） |
| **完备性与合规检查** | **✅ PASS** | `01`–`09` 全部在盘、均为专业简体中文、带完整置信度标签、无虚构引用与未完成占位符 |

> ### 最终签署意见：**`PASS WITH DOCUMENTED CAVEATS`（带明文保留意见通过）**
> 本套 Anthropic（`NASDAQ: ANT`）投研交付物**达到机构投资委员会（IC）上会标准**。之所以给出 `PASS WITH DOCUMENTED CAVEATS` 而非无条件 `PASS`，系出于以下 **4 项透明保留披露**（均不影响“当前 `$157.05` 显著高于核心基本面估值锚”的核心结论）：
> 1. **阶段 1 文档的局部版本滞后**：`05` 正文保留了 S-1/A-2 预估的亚马逊转股额 `$579.3M`（终版 424B4 为 **`$612.7M`**）与单列 T+2 悬崖解禁 `1.7B`（叠加 5 批阶梯后合计 **`4.1B`**）；`08` 统计的分析师覆盖数（`33 Buy / 4 Hold / 0 Sell`）早于圣诞周最新快照（TipRanks/Nasdaq/StockAnalysis 为 `29–47` 家、`0 Sell`）；`09` 末尾 L395 保留了一句未清理的“待补 5.5 节”陈旧尾注。
> 2. **`09` §5.5 为修复前快照**：`09_bear_case_red_team.md` 第 5.5 节系基于 `ant-val` 修复前的初版（`18.145B` ex-GS 股本却含 `$12.12B` 绿鞋现金，Base DCF **`$45.75`**）撰写的质询记录；修复后权威口径已统一切换为 **`Post-GS FD = 18.292B`（Base DCF `$45.38`）**。
> 3. **模型核心假设固有边界**：`07` 的 Base 收入路径较 `01` 行业部去重保守 SOM 高出 **`+67.6%`（2030E）/ `+55.7%`（2035E）**（若按 `01` SOM 缩量则跌至 **`$32.61`**），且 Base/Bull 2036E 永续隐含增量 ROIC 达 **`29.50%` / `53.42%`**；`SOTP` 对云市场毛收入乘以软件倍数存在可比错配。上述均已在修复后的 `07` 中显式披露并标示敏感性边界。
> 4. **外部非公开披露限制**：招股书未拆分 AWS/GCP/Azure 分项收入及精确分成率、未拆分 Claude Code 与 Pro/Max 收入、未在主表列报毛利润行，亦未公布 `2026-12-30` 四州总检察长诉讼及 `S. 6088` 出口管制法案 2027-01-01/02 生效后的执行细则。

---

## 2. 估值模型复跑、测试与图表审计结果

复跑时间：2026-12-28 07:47 UTC（修复 `#45` 闭环后独立执行）。

| 校验项目 | 执行命令 / 检查对象 | 实测结果 | 文件大小 / 校验码 | 状态 |
| :--- | :--- | :--- | :--- | :---: |
| **模型主程序** | `/home/antigravity/.venv/bin/python .../model/valuation.py` | **Exit Code `0`**，无报错/无警告 | 生成 JSON + 3 PNG | **✅ PASS** |
| **单元测试套件** | `/home/antigravity/.venv/bin/pytest -v .../model/test_valuation.py` | **Exit Code `0`，`8 passed in 0.82s`** | 8/8 全绿 | **✅ PASS** |
| — 情景单调排序 | `test_scenario_ordering_bear_lt_base_lt_bull` | Bear < Base < Bull（GGM/Exit/SOTP/WACC/Rev/EBITm） | PASSED | ✅ |
| — SOTP 算术闭合 | `test_sotp_arithmetic_identity` | 分部和 + 净桥 − 治理折价 = 股权价值 | PASSED | ✅ |
| — DCF 参数单调性 | `test_dcf_monotonicity_wacc_and_g` | 随 WACC 严减、随 g 严增（含 35 格热力图） | PASSED | ✅ |
| — 稀释桥与绿鞋闭合 | `test_fd_vs_basic_dilution_bridge` | Basic < Ex-GS < TSM < Post-GS < PBF 2% < Max；绿鞋分子分母一致 | PASSED | ✅ |
| — Q4 滚存闭合 | `test_q4_2026_rollforward_and_bridge_consistency` | 9M+Q4=`$53.8B`；PF `$244.52B` + Q4 `-$3.548B` = `$240.972B` | PASSED | ✅ |
| — RSU/治理无重算 | `test_no_double_counting_rsu_overhang_and_gov_discount` | `$24.1B` 悬顶仅入 GAAP Memo；Exit `g>4%` 全标 `MEMO ONLY` | PASSED | ✅ |
| — 反向 DCF 与蒙特卡洛 | `test_reverse_dcf_and_monte_carlo_accuracy` | 精确反解 `$157.05`（误差 `<$0.20`）；MC 10k 分位单调 | PASSED | ✅ |
| — JSON 与 PNG 产物 | `test_json_schema_and_png_artifacts` | 15 顶级键齐备，PNG 魔数有效、体积 `>50KB` | PASSED | ✅ |
| **JSON 主输出** | [valuation_summary.json](file:///home/antigravity/soohucn-gif/long-term-invest/research/companies/anthropic/model/outputs/valuation_summary.json) | 完整合法 JSON，`primary_fd_shares_b = 18.292` | `57,851 bytes` | **✅ PASS** |
| **图表 1：足球场图** | [football_field.png](file:///home/antigravity/soohucn-gif/long-term-invest/research/companies/anthropic/model/outputs/football_field.png) | **目视复核**：纯英文无缺字/无重叠；标注 `18.292B Post-GS FD`、`FD Cap: $2.87T`、`$45.38`、`$68.61`、`$50.90`、`$32.61`、`MEMO ONLY: g>GDP` 斜线柱及 Morningstar `$92` | `272,189 bytes` | **✅ PASS** |
| **图表 2：敏感性热力图** | [sensitivity_heatmap.png](file:///home/antigravity/soohucn-gif/long-term-invest/research/companies/anthropic/model/outputs/sensitivity_heatmap.png) | **目视复核**：纯英文；蓝框锚定 Base（`11.29%, 3.0% → $45.38`）；全 35 格均低于 `$157.05`（`-80%` 至 `-48%`） | `318,220 bytes` | **✅ PASS** |
| **图表 3：情景轨迹与价值桥** | [scenario_bridge.png](file:///home/antigravity/soohucn-gif/long-term-invest/research/companies/anthropic/model/outputs/scenario_bridge.png) | **目视复核**：纯英文双面板；右图瀑布 `$189B+$510B+$241B+$3B=$943B → -$113B → $830B`（`/ 18.292B = $45.38/sh`），红虚线 `Spot Post-GS FD MCap: $2,873B` | `274,012 bytes` | **✅ PASS** |
| **`07` ↔ JSON 逐年对账** | `07_valuation_model.md` Table 4.2（2027E–2036E） | 程序化比对 Rev/EBIT/D&A/CapEx/FCFF/PV 共 60 个核心值：**`0` 处漂移**（修复前曾有 8/10 年微幅舍入/陈旧值漂移） | `0` drifts | **✅ PASS** |
| **代码卫生扫描** | `valuation.py` 死变量与陈旧注释检查 | `GREENSHOE_NET_PROCEEDS_B`、`1,293B`、`~$328B`、`sigma=0.32` 均已清除 | `0` hits | **✅ PASS** |

---

## 3. 10 大关键事实联网独立抽检表（2025–2026）

全部 10 项均通过 `google_search` 独立核查（检索日期：2026 年 12 月 28 日）：

| # | 关键核验事实 | 报告引用值 | 独立联网核实结果 | 主要权威来源与日期 | 一致度 |
| :-: | :--- | :--- | :--- | :--- | :---: |
| **1** | **IPO 日期、发行价、募资规模与 12/24 收盘价** | 11/18 定价、11/19 挂牌、11/20 交割；`$83.00`；IPO `$93.54B`（含绿鞋）+ Class N `$26.0B` = `$119.54B`；12/24 收 `$157.05`（高点 `$161.87`） | **完全吻合**：基础发行 `9.80亿` 股（`$81.34B`）+ 绿鞋 `1.47亿` 股 = `11.27亿` 股（`$93.54B`）；同步私募 `3.1325亿` 股 Class N = `$26.0B`，总毛额 `$119.5B`、净额 `~$117B`；首日收 `$97.17`；12/24 半日市收 **`$157.05`**（盘中高 `$161.87`） | SEC 424B4 (2026-11-19)、Compound、Akka、Trefis (2026-12-27)、Oninvest (2026-12-24) | **✅ 完全一致** |
| **2** | **Basic vs FD 股本与 PBF 2% 触发线** | Basic `~13.37B`（`$2.10T`）；424B4 ex-GS FD `18.14–18.15B`（`$2.85T`）；Post-GS FD `18.292B`（`$2.87T`）；PBF 首档 `$124.50` | **完全吻合**：424B4 发行后基础股本 `13.2196B`（加 147M 绿鞋为 **`13.3666B`**，乘 `$157.05` = `$2.10T`）；媒体/Koyfin 援引 FD 估值基数约 **`18.14B`**（ex-GS）；PBF 初始预留 5% FD，较前档每涨 50%（`$83 × 1.5 = $124.50`）董事会可酌情增发 ≤2% | SEC 424B4、Koyfin (2026-11-21)、Gradually AI、Luminix | **✅ 完全一致** |
| **3** | **9M26 营收、毛利率口径、FY26E/27E 共识与备考现金** | 9M26 `$33.242B`（Q3 `$16.956B`）；Note 8 狭义 `85.5%` vs 全算力 `43.4%`（Q3 `41.8%`）；FY26E `$53.8B` / 27E `$134B` / EPS `-$0.42`；PF 现金 `$232.4B` → `$244.5B`（含绿鞋） | **核心吻合**（共识随时间微幅浮动）：9M26 **`$33.242B`**（+1,206% YoY）、Q3 `$16.956B`；Compute & Infra `$18.808B`（`56.6%` 营收，对应全算力毛利 **`43.4%`**；Q3 `41.8%`）；Note 8 推导 `85.5%`（9M）/ `85.7%`（Q3）；招股书基础 PF 现金 **`~$232B`**；Webull 12/25 援引 FY26E `$54B` / 27E `$133B`（11/20 Koyfin 为 `$54.61B / $126.93B`），与 `04` TIKR 口径 `$53.8B / $134B` 高度一致。*注：EPS `-$0.42` 未在公开摘录页直接命中原值，但多家媒体证实 2027E 预期转为亏损（"losses return"），采信 `04` 引用 TIKR 2026-12-24 基准并加注第三方平台属性* | sec-api.io (S-1/A, 2026-11-02)、Koyfin (2026-11-21)、Luminix (2026-12-21)、Webull (2026-12-25) | **✅ 高度一致** |
| **4** | **Claude Opus 5.6 / Sonnet 5.6 发布定价与 Claude Code 运行率** | 2026-12-21 发布；`$4/$20` 与 `$2/$10`（每百万 token）；Claude Code 2026-02 破 `$2.5B` ARR | **完全吻合**：Anthropic 官方博文与平台文档证实 12/21–22 发布 Opus 5.6（`$4/$20`）与 Sonnet 5.6（`$2/$10`），较 5.5 不加价；2026-02-12 Series G 官方公告明确披露 Claude Code 运行率破 **`$2.5B`**（年初以来翻倍） | Anthropic 官方博客 (2026-02-12 & 2026-12-22)、LiteLLM、Claude Platform Docs | **✅ 完全一致** |
| **5** | **SpaceXAI `$120.5B` 与 Nscale/Lambda 算力承诺** | 总承诺 `$900.9B`（12M 到期 `$70.7B`）；SpaceXAI 最高 `$120.5B`（2027-01/03 后双向 90 天可退）；Nscale `$44.6B`；Lambda `$34.9B`（总 `$41.3B`） | **完全吻合**：S-1/A & 424B4 披露总承诺 **`$900.9B`**（含 `$186.2B` 可终止/附条件，未来 12M `$70.7B`）；SpaceXAI 满载 `~$3.1B/月`、上限 **`$120.5B`**，2027-01/03 初始不可撤期满后双向 90 天可解约；Nscale **`$44.6B`**（附融资前提）；Lambda 总 `$41.3B` 中 8 月合同 **`$34.9B`** 因逾期失租已触发可终止权 | MLQ.ai (2026-11-10)、VANTAGE52 (2026-11-20)、ComputePrices、Nacionale (2026-12-04) | **✅ 完全一致** |
| **6** | **Bartz 和解、音乐/猫王版权与四州总检察长诉讼** | `Bartz` `$1.5B` 终批并开始拨付；猫王 274 首起诉；4 州 AG 诉高风险模型（12/30 死线） | **完全吻合**：`Bartz` **`$1.5B`**（约 48.2 万册盗版书）2026-07-20 获法官 Araceli Martinez-Olguin 终批，律师费削减至 `~$101.56M`，首批拨付 11/23–12/17 启动（~$2,203.56/册）；**10/23 猫王（Elvis）音乐 274 首**诉赔 `$41.1M`；**12/16 四州双党派 AG** 递交 111 页联邦诉状要求安全监管与暂停高风险模型 | Authors Guild、AI Funding Tracker (2026-12-19)、CBS/AP/CIO Dive (2026-12-16~18)、Martin IP Law | **✅ 完全一致** |
| **7** | **DoD 供应链黑名单、出口管制 `S. 6088`、加州 EO 与欧盟 AI 法案** | DoD 上诉败诉（D.C. 巡回）；`S. 6088` 331–0 通过且特朗普不签不否决自动生效；加州 RSI 行政令；欧盟 AI Act 2026 标准落地 | **完全吻合**：D.C. 巡回上诉法院于 **2026-09-25**（10 月律所解读）裁定五角大楼可将其列为供应链风险并排除；**`S. 6088`（Export Control Modernization Act）** 12/20 参院一致、12/21 众院 **`331–0`** 通过，**12/27 特朗普宣布既不签署也不否决**（参院举行 pro forma 休会期例会规避口袋否决，预计 2027-01-01/02 自动生效）；加州州长 Newsom 签发 **RSI 预备行政令**；欧盟 **2026-10-12** 采纳协调标准决定 `(EU) 2026/2274` | Courthouse News / Taft Law / Legal 500 (2026-09~10)、Chosun Ilbo / BigGo / MK / News1 (2026-12-27~28)、MarketWatch (2026-12-24) | **✅ 完全一致** |
| **8** | **PBC/LTBT 五类股权治理与 CFO 第 8 天 `$75.2M` 套现** | Class F `50.1%`、Class T 选 `4/7` 董事；CFO Krishna Rao 11/27 卖 `830,000` 股约 `$75.2M` | **完全吻合**：424B4 确设五类股（A 封顶 49.9%、N 无票、F 单股 50.1% 含 `<3` 联创日落、T 选董事会多数、E 员工无经济权）；SEC Form 4 证实 CFO **Krishna Rao 于 2026-11-27（IPO 后第 8 天）**按 `$1.299` 行权 **`830,000` 股**并在 `~$90.60` 全部卖出，毛套现 **`~$75.2M`** | Koyfin (2026-11-21)、StockTitan Form 4、MLQ.ai (2026-12-02)、247WallSt (2026-12-02) | **✅ 完全一致** |
| **9** | **2027 阶梯式 IPO 解禁日程** | 总锁仓 `~15.5B` 股；1/5 释 `303M`（1/5+1/19+2/2 共 `1.01B`）；FY26 年报 `1.7B` cliff / 含阶梯 **`4.1B`**；Q1'27/5 月 17 日 **`3.0B`**；Day-365（11/18）联创与大股东 | **完全吻合**：424B4 将 `~15.5B` 股拆为 23 批解锁；下一窗 **2027-01-05（`303M`）**；FY26 年报 T+2 释 **`1.7B`** + 随后 5 次每两周最多 `480M`（`2.4B`）= **`4.1B`**；Q1 2027 或 **2027-05-17**（先到为准）释 **`3.0B`**；2027-11-18（或 Q3'27 后）解锁联创/大股东；`2026-12-15` 首批 `303M` 已如期解锁 | PurePowerPicks (2026-12-10)、Motley Fool (2026-12-26)、HallucinationYield、BloFin、Seeking Alpha (2026-12-27) | **✅ 完全一致** |
| **10** | **卖方评级、Morningstar `$92` 与空头比例 `19.45%`** | `33 Buy / 4 Hold / 0 Sell`；Morningstar **`$92`**；空头 **`196.31M` 股 / `19.45%`**（15 天 `+78.6%`） | **核心一致，评级家数随时点小幅扩容**：Morningstar **`$92.00`** 确证（分析师 Malik Ahmed Khan）；FINRA 12/15 结算空头 **`196,307,913` 股**（占流通盘 `~19%`，较前报激增 `~79%`）；分析师一致 **Strong Buy / `0 Sell`**，但各聚合平台覆盖家数因圣诞周新发初覆存在差异（WallStreetZen `29` 家 / Public.com `32` 家 / TipRanks `35 Buy` / Nasdaq `44` 家 `39 Buy` / StockAnalysis & TIKR `47` 家） | 247WallSt (2026-12-26)、FinanceFeeds (2026-12-28)、Luminix (2026-11-20)、TipRanks/Nasdaq/Public/TIKR (2026-12-21~26) | **⚠️ 基本一致** *(见注释)* |

> *注：第 10 项中 `08` 引用的 `33 Buy / 4 Hold / 0 Sell` 反映 12 月中旬截点快照；截至 12 月 26–28 日覆盖扩容至 44–47 家（仍为 `0 Sell`）。此外第 3 项中 `04` 所引 2027E EPS `-$0.42` 源自 TIKR，未从公开搜索摘录复现精确小数，但已确认多家媒体援引 2027E “转亏（losses return）”，属可接受之 `[权威媒体/研报估算]`。*

---

## 4. 跨报告数字一致性对账表（供 `ant-ic` 直接采信）

下表将 `01`–`09` 及第一波 `SpaceX` 研究库之间的所有数值差异集中裁决，**请 `ant-ic` 终稿严格采用最右列“最终采信口径”**：

| 对账指标 | 各报告表述差异 | 差异根因分析 | **最终采信口径（IC 唯一基准）** |
| :--- | :--- | :--- | :--- |
| **总股本与市值（@ `$157.05`）** | `01` `$1.9–2.1T` / `06` `$2.15T` / `08` Basic `$2.10T`（摊薄 `$2.54T–$2.87T`）/ `04` & `09` & `07`初版 FD `18.145B` `$2.85T` / `07`定稿 **`18.292B` `$2.87T`** | ① `Basic`（`13.367B`）遗漏期权/RSU/亚马逊可转债/捐赠配比 `4.78B` 股；② `424B4` `18.145B` 为 **ex-greenshoe**，而 11/20 已全额交付 `0.147B` 绿鞋 | **主锚：`Post-GS FD = 18.2920B` 股 → 市值 `$2,872.76B`（`$2.87T`）、Sep 30 EV `$2,623.08B`、YE26 EV `$2,627.02B`**（另附 `Basic 13.3666B / $2.10T` 与 `424B4 Ex-GS 18.1450B / $2.85T` 对照；`PBF 2%` 触发后为 `18.6578B`） |
| **备考净现金（9M26 PF & YE26）** | `05` / `08` **`$232B`** vs `04` / `07` / `09` **`$244.52B`**（`08` 绿鞋按 `$0` 折价计 `$12.20B`，`04` 扣 `$0.56122/sh` 折价计 `$12.12B`） | `424B4` 基础 PF 现金为 `$232.40B`（不含绿鞋、不含 `$2.54B` 受限现金）；加回绿鞋后为 `$244.52B`（`04` 保守）至 `$244.60B`（`08` 无折价），两者差仅 `$0.081B`（**`$0.004/sh`**） | **Sep 30 含绿鞋 PF 现金 = `$244.52B`**（保守扣费，不含 `$2.54B` 受限现金）→ 经 Q4 2026E 含预付 FCF `-$3.548B` 滚存后 **YE26 现金 = `$240.97B`**（扣 `Bartz` 余债 `$0.40B` 后净现金 `$240.57B`，加毛期权行权金 `$5.163B`） |
| **毛利率口径定义** | Note 8 狭义 **`85.5%`** vs 全算力 **`43.4%`**（Q3 `41.8%`） vs 扣渠道费 Gross **`29.0%`** vs Net 法 **`33.9%`** | 招股书损益表改按“费用性质”列报且删去毛利行；Note 8 仅扣付费推理算力（≤25.6%），隐藏 ≥74.4% 训练/RL/内部算力与云渠道税 | **严禁使用 `85.5%` 对标 SaaS！** 统一引用 **口径 B（全算力 `43.4%`，Q3 `41.8%`）** 与 **口径 C（算力+渠道 `29.0%`；2027E 谷底 `14.0%`）**；与 OpenAI 横比时用 **口径 D（Net 法 `33.9%`）** |
| **FY26E / FY27E / 2030E 营收锚** | FY26E：`08` `$55.0B`（Q4 `$21.8B`）vs `04`/`07`/`09` `$53.8B`（Q4 `$20.56B`）；FY27E：`04` TIKR `$134B` vs GS `$136.1B` vs `07` Base `$123.69B`；2030E：`01` SOM `$204.8B` vs `07` Base `$343.15B` | ① Q4 预期因不同聚合平台相差 `$1.2B`；② `07` Base FY27E 较共识低 `-7.7%` 系计入 `06` 违约/蒸馏清洗；③ `07` Base 2030E 定位在 `01` 保守 SOM（`$204.8B`）与 GS/MS（`$854B–$950B`）之间 | **市场共识锚**：FY26E **`$53.8B`** / FY27E **`$134.0B`**（27E EPS `-$0.42`） / FY28E **`$251.0B`**；**保守 TAM 底**：`01` 2030E **`$204.8B`**（DCF `$32.61`）；**估值基准模型**：`07` Base 27E `$123.69B` / 30E `$343.15B` / 36E `$613.15B`（DCF **`$45.38`**） |
| **Amazon 可转债 IPO 转股额** | `05` 写 **`$579.3M`** vs `04` / `07` / `09` 写 **`$612.7M`**（`292.77M` 股） | `S-1/A-2`（11/10）按原 `8.25亿` 股测算为 `$579.3M`；终版 **`424B4`** 扩容至 `9.80亿` 股后 12% 上限基数放大 | **`$612.7M`（转为 `292.77M` 股 Class N，剩 `1.548B` 股未转债，不作为有息债双重扣除）**`[官方披露: 424B4]` |
| **FY26 年报后解禁股数** | `05` 写 **`1.7B`** vs `08` / `09` 写 **`4.1B`** | **`1.7B`** 仅为年报 T+2 悬崖批；后续 T+13/27/41/55/69 还有 **`5 × 480M = 2.4B`** 阶梯释放 | **完整表述：`1.7B`（T+2 首批）+ `2.4B`（5 批阶梯）= `~4.1B` 股**；另有 1/5–2/2 **`1.01B`**、Q1'27/5 月 17 日 **`3.0B`**、Day-365 联创与大股东 |
| **Ramp 企业份额标签（12/18 周）** | `04` 混标 **`55.3%`** vs `03` / `09` 区分 **支出 `56.5%` / 用量 `55.3%`** | `04` 简写未区分美元支出份额与 Token 用量份额 | **支出份额 `56.5%`**（OpenAI `38.8%`） / **用量份额 `55.3%`**（OpenAI `42.1%`） |
| **空头头寸表述** | `06` **`19.45%`** vs `08` **`~1.0 天`（DTC）** | 实为同源一致：`196.31M` 股 / `~1.01B` 流通盘 = **`19.45%`**；除以 `185–231M` 日均成交量 = **`0.85–1.06 DTC`** | **合并表述：`196.31M` 股（占流通盘 `~19.45%`，DTC `~1.0 天`，15 天激增 `+78.6%`）** |
| **核心估值区间（修复后）** | `09` §5.5 引初版 `07` **`$45.75`** vs 定稿 `07` **`$45.38`** | `ant-val` 依据本组 `#45` 修复了绿鞋分母错配（`18.145B → 18.292B`），全表微降 **`-0.8%`** | **一律引用修复后 `Post-GS 18.292B` 版**：10Y DCF Base **`$45.38`**（`-71.10%`）/ MC 中位 **`$43.80`**（P10–P90 `$27.39–$73.26`，`P>$157.05=0.10%`）/ 审慎 SOTP **`$50.90`** / `01` SOM **`$32.61`** / `09` Bear 基准 **`$48.42`** → **稳健收敛 `$44–$51`** |
| **跨公司交叉核验：Anthropic ↔ SpaceX（Wave 1）** | Anthropic `01`/`02`/`04`/`08`：SpaceXAI 上限 **`$120.5B`（至 2029，满载 `$3.1B/月`，2027-01/03 后双向 90 天可解约）** | 对照 Wave 1 `spacex/`（`00`/`04`/`05`/`08`/`09`）：SpaceX Q3 2026 10-Q 披露 `Customer B`（未具名，媒体指认 Anthropic）占合并营收 **`34.5%`（`~$5.03B/季`）**、占 9M26 `24.2%`、2026-05 原协议 `$1.25B/月`（32.5 万 GPU）且明确披露存在 **90 天通知终止条款（2027-01/03 起）** | **两库高度自洽、互为印证！** 原 5 月合约为 `$1.25B/月`（至 2029-05），5–10 月修订扩容至最高 **`$120.5B` / `$3.1B/月`**（12 月预期满载），且 **90 天解约窗（2027-01/03）完全吻合**；IC 须同步警示该条款对 `ANT` 算力弹性与 `SPCX` 收入悬崖的双刃剑效应 |

---

## 5. 红队 `#43` 质询裁决与修复跟踪表

本组独立复核了 [09_bear_case_red_team.md](file:///home/antigravity/soohucn-gif/long-term-invest/research/companies/anthropic/09_bear_case_red_team.md) 第 5.5 节（板 `#43`）全部 7 项质询，并向 `@ant-val` 发出修复工单（`#45`），已于 `#46` 收到 `[fixed]` 并经独立复跑验收：

| `#43` 编号 | 质询内容 | 本组客观裁决 | 修复前 (`18.145B`) → 修复后 (`18.292B`) 变化 | 验证状态 |
| :-: | :--- | :---: | :--- | :---: |
| **1** | **绿鞋股本与现金错配**（`18.145B` ex-GS vs `+$12.12B` GS 现金）+ L117 死变量 | **🔴 采信（真实核算 Bug）** | 主锚统一为 **`Post-GS FD = 18.292B`**（配 `$244.52B` 现金 → FD 市值 **`$2,872.76B`**、YE26 EV **`$2,627.02B`**、Base DCF **`$45.38`**）；并保留完全闭合的 `Ex-GS 18.145B / $232.40B`（**`$45.16`**）对照；删除死变量 `GREENSHOE_NET_PROCEEDS_B` 并新增 pytest 断言 | **✅ 已修复复核** |
| **2** | **`Base`/`Bull` 收入显著高于 `01` 去重 SOM** | **🟡 采信披露（保留 Base 合理中位定位）** | 保持 `07` 居中于 `01` 与 GS/MS 之间，但在摘要及 §4.3 明确替换“61%”为精确 **`Base +67.6%（30E）/ +55.7%（35E）`** 及 **`Bull +38.4%（30E）/ +25.7%（35E）`**，并同步 `01 SOM Base DCF` 至 **`$32.61`**（`-79.24%`） | **✅ 已修复复核** |
| **3** | **2036E 永续再投资率过低 → 隐含 ROIC 畸高** | **🟡 采信披露** | JSON 新增 `terminal_reinv_rate_2036` / `terminal_implied_roic_2036`（Bear `16.76% / 14.92%`、Base **`10.17% / 29.50%`**、Bull **`6.55% / 53.42%`**），`07` §4.3 & §8.1 显式提示高 ROIC 风险假设 | **✅ 已修复复核** |
| **4** | **27–29E 烧钱轻于高盛**（Base `-$77.29B` vs GS `-$125B`；Bull `+$7.68B`） | **⚪ 备案保留（合理模型区间）** | Base 介于 Morgan Stanley（2029 转正）与 Goldman Sachs（`-$125B`）之间，属合理情景校准，不强制改动现金流曲线；已透明披露 | **✅ 备案通过** |
| **5** | **SOTP 毛收入乘以 SaaS 倍数错配** | **🟡 采信披露** | `07` §5.1–§5.2 新增 Gross→Net 等价倍数披露：按 9M26 `32.8%` 抽成 `6.0×→8.93×`、`4.0×→5.95×`；按 27E 模型隐含 `41.0%` 抽成 `4.0×→6.78×`；并解释 `SOTP $68.61` 高于 `DCF $45.38` 源于未计 2027E `14.0%` 谷底毛利。审慎 SOTP **`$50.90`** | **✅ 已修复复核** |
| **6** | **`25/50/25` 概率加权被 `Bull` 尾部畸形拉升** | **🔴 采信（Major 统计误导风险）** | 表 1.1 将 PW DCF **`$69.16`** 降级为 **`敏感性备查（主观权重，Bull 尾部主导）`**，JSON 新增 `status` 与 `bull_contribution_share = 0.6366`（**`63.66%`** 来自单一 Bull！），明确指引 IC 以 **Base `$45.38` + MC 中位 `$43.80`/均值 `$47.96`** 为中枢 | **✅ 已修复复核** |
| **7** | **`margin_grid` 平移、NOL、陈旧注释、Table 4.2 漂移及 PBF 2%** | **🟡 分项修复/披露** | 清除 L404/L827/L882 陈旧注释；Table 4.2 全 10 年实现 **`0` 漂移**；补齐 `margin_grid` 全周期平移效应与 `eff_tax_rate`（`5%→21%`）近似 NOL 说明；稀释桥保留 `Post-GS + PBF 2%`（`18.6578B → $44.49`） | **✅ 已修复复核** |

*附加发现（修复前 `07` Table 4.2 漂移）*：本组程序化审计另在 `#43` 之外抓出 `07` 初版 Table 4.2 存在 **8/10 年**微小舍入/旧版残留漂移（例如 2027E FCFF `-42.53` vs `-42.520`、2030E Rev `343.19` vs `343.153`、2036E Rev `613.10` vs `613.149`），已随 `#45` 一并 100% 同步清零（见第 2 节复核表）。

---

## 6. 交付物完备性、置信度标签与合规性检查清单

| 报告文件 | 字节数 / 行数 | 语言 | `[官方披露]` | `[权威媒体]` | `[模型推算]` | 占位符/TODO | 备注 |
| :--- | :---: | :---: | :---: | :---: | :---: | :---: | :--- |
| [01_industry_macro.md](file:///home/antigravity/soohucn-gif/long-term-invest/research/companies/anthropic/01_industry_macro.md) | 56,718B / 288L | 简体中文 | 29 | 57 | 6 | 无 | 市值简写 `$1.9–2.1T` 为 Basic/旧截点，以 `07` `$2.87T` FD 为准 |
| [02_tech_product_dd.md](file:///home/antigravity/soohucn-gif/long-term-invest/research/companies/anthropic/02_tech_product_dd.md) | 58,598B / 301L | 简体中文 | 73 | 38 | 1 | 无 | 综合技术分 8.3/10（8.31），Opus/Sonnet 5.6 核验通过 |
| [03_business_competition.md](file:///home/antigravity/soohucn-gif/long-term-invest/research/companies/anthropic/03_business_competition.md) | 59,693B / 295L | 简体中文 | 46 | 44 | 9 | 无 | 完整区分 Ramp 支出 `56.5%` / 用量 `55.3%` |
| [04_financial_analysis.md](file:///home/antigravity/soohucn-gif/long-term-invest/research/companies/anthropic/04_financial_analysis.md) | 65,649B / 430L | 简体中文 | 104 | 37 | 24 | 无 | 424B4 财报底表权威；L146 Ramp 简写已于第 4 节澄清 |
| [05_management_governance.md](file:///home/antigravity/soohucn-gif/long-term-invest/research/companies/anthropic/05_management_governance.md) | 66,740B / 318L | 简体中文 | 103 | 84 | 21 | 无\* | \*L42“待补”指 LTBT 真实第 5 席位空缺（非稿件占位符）；`$579.3M` 与 `1.7B` 已于第 4 节按终版裁决 |
| [06_regulatory_legal_risk.md](file:///home/antigravity/soohucn-gif/long-term-invest/research/companies/anthropic/06_regulatory_legal_risk.md) | 75,997B / 336L | 简体中文 | 73 | 70 | 12 | 无 | `Bartz`、Elvis、四州 AG、DoD 上诉、空头 `19.45%` 均已核实 |
| [07_valuation_model.md](file:///home/antigravity/soohucn-gif/long-term-invest/research/companies/anthropic/07_valuation_model.md) | 44,127B / 322L | 简体中文 | 13 | 8 | 27 | 无 | 全表与 JSON **`0` 漂移**；`Post-GS 18.292B` 闭合；3 张 PNG 英文无乱码 |
| [08_catalysts_market_access.md](file:///home/antigravity/soohucn-gif/long-term-invest/research/companies/anthropic/08_catalysts_market_access.md) | 55,009B / 266L | 简体中文 | 58 | 54 | 5 | 无 | 解禁表（`4.1B`/`3.0B`）与 Morningstar `$92` 准确；评级家数附圣诞周扩容说明 |
| [09_bear_case_red_team.md](file:///home/antigravity/soohucn-gif/long-term-invest/research/companies/anthropic/09_bear_case_red_team.md) | 71,903B / 396L | 简体中文 | 38 | 28 | 16 | 无\*\* | \*\*L395 含一句陈旧尾注“第 5.5 节将在 07 发布后补全”（正文 §5.5 已完整写就）；§5.5 引用修复前 `07` 快照 |

- **虚构引用检查**：抽检全部 SEC 备案（CIK `0002130357`、424B4、S-1/A、Form 4）、法院案号（`Bartz` `3:24-cv-05417`、`DoD` D.C. Circuit `26-1049`/`26-1162`）、法案编号（`S. 6088`、`(EU) 2026/2274`）及机构研报，**未发现任何伪造来源或虚构数字**。
- **可交接性确认**：全部前置模块 `01`–`09` 及可执行模型均已完成审计闭环，**准予正式移交 `ant-ic`（`00_executive_summary_ic_memo.md`）汇总出具最终投资委员会备忘录**。
