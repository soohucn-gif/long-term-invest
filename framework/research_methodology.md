# 机构级多学科长期投资研究方法论 (Institutional Investment Research Methodology)

> **文档状态**：正式版 v1.0 | **基准日期**：2026-12-28 | **维护角色**：研究框架架构师 (`framework-arch`)  
> **适用范围**：本仓库 `long-term-invest` 覆盖的全部一级市场私募标的（Private Equity / Pre-IPO / Growth）与二级市场上市标的（Public Equities）  
> **核心理念**：融合顶级投行卖方研究（Goldman Sachs / Morgan Stanley ER & IB）、战略咨询商业尽调（McKinsey / BCG / Bain CDD）、基本面与宏观对冲/私募基金（Sequoia / Coatue / Bridgewater / Baupost）、硬科技风投（a16z / Lux Capital）、法律监管合规、量化估值建模、红队做空事前验尸（Red-Team Pre-Mortem）、独立审计复核与投资委员会（IC）组合管理决策体系。

---

## 1. 设计哲学与核心原则

本方法论旨在解决复杂硬科技与长周期复合增长标的在研究中常见的五大痛点：**叙事大于证据、单一视角盲区、静态口径失真、估值不可复现、买卖决策与持仓周期错配**。全部研究项目必须遵循以下五项基本原则：

1. **证据驱动与置信度透明（Evidence-Driven & Provenance Transparency）**：任何关键数字、市占率、技术里程碑、定价锚与政策结论均须附带来源、发布日期与置信度标签；严禁将过期数据冒充当前事实，严禁编造数据或引用。
2. **独立制衡（Structural Checks & Balances）**：将「看多叙事与基本面尽调」同「量化估值（Valuation）」「红队做空/事前验尸（Red-Team Pre-Mortem）」「独立事实核查与审计（Verification Audit）」在角色与权限上物理隔离，未经审计闸门放行不得进入最终 IC 备忘录。
3. **跨周期决策解耦（Horizon-Separated Decisions）**：同一标的在短期（0–6M）、中期（6–24M）与长期（3–10Y）可能呈现截然不同的风险收益特征，评级、目标入场带、工具选择、仓位上限与止损证伪条件必须分周期独立制定。
4. **可复现量化建模（Reproducible Quantitative Modeling）**：拒绝「黑盒 Excel 截图」；所有估值、敏感性分析与情景测算均以版本化 Python 代码实现，配套自动化单元测试（`pytest`）与结构化输出（CSV/JSON/PNG）。
5. **跨公司可复用与状态可追溯（Scalable & Stateful Coverage）**：所有标的采用统一目录契约、统一评分口径与统一注册表（[`research/registry.md`](../research/registry.md)），确保从第 1 家到第 N 家标的均具备横向可比性。

---

## 2. 11 部门多学科投研角色矩阵（含框架架构师）

研究团队由 **1 名框架架构师（Framework Architect）** 与 **11 个专业投研部门（01–11）** 构成，覆盖从行业宏观到 IC 决策的全链路闭环：

