---
name: citics-media-research
description: Execute evidence-based CITICS media industry research, convert analyst views into auditable factor hypotheses, analyze individual listed companies, and calculate comparable scores using verified financial and market snapshots. Use for media industry research, constituent scoring, updating evidence, and reproducible factor validation.
---

# 传媒行业投研 Skill
该项目级Skill供能够联网检索及运行Python的AI工具执行，不需要模型API密钥；人工确认数据源后运行确定性代码。不是安装到个人账号的技能。

## 输入
- 截止日期及交易日；中信行业版本、正式成分股文件及生效区间。
- 研报正文/公开摘要，保留机构、日期、标题、链接与来源类型。
- 财务字段和行情：参考 data/fundamentals.csv、data/quotes.csv。
- 若提供历史评估，单独提供每个信号日的历史成分和当时已经披露的财务、非重叠未来收益。

## 子流程1：研究证据
1. 按中信一级传媒、二级媒体/广告营销/文化娱乐/互联网媒体检索近30—90天多家券商研报；如口径变动，以正式分类和名单为准。申万分类不能代替中信。
2. 按 evidence.csv 字段记录每条观点、风险、日期、URL；同一研报的多条观点不能算作多个独立研报，转载去重；区分全文和公开摘要。
3. 汇总共识、分歧、可观察指标和缺乏数据的判断。不得将预测写成已实现业绩。

## 子流程2：投资逻辑—因子
1. 对每条逻辑记录正/负方向、定义、单位、代理程度、数据来源；无法观测的版号、AI收入、用户留存等放入跟踪清单，不随意打分。
2. 复制 data/weights.json 作为版本化假设：模型A为同一组因子等权，B为同组因子的行业差异权重。
3. 先冻结权重后检验；不得根据未来收益选择最好的一组权重并称样本外。
4. 同一交易日、同一数据口径、同一股票池运行代码。未核实的行业关系标记，不能宣称全覆盖。

## 子流程3：单股报告
1. 用披露公告为主核对收入、归母与扣非利润、现金流、ROE、资产负债表及股价估值时点；区别累计和单季、TTM和静态PE。
2. 按“核心问题—业务—投资逻辑—财务验证—估值—情景/风险—需跟踪指标”撰写报告。避免将研报目标价当作事实，列出反向证据。
3. 输出与评分模型的一致性及例外：若定性观点与当前指标相反，解释滞后或风险，不能补虚构的分数。

## 子流程4：评分和验证
执行 `python scripts/score.py --date YYYY-MM-DD --fundamentals ... --quotes ... --weights ... --out ...`。分析结果和每因子贡献，不能只给名单。
- 量化结果产生于实际输入；无有效历史数据仅做截面比较与敏感性，明确不证明收益预测能力。
- 如有经过时间点审计的历史面板，用 `--historical-panel PATH`；按日期计算Spearman RankIC、高低分组收益，并说明成本、规模、停牌等限制。不要用当前股票池反推历史。
- 输出 provenance/evidence、原始数据、模型配置、排名、贡献、敏感性、日志和限制。

## 补充：复用旧量化项目证据
- 先审计因子方向、股票池、特征口径、信号/标签日期、缺失值和阶段划分；复算已提供的逐期IC汇总值，追溯底稿。若无原始逐股标签，不得宣称从原始行情再回测。
- 跨股票池历史证据只作为研究先验，不充当本次行业验证。用同一当前股票池执行因子消融（其余权重归一），报告名次变化而非虚构的预测提升。
- 对阶段反转、无定义IC和缺失窗口进行披露，保留旧项目团队归属。
- 运行 `python scripts/prior_evidence.py`，报告输出以实算结果为准。

## 授权数据缺失时的降级模式
- 不把申万或中证名称改成中信。可以独立运行宽覆盖公开代理筛选，明确公开分类标准、时间、来源和映射规则。
- 对一级名单与各二级名单代码集合验证一致、唯一。完整保存原始字段，并按缺失情况构建独立模型（而不是对缺失估值或股息率做零填补）。
- 四因子模型采用可得的营收同比、归母净利润同比、普通ROE、5日反转，投影冻结的研究权重并归一；六因子模型仅对有效PE及股息率齐全的子样本增加两个维度。不得将其与九因子模型分数直接比较；同池比较方可讨论新增因子的排序影响。
- 标记ST、负ROE、PE缺失、利润增长与亏损基数冲突；报告通过率和排除原因。比较两来源共同字段，不一致的定义不得混用。
- 执行 scripts/public_screen.py，输出覆盖和风险清单、可解释分数、同池比较、数据源敏感性。正式中信名单到位后切回授权分支。

## 可执行入口与交付验收
- 复现本项目冻结快照：由项目根目录运行 `python scripts/run_skill.py --mode replay`；查看 output/skill_run_manifest.json（步骤状态、证据审计、输入哈希）及 skill_run_log.txt。
- 更新新时点：先由AI检索有效公告、研报并人工确认，更新evidence.csv、fundamentals.csv、quotes.csv（字段定义见原数据）；再运行 `python scripts/run_skill.py --mode refresh --date YYYY-MM-DD --information-cutoff YYYY-MM-DD --evidence PATH --fundamentals PATH --quotes PATH --out NEW_OUTPUT`。不能复制旧文字并声称是新时点分析；查找新增、冲突或失效证据，重写报告正文。
- 有中信授权成员文件时用 --membership PATH；其code、segment、as_of、source_url必须完整，财务表含disclosure_date。核验名单覆盖并解释缺失；程序不确认来源真实性。
- 单股估值必须先核对总股本、分派除息窗口、滚动财报利润，区分当前PE、预测PE和机械摊薄；若公司并购未完成不预先计入收益。保留预测主体、发布日期和假设。
- 交付输出：行业证据表、单股研究和风险跟踪、权重版本、原始快照、排名及各因子贡献、覆盖和排除名单、估值桥、复现日志及局限。初始权重是研究假设而不是历史最优权重。
