"""Add independently reproducible focus-stock bridge and operational skill demo to report."""
import html,json
import pandas as pd
from score import ROOT
p=ROOT/'report.html'; h=p.read_text()
s=json.loads((ROOT/'output/focus_valuation_summary.json').read_text())
v=pd.read_csv(ROOT/'output/focus_valuation_bridge.csv')
v=v[v.year.eq(2027)][['broker','net_profit_100m','eps_existing','pe_existing','eps_pro_forma_fixed_np','pe_pro_forma_fixed_np','required_incremental_np_100m']].round(3)
v.columns=['机构','2027E归母净利润(亿元)','原股本EPS(元)','现价远期PE','增发、利润不变EPS','增发、利润不变PE','抵消摊薄需额外净利(亿元)']
table=v.to_html(index=False,escape=True,border=0,classes='data')
h=h.replace('https://www.samr.gov.cn/fldys/tzgg/ftj/art/2026/art_2604344c3b74493c8533c6bc645c0b46.html','https://www.samr.gov.cn/fldes/tzgg/ftj/art/2026/art_cffe3e9d01cd496e9a4223f2bc88310e.html')
h=h.replace('V3.0','V4.0').replace('研究原型 V4.0','研究成果 V4.0')
h=h.replace('6.74% / 4.26%</strong>两平台股息率','4.26%</strong>公告分派推算TTM股息率')
h=h.replace('股息率6.74%（另一公开平台为4.26%，计算口径未统一）','股息率平台值6.74%及4.26%；按公告重算近12月已实施现金分红收益率为4.26%')
h=h.replace('股息率定义待用公告与除权时点复核；该差异不应被当作确定收益。','V4另按公告分派日期独立重算分众的TTM股息率为4.26%。6.74%原平台具体定义未核实，不能混同，原样保留用于整池同源评分对照。')
h=h.replace('不作目标价预测：缺少经过统一审计的未来盈利预测与估值历史分位。','不作目标价预测：缺少同口径历史估值分位；下方仅做归母净利、股本与现价的条件测算。')
section=f'''<h3>竞争优势与约束：梯媒份额不是整个广告市场份额</h3><p>市场监管总局2026年10月决定披露，2024年中国境内电梯媒体广告市场中，分众份额为50%—55%，新潮为5%—10%，拟集中后合计55%—60%。规模可提高全国广告客户覆盖能力，但该数字仅属于梯媒细分市场，非全广告市场。点位租赁、设备投入及线上广告分流仍形成成本和需求约束；附条件审批对涨价、独家签约形成限制，不能将高份额直接推导为定价权无限增强。</p><h3>估值复核：为什么25.60倍TTM与14倍左右预测PE可以同时出现？</h3>
<p>以12月18日收盘价5.64元、分派公告所载股本144.42亿股计算市值{s['market_cap_100m']:.2f}亿元；2025全年归母净利29.46亿元，加上2026前三季度44.76亿元、减去2025前三季度42.40亿元，得到TTM归母净利{s['ttm_np_100m']:.2f}亿元，复算PE为{s['ttm_pe']:.2f}倍。相同方法得到TTM扣非利润{s['ttm_core_np_100m']:.2f}亿元；以此计算为{s['ttm_core_pe']:.2f}倍（非平台标准PE）。</p>
<p>2025Q4归母净亏损约{s['2025_q4_np_100m']:.2f}亿元，年报说明原联营公司亏损及长期股权投资减值的合计净利润影响约25.28亿元，相关资产于2026年1月处置。故TTM仍包含异常季度，未来估值倍数可能随基数退出而变化；这不等于经营增长。2026年前三季度扣非利润实际下滑10.41%，需要持续验证需求。</p>
<h3>两家机构盈利预测差异及并购摊薄检验（均以12月18日价格重算）</h3>
<div class="scroll">{table}</div><p>华福证券10月28日预测2027年盈利低于2026年，而东吴证券10月29日预测增长；两家不是市场一致预期，并购纳入程度可能不同。以原股本统一重算，2027E PE为13.64—15.58倍。9月24日交易修订稿的拟新增股份为15.35亿股、发行价5.06元；假定交易完成且利润不变，股数增加{s['share_count_increase_pct']:.2f}%，每股盈利下降{s['eps_dilution_pct_if_profit_fixed']:.2f}%。上述“所需额外净利”只是抵消股本机械增加的数学门槛，并非标的盈利预测、真实合并报表或目标价。监管附条件批准限制涨价与独家条款，不能把垄断提价假设直接计入协同。</p>
<h3>分红口径复核：已实现现金和未来预期分离</h3>
<p>在2025-12-19至2026-12-18窗口内，已核实两笔除息：2026年7月9日0.19元/股、9月4日0.05元/股；2025年11月25日的0.05元不在窗口。0.24÷5.64={s['ttm_dividend_yield_pct']:.2f}%，与公开代理池4.26%一致。它不代表未来12个月将支付4.26%。前三季度经营现金流/归母净利为{s['ocf_to_np_ytd']:.2f}倍，仍应关注资本开支、租赁支付、整合成本、现金储备以及未来分红决议，而非把经营现金流等同自由现金流。</p>
<h3>研究跟踪清单｜让投资逻辑能够被推翻</h3><table><thead><tr><th>假设</th><th>支持证据</th><th>需要跟踪/反向证据</th></tr></thead><tbody><tr><td>广告需求复苏</td><td>Q3营收环比恢复（研报观点）</td><td>连续季度营收、客户结构、毛利率；同比降幅持续或扩大则削弱假设</td></tr><tr><td>现金质量较强</td><td>前三季度经营现金流增加13.01%</td><td>经营现金流、应收账款、租赁/资本开支；持续现金流走弱则降低防御性评价</td></tr><tr><td>新潮整合带来效率</td><td>反垄断附条件通过、修订股本方案</td><td>审核、注册、交割、点位优化与真实增量利润；未达到摊薄门槛则重新审视</td></tr><tr><td>AI带来广告增量</td><td>中金观点：新增广告主品类</td><td>AI客户收入、刊挂率、续投及投放利润；尚无量化验证，暂不直接加分</td></tr></tbody></table>
<p class="small">补充来源：<a href="https://static.cninfo.com.cn/finalpage/2026-04-29/1225251512.PDF">2025年报</a>；<a href="https://disc.static.szse.cn/disc/disk03/finalpage/2025-10-30/364520c7-0e40-45ad-9392-04821421afee.PDF">2025三季报</a>；<a href="https://disc.static.szse.cn/download/disc/disk03/finalpage/2026-09-24/2d37af33-aa12-4a94-92fd-35c886f8f68f.PDF#page=48">9月重组修订稿</a>；<a href="https://stock.finance.sina.com.cn/stock/go.php/vReport_Show/kind/company/rptid/846559473363/index.phtml">华福点评</a>；<a href="https://pdf.dfcfw.com/pdf/H3_AP202610301831190271_1.pdf?1793320970000.pdf=">东吴点评</a>；<a href="https://stock.finance.sina.com.cn/stock/go.php/vReport_Show/kind/company/rptid/846480840166/index.phtml">中金点评</a>；<a href="https://www.samr.gov.cn/fldes/tzgg/ftj/art/2026/art_cffe3e9d01cd496e9a4223f2bc88310e.html">市场监管总局决定</a>。数据与公式见focus_facts.csv、focus_forecasts.csv及focus_valuation.py。</p>'''
h=h.replace('<h3>评分为什么靠前？</h3>',section+'<h3>评分为什么靠前？</h3>')
# separate operational reproducibility from the frozen research narrative.
h=h.replace('<a href="#sources">来源</a>','<a href="#workflow">Skill复现</a><a href="#sources">来源</a>')
h=h.replace('八、资料索引','九、资料索引')
workflow='''<h2 id="workflow">八、Skill执行示范：证据输入、确定性计算与审计交付</h2><div class="card"><p>AI负责搜索、阅读、归纳、形成待验证假设；确定性Python负责数据审核、九因子计算、公开代理池筛选、历史底稿复核和公式重算。AI不会直接给出不可解释的数值，也不把旧文字当作最新观点。</p><div class="flow"><span>明确研究时点与分类</span> → <span>核验证据、更新底稿</span> → <span>选择对应股票池</span> → <span>复算与风险标记</span> → <span>人工审核研究报告</span></div><h3>一次命令复现本次成果</h3><pre style="white-space:pre-wrap">python -m pip install -r requirements.txt\npython scripts/run_skill.py --mode replay</pre><p>输出运行记录、输入文件SHA256、评价表及本报告；14项评分自动化测试通过，另有分众估值公式断言。固定快照的复现不依赖行情API。</p><h3>新数据更新入口</h3><pre style="white-space:pre-wrap">python scripts/run_skill.py --mode refresh --date 2026-12-18 --information-cutoff 2026-12-20 --evidence data/evidence.csv --fundamentals data/fundamentals.csv --quotes data/quotes.csv --out refresh_demo</pre><p>刷新模式验证证据日期与字段、接收人工/AI更新后的真实输入并重新评分，保留独立运行清单。不自动写一篇声称最新的报告；如日期变更须重新搜索、整理财报及行情，并人工审阅新的研究结论。提供已核实的中信成员文件时使用 --membership，可检查分类一致性和覆盖。程序无法验证供应商权限或名单的外部权威性。</p><p class="small">使用指引、证据模板、代码及真实输入都包含在交付ZIP包；本次没有使用在线模型API或自动交易。</p></div>'''
h=h.replace('<h2 id="sources">',workflow+'<h2 id="sources">')
p.write_text(h,encoding='utf-8')