| 编号 / 代码 | 部门名称（中 / 英） | 对标机构原型 | 核心交付物 | 核心分析框架与方法 | 必答核心问题 (Key Questions) |
| :--- | :--- | :--- | :--- | :--- | :--- |
| **FA** | **研究框架架构师**<br>(Framework Architect) | 机构研究总监 / Research Ops | `framework/research_methodology.md`<br>`research/registry.md`<br>`README.md` | 投研治理设计、评分 rubric、审计闸门 SOP、跨公司注册管理 | 如何确保不同赛道、不同上市/私募阶段的标的在统一质量基准下可比且可审计？ |
| **01** | **行业与宏观商业尽调部**<br>(Consulting CDD & Macro Desk) | McKinsey / BCG / Bain CDD + Bridgewater Macro | `01_industry_macro.md` | TAM/SAM/SOM 自上而下与自下而上拆分、S 曲线渗透率、利润池映射 (Profit Pool Mapping)、宏观利率/贴现率/CapEx 周期与地缘需求驱动 | 赛道真实可触达市场有多大？长期利润池向产业链哪一环集中？当前处于周期与渗透率的什么阶段？ |
| **02** | **硬科技与工程尽调部**<br>(Deep-Tech & Engineering DD Desk) | a16z / Lux Capital Technical DD | `02_tech_product_dd.md` | 第一性原理物理/工程边界、TRL 成熟度、量产良率与爬坡速率、迭代闭环速度、供应链单点瓶颈与技术债审计 | 核心技术优势是否具备物理/工程壁垒？关键里程碑是「已验证量产」还是「PPT 目标」？最大工程瓶颈在哪里？ |
| **03** | **商业模式、护城河与竞争情报部**<br>(Strategy, Moat & Competitive Intelligence Desk) | Sequoia / Coatue / McKinsey Strategy | `03_business_competition.md` | Unit Economics (ARPU, Churn, Payback, LTV:CAC)、7 Powers / 巴菲特护城河分类、飞轮效应、竞争对手对标矩阵与份额迁移 | 公司凭什么持续攫取超额利润？护城河随规模是在加宽还是被侵蚀？哪个竞品最可能改变终局？ |
| **04** | **投行财务与会计尽调部**<br>(IB Financial & Accounting DD Desk) | Goldman Sachs / Morgan Stanley ER & IB | `04_financial_analysis.md` | 收入分部拆解、毛利/EBITDA/FCF 桥梁、CapEx 结构（扩张性 vs 维持性）、资产负债表与稀释分析、多源口径核对表 | 历史与当期真实增长质量如何？何时跨越 FCF 拐点？私募披露缺口或非 GAAP 口径是否存在粉饰？ |
| **05** | **治理、组织与创始人尽调部**<br>(Governance, Org & Founder DD Desk) | Institutional PE / Hedge Fund Management DD | `05_management_governance.md` | 创始人/核心高管梯队画像、组织文化与人才留存、双层股权/超级投票权、董事会独立性、资本配置纪律 (ROIC)、关联交易与关键人风险 | 管理层历史兑现记录如何？创始人精力分散或关联交易是否损害小股东利益？继任机制是否健全？ |
| **06** | **法律、监管、政策与地缘风险部**<br>(Legal, Regulatory, Policy & Geopolitical Risk Desk) | Institutional Compliance & Sovereign Risk | `06_regulatory_legal_risk.md` | 许可与环保审批、频谱/数据/反垄断监管、政府合同集中度与政治摆动、出口管制 (ITAR/EAR)、主权保护主义、诉讼与 ESG 风险矩阵 | 哪些监管/牌照/政治变量拥有「一票否决」级的非线性冲击？地缘碎片化是顺风还是逆风？ |
| **07** | **量化估值与金融建模部**<br>(Quantitative Valuation & Financial Modeling Desk) | IB Valuation / Quant Fundamental Funds | `07_valuation_model.md`<br>`model/valuation.py`<br>`model/test_valuation.py`<br>`model/outputs/` | 多重估值三角验证（SOTP、DCF、可比倍数 EV/Sales、EV/EBITDA、P/E、EV/ARR、Rule of 40）、Bear/Base/Bull 三情景、WACC 与终值敏感性矩阵、蒙特卡洛/概率加权期望值 | 剥离叙事溢价后，各业务分部值多少钱？当前价格隐含了哪些远期假设（Reverse DCF）？哪些变量对估值最敏感？ |
| **08** | **资本市场、流动性与催化剂部**<br>(Capital Markets, Liquidity & Catalysts Desk) | Wall Street ECM / Event-Driven Hedge Fund | `08_catalysts_market_access.md` | 上市/私募状态核验、定价锚（Tender/Secondary 或股价/空头仓位/解禁期）、参与通道与费用/NAV 溢折价对比、一致性预期 vs 差异化认知 (Variant Perception)、分周期催化剂日历 | 市场已经计入了什么？不同类型投资者通过何种通道参与最划算？未来 0–6M / 6–24M / 3–10Y 有哪些确定性重估节点？ |
| **09** | **红队做空与事前验尸部**<br>(Red-Team / Short-Seller & Pre-Mortem Desk) | Baupost / Muddy Waters / Short-Seller Discipline | `09_red_team_premortem.md` | Steelman 做空论证、事前验尸（假设 3 年后亏损 50%+ 倒推失败路径）、隐性杠杆与估值泡沫压力测试、最脆弱假设清单 | 若本次投资惨败，最可能的 3–5 条致死路径是什么？看多逻辑里有哪些未经证伪的「信仰级假设」？ |
| **10** | **独立事实核查与审计部**<br>(Independent Verification & Audit Desk) | Institutional Audit / Research Quality Control | `10_verification_audit.md` | 跨文档数字一致性稽核、一手信源抽检、时效性验证（剔除陈旧口径）、置信度标签审计、模型代码运行与 `pytest` 独立复核 | 所有跨报告核心指标是否 100% 自洽？是否存在无来源论断、口径混用、计算错误或逻辑断点？能否放行 IC？ |
| **11** | **投资委员会与组合管理综合部**<br>(IC / Portfolio Manager Synthesis) | CIO / Multi-Strategy IC PM | `00_investment_memo.md` | 综合多空权衡、10 分制加权打分、分周期买卖评级、入场/退出估值带、仓位建议、执行工具与止损证伪条件 (Kill-Switches) | 最终投不投、用什么工具投、在什么价格区间投、仓位多大、出现什么信号必须果断退出？ |

