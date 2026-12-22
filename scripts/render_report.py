from pathlib import Path
import html, json
import pandas as pd
from score import ROOT
esc=html.escape
x=pd.read_csv(ROOT/'output/score_details.csv')
ev=pd.read_csv(ROOT/'data/evidence.csv')
cfg=json.loads((ROOT/'data/weights.json').read_text())
st=json.loads((ROOT/'output/run_summary.json').read_text())
factor_names={'growth':'营收同比','core_growth':'扣非利润同比','quality':'扣非ROE','value':'盈利收益率','dividend':'股息率','leverage':'低负债率','cash':'经营现金流/净资产','reversal':'5日反转','lowvol':'20日低波动'}
def table(df):
    return df.to_html(index=False,escape=True,border=0,classes='data')
rank=x[['name','segment','return20','score_A','rank_A','score_B','rank_B','segment_rank_B']].copy()
rank.columns=['样本股','二级行业（待核）','20日涨跌幅%','A分数','A排名','B分数','B排名','行业内B排名']
for c in ['20日涨跌幅%','A分数','B分数']:rank[c]=rank[c].map(lambda v:f'{v:.2f}')
weight=pd.DataFrame([{'因子':factor_names[c],'A统一':f'{cfg["weights_A"][c]:.1%}',**{s:f'{w[c]:.0%}' for s,w in cfg["weights_B"].items()}} for c in cfg["factors"]])
market=x.groupby('segment').agg(近20日样本平均涨跌幅=('return20','mean'),平均营收同比=('revenue_yoy','mean'),平均扣非利润同比=('core_profit_yoy','mean'),日波动率均值=('lowvol',lambda z:-z.mean())).reset_index().round(2)
market.columns=['行业样本组','近20日平均涨跌幅%','平均营收同比%','平均扣非利润同比%','日波动率均值%']
evidence=''.join(f'<tr><td>{esc(r.id)}</td><td>{esc(r.date)}<br>{esc(r.broker)}</td><td>{esc(r.segment)}</td><td>{esc(r.logic)}</td><td>{esc(r.risks)}</td><td><a href="{esc(r.source_url)}">来源</a> · {esc(r.source_type)}</td></tr>' for r in ev.itertuples())
raw_links=''.join(f'<li>{esc(r.name)}（{esc(r.code)}）：<a href="{esc(r.source_url)}">财务与估值</a> · <a href="https://www.zhunshangshi.com/hq/detail.php?ts_code={esc(r.code)}">日行情</a></li>' for r in x.itertuples())
focus=x.loc[x.name=='分众传媒'].iloc[0]
con=pd.DataFrame([{'因子':factor_names[c],'原始值':f'{focus[c]:.2f}','样本分位分':f'{focus[c+"_pct"]:.2f}','行业权重':f'{focus["w_"+c]:.0%}','加权贡献':f'{focus["contrib_"+c]:.2f}'} for c in cfg['factors']])
sens=pd.read_csv(ROOT/'output/rank_stability.csv').merge(x[['code','name','rank_B']],on='code')[['name','rank_B','min','max']].sort_values('rank_B')
sens.columns=['样本股','B基准排名','扰动最优名次','扰动最差名次'];sens=sens.astype({k:int for k in sens.columns[1:]})
h=f'''<!doctype html><html lang="zh-CN"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1"><title>传媒行业智能投研系统 V2.0</title><style>
*{{box-sizing:border-box}}body{{margin:0;background:#f5f7fb;color:#16243a;font-family:"Microsoft YaHei","PingFang SC",Arial,sans-serif;font-size:15px;line-height:1.75}}
main{{max-width:1140px;margin:auto;padding:32px 22px 60px}}header{{background:#102b4b;color:#fff;padding:46px 36px;border-radius:16px;box-shadow:0 14px 36px #16243a20}}h1{{font-size:32px;line-height:1.3;margin:10px 0 18px}}h2{{font-size:24px;color:#15395a;margin:34px 0 12px}}h3{{font-size:18px;margin:22px 0 8px}}p{{margin:10px 0}}.meta{{color:#b5d3e8;font-size:14px}}.card{{background:white;padding:24px;border-radius:12px;margin:18px 0;border:1px solid #dde6ee}}.grid{{display:grid;grid-template-columns:repeat(4,1fr);gap:12px}}.stat{{border-left:3px solid #2c7eb7;padding:8px 12px;background:#eff6fb}}.stat strong{{font-size:26px;color:#15395a;display:block}}.accent{{background:#e9f4ff;border-left:4px solid #2974a5;padding:12px 16px}}.warn{{background:#fff6e6;border-left:4px solid #bb791a;padding:12px 16px}}a{{color:#1769a5;text-decoration:none;overflow-wrap:anywhere}}a:hover{{text-decoration:underline}}nav{{display:flex;gap:16px;flex-wrap:wrap;margin-top:20px}}nav a{{color:#d4e7f5}}table{{border-collapse:collapse;width:100%;font-size:13px;line-height:1.5}}th{{background:#e8eff7;color:#15395a;text-align:left}}td,th{{padding:10px 9px;border-bottom:1px solid #e0e7ed;vertical-align:top}}tr:nth-child(even) td{{background:#f9fbfd}}.scroll{{overflow:auto}}.small{{font-size:13px;color:#576b7d}}.flow{{display:flex;flex-wrap:wrap;gap:10px;align-items:center}}.flow span{{background:#e8f2fa;border:1px solid #d7e7f3;border-radius:8px;padding:9px 12px}}@media(max-width:700px){{.grid{{grid-template-columns:repeat(2,1fr)}}h1{{font-size:26px}}main{{padding:14px}}header{{padding:26px 20px}}.card{{padding:14px}}}}@media print{{body{{background:white}}main{{max-width:none;padding:0}}header{{background:white;color:#15395a;border:1px solid #ddd;box-shadow:none}}.meta,nav a{{color:#333}}.card{{break-inside:auto;box-shadow:none}}tr{{break-inside:avoid}}}}
</style></head><body><main><header><div class="meta">研究原型 V2.0 · 信息截止 2026-12-20 · 行情截止 2026-12-18</div><h1>基于 AI Skill 与差异化多因子模型的<br>传媒行业智能投研系统</h1><p>将分析师的行业判断转化为可解释的指标与评分，并通过统一权重的基准模型检验差异化建模对研究排序的影响。</p><nav><a href="#industry">行业研究</a><a href="#method">因子模型</a><a href="#stock">个股报告</a><a href="#results">评分结果</a><a href="#prior">历史因子证据</a><a href="#limits">验证与局限</a><a href="#sources">来源</a></nav></header>
<div class="card"><div class="grid"><div class="stat"><strong>4</strong>二级行业框架</div><div class="stat"><strong>11</strong>研报证据条目 / 4份报告</div><div class="stat"><strong>12</strong>样本公司</div><div class="stat"><strong>240</strong>行情记录</div></div><p class="warn"><b>范围声明：</b>中信2.0分类已核对，当前名单按业务临时映射（每组3家公司），尚非正式中信成分股全量。财务与行情为公开数据，未以模拟值替代；分众财报另与官方公告核对。已复核旧中证1000因子底稿，未做本次传媒历史收益回测，不得据此声称预测效果优异。</p><h3>核心问题</h3><p>传媒公司的商业模式差异很大，统一指标权重会忽略经营驱动力的不同。本项目不用AI直接预测股价，而是让AI梳理研报、追溯证据、提出因子与权重假设；Python以同一截面计算A/B两套分数及敏感性。对模型未能度量的版号、用户留存、AI商业化等变量，保持待跟踪而非编造数值。</p><div class="flow"><span>研报证据 Skill</span> → <span>因子转化 Skill</span> → <span>个股研究 Skill</span> → <span>评分与检验 Skill</span></div><p class="small">复用既往量化小组报告中的分位排序、反转、低波动与时间点/稳健性检验思路；不照搬原中证1000权重或交易端代码；复核旧小组历史因子结果，作为跨股票池的外部先验，不能替代传媒历史检验。本次聚焦投研评分而非交易执行。</p></div>
<h2 id="industry">一、行业投资逻辑：先框定研究对象，再凝练证据</h2>
<div class="card"><p>中信证券行业分类2.0的传媒一级行业可分为媒体、广告营销、文化娱乐、互联网媒体；本文不把申万的游戏、出版等二级分类直接混用。公开研报使用的申万行业统计仅作为参考线索，最终成分归属须按正式中信名单确认。</p>
<h3>媒体｜看经营现金流与分红能否稳定，而非只看AI概念</h3><p>兴业证券12月年度策略判断，教材需求随学段分化，渠道效率和控费可部分抵消传统需求压力；申万宏源12月13日周报关注教育出版稳定性和分红。二者共同指向现金创造、ROE与分红持续性，风险在需求变化及渠道成本。AI语料授权属于待验证增量，不将概念等同于已经实现的收入。故B模型提高股息率与现金指标权重。</p>
<h3>广告营销｜收入增长能否真正变成利润和现金</h3><p>兴业证券认为线上效果广告获增量预算的可能性较高；申万宏源强调广告主预算可能滞后于消费复苏，并关注行业整合。两者并不矛盾：行业预算转移与总需求复苏具有不同传导路径。因此观察营收、扣非利润、扣非ROE及现金流，而不仅是广告代理流水或AI叙事。风险包括客户缩减预算、媒体采购成本、并购不达预期。</p>
<h3>文化娱乐｜内容供给与新品周期驱动业绩，不能忽视基数</h3><p>兴业证券强调新品及海外发行；中金公司跟踪游戏版号落实、影视档期与内容催化；华龙证券关注年末影视供给。其共同逻辑是内容推出到收入兑现存在不确定性，故更重视收入和扣非利润的实际增长，但游戏版号、流水、影片票房等领先指标需逐公司补充，此处的财务数据是滞后代理。也应避免将单部爆款带来的同比低/高基数误判为长期经营趋势。</p>
<h3>互联网媒体｜用户注意力竞争与AI内容供给同时影响变现</h3><p>中金和申万宏源均跟踪AI内容生产；兴业证券同时提醒分配流量的能力和制作方商业化约束，华龙证券跟踪短剧治理。可形成两种情景：AI降低供给成本但竞争加剧，或优质内容扩大有效付费。营收、扣非ROE和现金转换是可量化的事后验证，会员留存、广告ARPU、内容成本及监管合规是尚未量化的领先指标。</p>
<h3>市场观察：样本而非行业指数</h3><div class="scroll">{table(market)}</div><p>截至12月18日，文化娱乐样本的过去20个交易日平均涨幅高于其他三组，但其平均扣非利润同比较弱，说明价格表现与当期基本面并非简单一致。广告组样本平均营收增长为正而平均扣非利润下降，进一步支持“增长质量”需验证的研究判断。每组仅3家公司，均值受个别股票影响，不可外推为中信行业指数表现。</p>
<h3>研报证据链</h3><div class="scroll"><table><thead><tr><th>ID</th><th>日期/机构</th><th>归属</th><th>投资逻辑（转述）</th><th>风险</th><th>来源</th></tr></thead><tbody>{evidence}</tbody></table></div></div>
<h2 id="method">二、由研究判断转化为量化因子</h2>
<div class="card"><p>基准模型 A 给同一组9个因子等权，差异化模型 B 保持股票池、数据与因子定义一致，仅按二级行业调整权重。这样可以把排序变化归因于权重设计，而非更换数据或模型。初始权重是依据研报逻辑作出的研究者设定，未由历史收益拟合。</p><div class="scroll">{table(weight)}</div>
<h3>评分方法</h3><ol><li>锁定同一交易日和共同报告期，核对主键唯一性、财务有效性与20个交易日行情的完整性。</li><li>所有因子统一为值越大越有利于该评分假设的方向；以全体样本截面秩分位转换到0—100（平均并列名次；分数 = 100×(名次-1)/(N-1)）。小样本采用秩分位而非复杂参数化去极值。</li><li>估值为100/正PE(TTM)，非正或不可解释的PE仅赋保守0值并标记，不视为低估。现金为100×每股经营现金流/每股净资产，与同一报告期可比；负债率取反。5日反转为最近5日日涨跌幅复合收益的相反数；低波动为最近20日日涨跌幅标准差的相反数。</li><li>综合分数 S = Σ(w × 因子分位分)。在同一行业内比较排名，并提供全样本排名作演示；由于不同行业权重不同，跨行业分数不是预期收益或完全可比的投资价值。</li></ol>
<p class="accent"><b>为何不用LLM直接打分：</b>同样的研报喂给不同模型可能得出不同数字，且无法逐项复算。本系统把AI意见留在证据与参数层，每个得分都有可复算的因子贡献。模型A/B对照及逐权重扰动让研究假设可以被检验。</p></div>
<h2 id="stock">三、个股投资研究：分众传媒（002027.SZ）</h2>
<div class="card"><p><b>核心研究判断：</b>现金产生能力和盈利质量构成其研究价值基础，但短期广告需求、核心经营利润同比仍承压。并购有待观察整合与合规条件的实际影响；不能用非经常收益掩盖基本面，也不把行业复苏预期直接视为已兑现。</p>
<div class="grid"><div class="stat"><strong>5.64元</strong>12月18日收盘</div><div class="stat"><strong>25.60倍</strong>第三方PE(TTM)</div><div class="stat"><strong>6.74%</strong>第三方股息率</div><div class="stat"><strong>{focus.score_B:.2f}</strong>本样本B评分</div></div>
<h3>商业模式与关键判断</h3><p>公司以楼宇媒体与影院银幕广告业务为主。研究其盈利质量时应区分广告主投放预算、点位经营效率与成本端。申万宏源12月13日观点认为消费预算修复可能滞后，同时关注并购整合和分红；这需要实际季度收入、扣非利润以及现金流共同验证。</p>
<h3>真实财务拆解（2026三季报，亿元）</h3>
<table><thead><tr><th>项目</th><th>前三季度</th><th>同比</th><th>第三季度单季</th><th>单季同比</th></tr></thead><tbody><tr><td>营业收入</td><td>91.85</td><td>-4.39%</td><td>31.93</td><td>-8.62%</td></tr><tr><td>归母净利润</td><td>44.76</td><td>+5.55%</td><td>13.48</td><td>-14.48%</td></tr><tr><td>扣非归母净利润</td><td>35.88</td><td>-10.41%</td><td>12.97</td><td>-15.77%</td></tr><tr><td>经营现金流净额</td><td>60.02</td><td>+13.01%</td><td>—</td><td>—</td></tr></tbody></table>
<p>前三季度归母利润与扣非利润差约8.88亿元，季报披露非流动资产处置损益约5.76亿元、政府补助约3.07亿元。归母增长并不意味着经常性经营盈利改善；单三季度收入与扣非利润均下降更需要关注。另一方面经营现金流/归母利润约1.34倍，反映当期现金流覆盖较高，但并不等于持续自由现金流。公告的加权平均ROE为29.92%，评分使用第三方扣非ROE而非混算两种口径。</p>
<h3>催化因素与反向证据</h3><p>2026年10月10日市场监管总局附条件批准分众收购新潮传媒股权，包含价格限制、非歧视服务、独家条款限制等承诺。潜在规模协同需要在实际交割、后续合规和整合成本中检验；反垄断通过不等于交易完成，不提前计入并购收益。广告主预算修复也需等待季度收入、扣非利润指标回升确认。</p>
<h3>估值和情景</h3><p>第三方12月18日PE(TTM)25.60、股息率6.74%，不能仅凭分红判断低估；尤其非经常损益会影响利润口径。其他样本广告公司是不同商业模式，简单PE倍数比较可能失真。若收入与扣非利润恢复、现金分配有持续性，研究假设改善；若核心盈利延续下降或并购整合不顺，维持高分红与估值的条件可能恶化。不作目标价预测：缺少经过统一审计的未来盈利预测与估值历史分位。</p>
<h3>评分为什么靠前？</h3><p>模型B得分{focus.score_B:.2f}，暂列12只样本第{int(focus.rank_B)}；其扣非ROE与经营现金流/净资产两个因子贡献各15分，而扣非利润增速分位仅45.45，反映增长质量尚需修复。排名前移并不表示其总分上涨，更不构成实际投资操作建议。</p><div class="scroll">{table(con)}</div>
<p class="small">公告原始来源：<a href="https://static.cninfo.com.cn/finalpage/2026-10-28/1225628192.PDF">分众传媒2026年三季报，第1—2页</a>；<a href="https://www.samr.gov.cn/fldys/tzgg/ftj/art/2026/art_2604344c3b74493c8533c6bc645c0b46.html">市场监管总局反垄断审查决定</a>；<a href="https://www.zhunshangshi.com/caiwu/?ts_code=002027.SZ">财务/估值来源（第三方）</a>。</p></div>
<h2 id="results">四、A/B模型实际算分结果</h2><div class="card"><div class="scroll">{table(rank)}</div><p>将9个因子从等权改成行业差异权重后，凤凰传媒由第8名升到并列第5，源于媒体组对分红和现金稳定性的强调；三七互娱由第5降至第7，文化娱乐组更看重成长和扣非盈利。模型A与B排名相关为{st['A_B_rank_corr']:.3f}，显示差异化部分改变了排序选择，但并不证明排序能预测未来涨跌。</p><p>光线传媒的PE数据源显示0，代码按不可解释PE处理，保留相关标记以免将0误读为便宜。完整原值、分位、权重与贡献见 score_details.csv。</p></div>
<h2 id="limits">六、稳定性检验与当前限制</h2><div class="card"><p>将B模型每个因子的权重分别向上或向下调整20%并重新归一，总计18组配置、216条股票—情景记录。与B基准排序相关系数区间{st['sensitivity_min_corr']:.3f}—{st['sensitivity_max_corr']:.3f}；小幅权重扰动基本不改变排序，但该结论仅针对一次截面与此样本。</p><div class="scroll">{table(sens)}</div><p><b>真实历史检验待补：</b>下一阶段应将权重先冻结，用未参与设计的未来窗口或严格按历史时点重新执行研报提炼与因子配置。评价每期RankIC（Spearman相关）、ICIR、最高与最低分组的未来收益差、组合换手和成本。预留历史面板计算代码，但不能将此次20日已发生涨跌幅当未来标签检验本期评分。</p><ul><li>行业池：当前12股是业务示例，正式中信成分需核对；暂未实现全行业覆盖。</li><li>来源：公开摘要不能替代完整研报；其余样本财务指标为第三方二次数据，需统一复核披露口径。</li><li>因子：AI、版号、用户、广告转化等缺少统一量化数据，只通过财务代理验证；短期反转和低波动有旧中证1000因子证据，但跨股票池、跨口径迁移未验证；低波动分层结果存在阶段反转。</li><li>历史：缺少真实点时历史财务和成分股、未来收益，回测未完成；敏感性不等于有效性。</li><li>代码：本地评分引擎通过9项自动化测试；有权限的Tushare全量获取脚本已做语法检查但未完成联机验证。</li></ul></div>
<h2 id="sources">七、资料索引</h2><div class="card"><p>分类参考：<a href="https://www.scribd.com/document/659446350/">中信证券行业分类标准2.0版及修订说明（2020年1月，转载）</a>；<a href="https://pdf.dfcfw.com/pdf/H2_AN202005191379924447_1.pdf">公开基金公告载明的四个中信传媒二级行业</a>。</p><p>近期研报四份见证据链链接；财务与行情逐股票链接如下：</p><ul>{raw_links}</ul><p>所有数据由本轮公开来源人工/API检索后结构化记录，不宣称已通过券商终端全量核验。研究报告供招聘任务方法展示，不是个性化投资建议。</p></div></main></body></html>'''
# Prior project evidence and a separate current-snapshot ablation
audit=pd.read_csv(ROOT/'output/prior_factor_audit.csv')
abl=pd.read_csv(ROOT/'output/market_factor_ablation.csv')
v2=json.loads((ROOT/'output/v2_validation_summary.json').read_text())
a=pd.DataFrame({'原项目阶段':audit.period.map({'validation':'验证期（2025.01—2026.06）','development':'开发期（2026.06—2026.11）'}),
'因子':audit.factor.map({'low_vol':'20日低波动','reversal':'5日反转'}),
'有效IC/尝试窗口':audit.valid_ic_windows.astype(str)+'/'+audit.windows.astype(str),
'RankIC均值':audit.mean_rank_ic.map(lambda v:f'{v:.4f}'),
'ICIR':audit.icir.map(lambda v:f'{v:.3f}'),
'完整五分组窗口':audit.complete_quintile_windows,
'Q5-Q1（百分点）':audit.top_bottom_return_diff.map(lambda v:f'{v*100:+.2f}')})
b=abl[['name','rank_B','rank_B0','rank_change_B0_minus_B','tech_contribution_points']].copy()
b.columns=['样本股','B排名','B0排名','名次变化（+为后移）','量价因子贡献分']
b['量价因子贡献分']=b['量价因子贡献分'].map(lambda v:f'{v:.2f}')
section=f"""<h2 id="prior">五、历史因子证据与当前量价消融：用旧项目结果检验研究假设</h2>
<div class="card"><p>本次补充材料来自此前量化投资课程小组项目（中证1000股票池），保留两项与本次模型有共同经济含义的因子。Python复核了196条逐期RankIC记录、98个信号窗口以及原项目汇总值；各阶段均值、标准差与ICIR复算一致。这里的IC是因子排序与后续收益排序的Spearman相关，ICIR为均值/样本标准差（未年化）。</p>
<div class="scroll">{table(a)}</div><p class="small">原项目以复权收盘价计算5日反转和20日低波动，截面1%/99%缩尾、标准化，并设定流动性等过滤；本次使用公开日涨跌幅，以秩分位打分，不能视为完全同口径。原项目以信号后执行日的下一交易日价格至下一调仓执行日价格生成未来收益。验证期有一窗口进入与结束同日，收益恒定，IC无定义，已单独记录；原分层聚合仍沿用旧底稿完整窗口统计。Q5-Q1为最高减最低五分位组的毛收益均值差，未扣成本，不代表可交易收益。原项目阶段命名保留，不代表本次模型的独立样本外验证。</p>
<p class="accent"><b>历史证据的启示：</b>反转的平均IC在两期均为小幅正值，但两因子的Q5−Q1分层收益差均跨期变号。低波动在开发期平均IC为0.1491，而较长验证期仅0.0071；不能因近期表现较好而提高权重，也不把这两项当作主导选股信号。</p>
<h3>模型B与B0：剥离两项量价因子</h3><p>B0保持B的股票池与财务因子百分位一致，仅把5日反转、20日低波动的权重置零，其余七项在每个行业内重新归一。B/B0排名相关为<b>{v2['current_ablation_rank_correlation']:.3f}</b>，所有股票绝对名次变化不超过<b>{v2['max_abs_rank_change']}</b>名；分众从第2降至第3，新媒从第3升至第2。恺英网络两种配置均为第1。</p>
<div class="scroll">{table(b)}</div><p>当前样本对这两个量价因子的依赖较低；保留B为预设演示模型、B0为对照，而不是依据历史旧项目重新挑选权重。排名稳定不等于能预测收益，当前模型仍须正式传媒股票池的点时历史数据验证。</p>
<p class="small">来源：用户提供的《量化投资第2次作业-2024311784-杨慕凡.zip》内小组项目因子研究结果；选取的原始结果表见data/prior_*.csv，复核代码见scripts/prior_evidence.py，输出见output/prior_factor_audit.csv及market_factor_ablation.csv。未取得旧项目完整原始行情/逐股票收益标签，不能声称从原始行情重跑历史回测。</p></div>"""
h=h.replace('<h2 id="limits">',section+'<h2 id="limits">')

(ROOT/'report.html').write_text(h,encoding='utf-8')