> **私募 vs 上市标的适配规则**：  
> - **私募标的（Private / Pre-IPO）**：04 部门须增设「融资轮次、要约收购（Tender Offer）、稀释与披露质量缺口」分析；08 部门须重点对比一级直投、二级私募平台/SPV（双层费用与 Carry）、公开市场持股基金（CEF/ETF 相对 NAV 溢折价）与公开市场映射标的（Proxies）；分周期评级须标注「不可直接做空」。  
> - **上市标的（Public Equities）**：04 部门以 SEC/交易所定期财报及审计报告为锚点；08 部门须覆盖流通盘（Float）、空头比例（Short Interest）、机构持仓结构、解禁/增发日历与卖方一致预期（Consensus）。

---

## 3. 新标的标准目录模板 (Standard Directory Template)

每新增一家覆盖公司，均须在 `research/companies/<slug>/` 下创建严格一致的文件结构。`<slug>` 命名规范：**全小写英文、数字或连字符**（例如 `spacex`、`anthropic`、`tsmc`）。

```text
research/companies/<slug>/
├── 00_investment_memo.md          # [Dept 11] IC 最终投资备忘录（唯一高管级总入口）
├── 01_industry_macro.md           # [Dept 01] 行业空间、利润池与宏观商业尽调
├── 02_tech_product_dd.md          # [Dept 02] 硬科技、工程路线图与产品尽调
├── 03_business_competition.md     # [Dept 03] 商业模式、单位经济性、护城河与竞争格局
├── 04_financial_analysis.md       # [Dept 04] 财务表现、自由现金流、融资估值与口径核对
├── 05_management_governance.md    # [Dept 05] 核心管理层、组织文化、治理与关联交易风险
├── 06_regulatory_legal_risk.md    # [Dept 06] 法律合规、行业监管、政策政治与地缘风险
├── 07_valuation_model.md          # [Dept 07] 量化估值方法、情景推演与敏感性分析报告
├── 08_catalysts_market_access.md  # [Dept 08] 资本市场状态、参与通道、预期差与催化剂日历
├── 09_red_team_premortem.md       # [Dept 09] 红队做空论证、事前验尸与压力测试
├── 10_verification_audit.md       # [Dept 10] 独立事实核查、跨文档一致性与模型审计报告
└── model/                         # [Dept 07] 可复现量化建模与可视化资产目录
    ├── valuation.py               # 主估值与情景测算脚本（含图表生成，matplotlib Agg）
    ├── test_valuation.py          # pytest 自动化校验与边界条件测试
    └── outputs/                   # 脚本生成的结构化结果与英文标注图表
        ├── valuation_summary.json # 核心估值结果与情景汇总（供 07/10/00 引用）
        ├── sensitivity_*.csv      # 关键参数敏感性矩阵
        └── *.png                  # 估值瀑布图、情景对比、热力图等（英文标签）
```

### 文档元信息头标准

每份 Markdown 研究报告开头须包含统一的元信息块，便于审计与版本管理：

```markdown
> **标的**：<公司全称> | **基准日期**：YYYY-MM-DD | **负责部门**：<编号与部门名>  
> **上市/私募状态**：<已核实状态> | **数据口径截至**：YYYY-MM-DD | **文档状态**：初稿 / 审计修订 / 终稿
```

---

## 4. 数据溯源、置信度分级与口径核对规范

### 4.1 三级置信度标签（强制要求）

每一项关键财务指标、市场规模（TAM）、技术里程碑、股价/估值锚、合同金额及监管状态均**必须**标注来源、日期与以下三类标签之一：

| 标签 | 定义 | 允许的典型信源 | 标注要求与使用限制 |
| :--- | :--- | :--- | :--- |
| **`[官方披露]`** | 监管机构备案或公司/政府官方正式发布的一手数据 | SEC EDGAR（S-1/10-K/10-Q/8-K）、招股书、交易所公告、公司官方新闻稿与技术文档、FAA/FCC/DoD/NASA/ITU 档案、法院裁定文件、财报电话会实录 | 最高权重基准；若与二手报道冲突，以最新官方披露为准（同时记录差异原因） |
| **`[权威媒体/研报估算]`** | 经由知名财经媒体报道、第三方数据库追踪或机构卖方/行业咨询测算的数据 | Bloomberg、Reuters、WSJ、FT、The Information、CNBC、Payload Space、Sacra、PitchBook、券商研报、Gartner/McKinsey 等 | 须写明具体机构与发布日期；私募公司财务常属此类，必须在报告中提示非审计局限 |
| **`[模型推算]`** | 研究团队基于上述两类输入，通过公开公式、行业对标或 Python 估值模型推导的数值 | `model/valuation.py` 输出、单元经济性反推（如 LTV:CAC、回本周期）、SOTP 分部价值、Reverse DCF 隐含增速、TAM 渗透假设 | 必须说明核心公式、关键输入参数及上游置信度等级；不得包装为既成事实 |

### 4.2 标准行内引用格式

- **推荐格式**：`<数值或结论>（<信源机构 / 文件名>, <YYYY-MM-DD>）[<置信度标签>]`
- **示例**：
  - `FY2025 总收入为 $XX.XB（SEC Form 10-K, 2026-02-18）[官方披露]`
  - `2026 年营收运行率预计达 $XXB–$XXB（Bloomberg / The Information, 2026-10-15）[权威媒体/研报估算]`
  - `Base 情景 2030E FCF Margin 为 XX.X%，对应股权公允价值 $XX.XB（model/valuation.py, 2026-12-28）[模型推算]`

### 4.3 硬性合规红线

1. **零编造原则（Zero Fabrication）**：无法核实的数据必须显式标注 `暂缺 / 待核实 (N/A)`，严禁主观猜测补数或伪造不存在的媒体日期、链接与分析师姓名。
2. **时效性强制要求（Freshness Mandate）**：以「报告基准日」为准，优先检索最新近 12–24 个月的一手数据与事件（如上市状态、IPO/要约轮次、管理层变更、监管诉讼、最新产品量产状态）；若因披露滞后仅能引用更早数据，须明示年份并解释滞后原因。
3. **口径分歧透明调节（Discrepancy Reconciliation）**：当多方信源出现实质性差异（例如收入定义不同、含不含内部发射/补贴、GAAP vs Non-GAAP、股权稀释前 vs 完全稀释估值），必须在 `04_financial_analysis.md` 与 `10_verification_audit.md` 中设立**口径核对表**，列示区间、差异原因与最终建模采纳口径。

---

## 5. 三阶段投研流水线与审计闸门 (3-Stage Pipeline & Audit Gates)

每次深度研究严格按三阶段顺序推进，并在阶段交界处设置强制质量闸门（Audit Gate）：

```mermaid
flowchart TD
    S0["启动立项: registry.md 登记与基准日锁定"] --> S1
    subgraph S1["Stage 1: 并行基本面与市场尽调"]
        D01["01 行业与宏观 CDD"]
        D02["02 硬科技与工程 DD"]
        D03["03 商业模式与竞争"]
        D04["04 财务会计与融资 DD"]
        D05["05 管理层与治理 DD"]
        D06["06 法律监管与地缘"]
        D08["08 资本市场与通道"]
    end
    S1 --> G1{"Gate 1: 输入完整性与基准对齐"}
    G1 -- "缺失/冲突/口径过期" --> S1
    G1 -- "通过" --> S2
    subgraph S2["Stage 2: 量化估值、红队对抗与独立审计"]
        D07["07 量化估值与 Python 模型"]
        D09["09 红队做空与事前验尸"]
        D10["10 独立事实核查与审计"]
    end
    D07 --> D10
    D09 --> D10
    D10 --> G2{"Gate 2: 审计放行闸门"}
    G2 -- "FAIL / P0 错误未闭环" --> S2
    G2 -- "PASS / 条件通过(已标注)" --> S3
    subgraph S3["Stage 3: 投资委员会综合决策"]
        D11["11 IC 综合备忘录 00_investment_memo.md"]
        REG["回填 research/registry.md 状态与评级"]
    end
    S3 --> G3{"Gate 3: 终稿发布验收"}
    G3 -- "完成" --> DONE["归档交付与催化剂跟踪"]
```

### 各阶段执行与闸门标准

| 阶段 / 闸门 | 参与部门 | 准入条件 / 核心任务 | 通过标准 (Pass Criteria) | 阻塞退回条件 (Block / Remediate) |
| :--- | :--- | :--- | :--- | :--- |
| **Stage 1：并行尽调** | 01, 02, 03, 04, 05, 06, 08 | 统一锁定报告基准日；08 率先核实「上市 vs 私募/IPO/分拆/并购」状态；各部门独立检索最新信源并输出结构化文档。 | 7 份独立报告落盘；所有核心数字附带来源、日期与三级标签；04 输出财务口径核对表；08 锁定定价锚。 | 存在过时基准假设、未核实上市状态、关键指标无出处或相互矛盾。 |
| **Gate 1：输入完整性** | 协调人 / 07 / 10 | 核对 01–06、08 输出是否足以支撑量化建模与风险压力测试。 | 上下游核心输入（收入/毛利/CapEx/股本/TAM/竞争假设/定价锚）全部齐备且口径清晰。 | 核心参数缺失或财务/市场口径冲突未说明，退回对应部门补证。 |
| **Stage 2：量化、对抗与审计** | 07, 09, 10 | 07 构建 Python 模型、跑通测试并产出英文图表；09 独立撰写红队做空与事前验尸报告；10 对 01–09 全量交叉稽核并独立运行 `pytest` 与估值脚本。 | `valuation.py` 可无报错复现输出；`test_valuation.py` 100% 通过；红队核心反论点具量化冲击映射；10 出具明确审计结论（`PASS` / `PASS WITH NOTES` / `FAIL`）。 | 任一会计恒等式或单调性测试失败、跨文档核心指标冲突未解决、出现 P0 级事实错误（如虚构数据/算术硬伤/误判上市状态）。 |
| **Gate 2：审计放行** | 10 (Independent Audit) | 复核 P0/P1 审计整改项是否闭环。 | P0 错误清零；P1 差异均已修复或在备忘录中显式揭示；最终口径与 `valuation_summary.json` 一致。 | 存在未闭环 P0 问题，严禁启动终版 IC 评级发布。 |
| **Stage 3：IC 综合与发布** | 11 (IC PM) + 注册表更新 | 综合 01–10 证据与分歧，完成 10 分制加权打分、分周期评级、入场/退出带、仓位与 Kill-Switches，撰写 `00_investment_memo.md` 并更新 `research/registry.md`。 | 结论直截了当；全面回应红队反论点与审计保留意见；`00` 与 `07`、`10`、`registry.md` 数值 100% 同步。 | 存在回避红队风险、无量化依据打分或跨文档估值区间不一致。 |

---

## 6. 多维度 10 分制综合评分标准与权重 (Scoring Rubric)

投资委员会（Dept 11）基于各专业部门输出，对标的进行 **8 维度、10 分制、总权重 100%** 的定量化评估：

| 评估维度 | 对应部门 | 权重 | 9.0–10.0（卓越） | 7.0–8.9（优秀） | 5.0–6.9（中性/分化） | 3.0–4.9（偏弱） | 0.0–2.9（警示） |
| :--- | :--- | :---: | :--- | :--- | :--- | :--- | :--- |
| **1. 市场空间与宏观顺风** | 01 | **10%** | 千亿/万亿美元级高确定性长期扩容，宏观与政策共振 | 空间广阔、CAGR 稳健，顺周期或结构渗透清晰 | 市场规模可观但增速放缓或受宏观周期制约 | 存量博弈、增长乏力或利润池外移 | 结构性萎缩或政策扼杀 |
| **2. 技术壁垒与工程执行力** | 02 | **15%** | 跨代技术领先且已大规模量产验证，闭环迭代极快 | 显著工程领先，核心瓶颈可控，良率持续提升 | 具备差异化技术但关键下一代里程碑待验证 | 依赖外部技术、量产爬坡屡次延误 | 技术路线证伪或工程债失控 |
| **3. 商业模式与护城河深度** | 03 | **20%** | 极强网络/规模/成本复合壁垒，LTV:CAC 卓越，强定价权 | 护城河深厚、飞轮清晰，份额稳步扩大 | 有一定壁垒但竞争加剧，定价权或留存承压 | 商业模式重资产低回报，竞品快速追赶 | 无持久护城河、持续价格战失血 |
| **4. 财务质量与现金流趋势** | 04 | **15%** | 高可见度收入、强劲 EBITDA 与 FCF，资产负债表极稳健 | 高增长叠加利润率改善，现金流拐点明确 | 增长强劲但资本开支极高或盈利波动大 | 长期烧钱、依赖外部融资输血、披露透明度差 | 现金流断裂风险、会计/口径严重存疑 |
| **5. 管理层、文化与治理** | 05 | **10%** | 顶尖创始/执行团队、极佳资本配置史、治理透明制衡 | 执行力极强、关键人有稳固副手兜底，利益整体一致 | 能力突出但存在精力分散、双层股权或关联交易隐患 | 治理不透明、频繁高管流失或资本配置失误 | 严重诚信瑕疵、重大利益输送或失控风险 |
| **6. 监管、法律与地缘韧性** | 06 | **10%** | 牌照壁垒反向构筑护城河，地缘暴露分散可控 | 监管风险可管理，政府关系与合规机制成熟 | 存在阶段性审批延迟、诉讼或局部地缘阻力 | 高度依赖单一政策/补贴或面临重大反垄断/禁令 | 存在毁灭性监管/制裁/国防断供风险 |
| **7. 估值吸引力与风险收益比** | 07 / 08 | **15%** | 显著低于 Bear/Base 价值，具备极高安全边际与非对称上行 | 相对 Base 具备可观折价，下行有基本面支撑 | 定价基本充分（Fairly Valued），需靠业绩兑现驱动 | 显著透支中期增长，上行空间有限而下行脆弱 | 极端叙事泡沫，隐含不切实际终值假设 |
| **8. 流动性、通道与催化剂** | 08 | **5%** | 高流动性公开市场、费率极低、近端催化剂清晰密集 | 通道顺畅、折溢价合理，催化剂可跟踪 | 存在锁定期/二级溢价/SPV 费用摩擦但尚可接受 | 流动性极差、NAV 溢价陷阱显著、缺乏退出路径 | 无法合规退出或交易对手/结构性风险极高 |
| **合计权重** | **01–08** | **100%** | — | — | — | — | — |

### 总分计算与硬性约束规则

- **加权综合得分**：`Total Score = Σ(维度得分 × 权重)`，满分 10.0 分。
  - **8.0–10.0**：顶级复利核心标的（Core Compounder Candidate），具备重仓配置基础（仍需结合第 7 项估值与分周期信号）。
  - **6.5–7.9**：优质但存在估值/治理/流动性权衡（Selective / Tactical Candidate），强调入场价格纪律与仓位控制。
  - **5.0–6.4**：观察级标的（Watchlist / Neutral），等待关键里程碑验证或更有吸引力的安全边际。
  - **< 5.0**：原则上回避（Avoid），除非存在特殊事件驱动或做空机会。
- **治理与监管一票约束（Hard Override）**：若「维度 5（治理）」或「维度 6（监管与地缘）」任意一项得分 **< 3.0**，即便总分较高，IC 亦须触发强制风险限额（仓位封顶为观察仓/卫星仓）或暂停买入。
- **审计否决权（Audit Gate Override）**：若 `10_verification_audit.md` 结论为 `FAIL`，综合评分标记为 `SUSPENDED`，不得用于正式投资决策。

---

## 7. 分周期买卖决策框架 (Horizon-Based Decision Framework)

本体系严禁给出模糊单一的「看好/看空」口号，必须针对三个独立周期分别输出可执行方案：

| 投资周期 | 定位与主要驱动因子 | 典型时间窗口 | 估值锚定重点 | 主要风险类型 |
| :--- | :--- | :--- | :--- | :--- |
| **短期 (Short-Term)** | 战术与事件驱动（Tactical / Event-Driven）：催化剂落地、盈利/发射/产品预期差、IPO/解禁/流动性溢折价 | **0–6 个月** | 交易定价锚、隐含波动率、相对可比倍数、NAV 溢折价 | 估值压缩、事件延迟、流动性踩踏、情绪反转 |
| **中期 (Medium-Term)** | 基本面兑现与估值重塑（Fundamental Re-Rating）：新产品量产爬坡、毛利/FCF 拐点、市场份额扩张、竞争格局定型 | **6–24 个月** | Forward EV/Sales、EV/EBITDA、SOTP 分部重估、业绩修正趋势 | 执行跳票、CapEx 超支、竞品冲击、监管推迟 |
| **长期 (Long-Term)** | 终局复利与期权兑现（Secular Compounder）：行业终局利润池归属、技术代际垄断、远期新曲线（Optionality） | **3–10 年** | 概率加权多情景 DCF、远期稳态 FCF 收益率、资本配置复利 | 技术范式颠覆、地缘脱钩、治理退化、终值假设失效 |

### 7.1 标准化评级标签 (Action Tags)

| 评级标签 | 含义 | 执行姿态 |
| :--- | :--- | :--- |
| **`强力买入 (Strong Buy)`** | 相对公允价值存在显著安全边际且催化剂/护城河高度共振 | 积极建仓至该周期目标仓位上限 |
| **`增持 / 逢低买入 (Buy / Accumulate)`** | 基本面优质且风险收益比有利，适合分批或回调建仓 | 在目标入场估值带内分批吸纳 |
| **`持有 / 观察 (Hold / Watch)`** | 长期看好但当前估值偏满或存在近端不确定性 | 已有仓位维持不动，新增资金观望 |
| **`减持 / 回避 (Trim / Avoid)`** | 估值显著透支预期、风险收益不对称偏空或通道摩擦过高 | 削减仓位或放弃新开仓 |
| **`卖出 / 做空 (Sell / Short)`** | 逻辑证伪或极端泡沫且具备直接可做空工具（仅限高流动性上市标的） | 清仓退出或小仓位风控对冲/做空；私募标的须标注「不适用直接做空」 |

### 7.2 价格带、工具、仓位与证伪机制规范

每份 `00_investment_memo.md` 的决策表均须完整填列以下五要素：

1. **入场 / 加仓 / 减仓 / 退出估值带 (Entry / Trim / Exit Bands)**：
   - 锚定 `valuation_summary.json` 中的 `Bear / Base / Bull` 公允价值区间（例如：强安全边际买入带 `≤ 0.80× Base FV`；合理吸纳带 `0.80×–0.95× Base FV`；中性持有带 `0.95×–1.15× Base FV`；分批兑现带 `≥ 1.25× Base FV` 或逼近 `Bull FV`）。
   - 对非流动性私募/SPV 通道，必须叠加 **流动性折价（Illiquidity Discount，典型 15%–30%）与双层费率折价** 后再与公开价值带比较。
2. **执行工具优先级 (Execution Vehicles)**：
   - 明确区分：公开市场普通股/期权、一级直接股份/要约配售（Tender Offer）、二级私募平台/SPV（须揭示管理费、Carry、底层穿透权与对手方风险）、公开市场持股载体（CEF/ETF/上市公司股权映射，须监控相对 NAV 溢折价）、行业 Proxy/对冲篮子。
3. **仓位上限指引 (Position Sizing Caps, % of Portfolio NAV)**：
   - **上市高流动性标的**：核心重仓 `5%–10%` | 常规/中期配置 `2%–5%` | 战术/观察/卫星 `0.5%–2%`（单标的通常不超过 `10%`）。
   - **私募低流动性标的**：单一项目原则上 `≤ 3%–5%`，合计非流动性私募敞口服从组合流动性预算约束。
4. **止损与逻辑证伪条件 (Thesis Kill-Switches)**：
   - 严格区分「价格波动」与「投资逻辑证伪」。每条 Kill-Switch 必须包含：**具体可量化指标 + 触发阈值 + 观察窗口 + 预设动作（减仓/清仓/召开临时 IC 复核）**（例如：连续 2 个季度核心留存率跌破阈值、关键技术里程碑延期超过 18 个月、核心牌照吊销、重大治理违规或关联利益输送、净现金流恶化突破融资安全线）。

---

## 8. 量化建模与可视化标准 (Modeling & Visualization Standards)

### 8.1 Python 运行环境与模型规范

- **统一解释器**：仓库级 `.venv/bin/python`（通过 `uv sync` 基于 `pyproject.toml` / `uv.lock` 创建，亦可直接调用 `uv run python` / `uv run pytest`；预装 `pandas`、`numpy`、`yfinance`、`matplotlib`、`pytest`）。
- **代码架构**：
  - `model/valuation.py`：参数字典/数据类集中管理、无魔法数字（禁止在报告中出现脚本未生成的计算值）；覆盖主估值法与交叉验证法（如 SOTP + DCF + 可比倍数）、`Bear / Base / Bull` 三情景及双变量敏感性矩阵；输出结构化 `model/outputs/valuation_summary.json` 与 CSV 文件。
  - `model/test_valuation.py`：使用 `pytest` 覆盖：① 财务恒等式（如分部之和等于合并、EV = Equity + Debt − Cash）；② 参数边界与无 `NaN / Inf`；③ 情景单调性（`Bear ≤ Base ≤ Bull`）；④ WACC 与终值增长率合理性（`WACC > g`）；⑤ 敏感性网格完整性与输出文件可生成性。

### 8.2 图表可视化规范（防乱码硬性要求）

- **无头渲染后端**：所有 Python 绘图脚本顶部**必须**显式声明：
  ```python
  import matplotlib
  matplotlib.use("Agg")
  import matplotlib.pyplot as plt
  ```
- **全英文图表标注（Mandatory English Labels）**：为避免 Linux 无头环境下中文字体缺失导致方块乱码（CJK glyph/tofu issues），**所有生成图片（`.png`）内的标题、坐标轴标签、图例、数据标注与底部来源脚注一律使用简洁专业的英文**；正文分析与 Markdown 图注则保持专业简体中文（双语衔接）。
- **机构级视觉规范**：
  - 分辨率：`dpi=150`–`300`，启用 `bbox_inches="tight"`；背景纯白、移除顶部/右侧多余边框（despine）。
  - 统一语义配色：深海军蓝/石板蓝（Base Case / 历史实际）、翡翠绿（Bull Case / 正向贡献）、砖红/琥珀橙（Bear Case / 风险减项）、中性灰（基准线 / 当前市场定价锚）。
  - 必配信息：每张图表须包含**单位（如 USD Billions、%）、基准日期（As of YYYY-MM-DD）及数据来源/标签（Source & Provenance）**。
  - 输出路径：统一保存于 `research/companies/<slug>/model/outputs/*.png`，不得散落于仓库根目录。

---

## 9. 文档版本与修订说明

| 版本 | 日期 | 修订内容 | 负责角色 |
| :--- | :--- | :--- | :--- |
| v1.0 | 2026-12-28 | 初始化 11 部门多学科投研方法论、三阶段审计闸门、三级置信度标签、10 分制评分权重、分周期买卖决策框架与量化可视化规范 | `framework-arch` |
