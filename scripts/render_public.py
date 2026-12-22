"""Add V3 public-universe analysis to the detailed offline report."""
from pathlib import Path
import pandas as pd
import json,html
from score import ROOT
from public_screen import MAP,F4,F6,KEY
p=ROOT/'report.html'
h=p.read_text()
h=h.replace('V2.0','V3.0').replace('11</strong>研报证据条目 / 4份报告','18</strong>研报证据条目 / 7份报告')
h=h.replace('12</strong>样本公司','12</strong>详细研究样本').replace('240</strong>行情记录','129</strong>公开申万名单')
h=h.replace('当前名单按业务临时映射（每组3家公司），尚非正式中信成分股全量。','12股详细模型按业务临时映射；另做129只公开申万传媒名单的宽覆盖筛选（122只可得分），两者均不是正式中信成分股全量。')
h=h.replace('<a href="#prior">历史因子证据</a>','<a href="#public">广覆盖评分</a><a href="#prior">历史因子证据</a>')
h=h.replace('近期研报四份见证据链链接','近期研报七份见证据链链接')
h=h.replace('五、历史因子证据与当前量价消融','六、历史因子证据与当前量价消融').replace('六、稳定性检验与当前限制','七、稳定性检验与当前限制').replace('七、资料索引','八、资料索引')
h=h.replace('股息率6.74%，不能仅凭分红判断低估','股息率6.74%（另一公开平台为4.26%，计算口径未统一），不能仅凭分红判断低估')
h=h.replace('6.74%</strong>第三方股息率','6.74% / 4.26%</strong>两平台股息率')
h=h.replace('当前12股是业务示例，正式中信成分需核对；暂未实现全行业覆盖。','12股是业务示例；129只申万传媒公开名单是独立代理池，正式中信成分仍需核对。')
h=h.replace('本地评分引擎通过9项自动化测试','本地详细评分引擎9项、广覆盖筛选5项自动化测试均通过')
# Add present research triangulation into the industry section.
h=h.replace('<h3>市场观察：样本而非行业指数</h3>','''<h3>交叉验证：研报观点需要与基本面兑现区分</h3><p>中信证券11月10日的三季报综述给出的Q3行业营收同比增幅为4.25%、毛利润同比6.64%，利润表现仍有分化；国盛证券11月12日以申万传媒131家公司统计的Q3营收同比为2.2%，其中游戏收入同比增长15.5%、出版收入同比下降1.0%而扣非归母增长19.6%。两份研究口径不同，不能拼接为一套行业数据，但共同提供了“增长与利润分化”的线索。长江证券11月13日则指出7—8月户外视频广告承压而楼宇液晶媒体相对坚挺，为分众的广告媒介差异提供观察方向。故评分强调业务兑现与利润质量，而非单凭AI题材归类。</p><h3>市场观察：12只详细样本而非行业指数</h3>''')
a=pd.read_csv(ROOT/'output/public_rankings4.csv');b=pd.read_csv(ROOT/'output/public_rankings6.csv')
g=pd.read_csv(ROOT/'output/public_group_summary.csv')
c=pd.read_csv(ROOT/'output/public_coverage.csv')
cfg=json.loads((ROOT/'data/weights.json').read_text())
s=json.loads((ROOT/'output/public_screen_summary.json').read_text())
def table(x):return x.to_html(index=False,escape=True,border=0,classes='data')
g=g[['proxy_segment','total','eligible4','eligible6','median_return5','median_growth','median_profit_yoy','median_roe']].round(2)
g.columns=['经营逻辑代理组','名单数','四因子得分','六因子得分','5日涨幅中位数%','营收同比中位数%','净利同比中位数%','ROE中位数%']
top=a[['name','proxy_segment','rank_A','rank_B','score_B','risk_flag']].head(10).round(2);top.columns=['股票','代理组','等权名次','差异权重名次','差异分数','风险提示']
names={'growth':'营收同比','profit_yoy':'归母净利同比','roe':'ROE','reversal':'5日反转','value':'盈利收益率','dividend':'股息率'}
weights=pd.DataFrame([{'代理组':seg,**{names[k]:f'{ws[KEY[k]]/sum(ws[KEY[j]] for j in F4):.1%}' for k in F4}} for seg,ws in cfg['weights_B'].items()])
comp=pd.read_csv(ROOT/'output/public_same_pool_comparison.csv')
focus=a.loc[a.code.eq('002027.SZ')].iloc[0]
focus6=b.loc[b.code.eq('002027.SZ')].iloc[0]
bridge='<ul>'+''.join(f'<li>{sw} → {seg}</li>' for sw,seg in MAP.items())+'</ul>'
# full 129 coverage table: display both distinct model universes without pretending excluded stocks rank.
full=c.merge(b[['code','score_B','rank_B']].rename(columns={'score_B':'score6','rank_B':'rank6'}),on='code',how='left')
full=full.sort_values(['rank_B','code'],na_position='last')
def cell(v):
    return '—' if pd.isna(v) or v=='' else html.escape(str(v))
def num(v):
    return '—' if pd.isna(v) else f'{v:.2f}'
def rk(v):
    return '—' if pd.isna(v) else str(int(v))
lines=[]
for r in full.itertuples():
    lines.append(f'<tr data-group="{cell(r.proxy_segment)}"><td>{cell(r.code)}</td><td>{cell(r.name)}</td><td>{cell(r.sw2)}</td><td>{cell(r.proxy_segment)}</td><td>{rk(r.rank_B)}</td><td>{num(r.score_B)}</td><td>{rk(r.rank6)}</td><td>{num(r.score6)}</td><td>{cell(r.reason4) if pd.notna(r.reason4) else cell(r.reason6)}</td><td>{cell(r.risk_flag)}</td></tr>')
tr=''.join(lines)
section=f'''<h2 id="public">五、公开数据广覆盖筛选：129只名单，122只四因子可评分</h2><div class="card">
<p class="warn"><b>股票池口径：</b>截至2026-12-18，从公开申万传媒一级及其六个二级行业页面采集129只唯一股票，六个二级名单合计与一级一致。用中信四个二级方向作为经营逻辑映射框架，<b>绝不将该名单标为正式中信成分股</b>。申万二级与中信不必一一对应；例如新媒股份在申万电视广播组，本宽覆盖代理归“媒体”，原12股详细研究按主营网络视频服务暂归“互联网媒体”。正式成分须用有日期的中信授权名单替换。</p>
<h3>从六个申万二级板块映射到四类研究逻辑</h3>{bridge}
<div class="scroll">{table(g)}</div><p class="small">上表中位数均按129只原名单当日非缺失值统计（含ST），不代表申万或中信指数加权收益。四因子筛选剔除6只ST/*ST及1只ROE缺失股；保留全部排除记录。股息率缺失56只，PE(TTM)缺失63只，不能凭空填0或把缺失值当低估。</p>
<h3>广覆盖评分与原九因子模型分层</h3><p>广覆盖模型A4/B4使用营收同比、归母净利润同比（代理扣非增速）、ROE（代理扣非ROE）和5日反转。A4等权，B4只继承原行业权重的这四个对应项并归一化，如下。由于公开宽表未覆盖现金流、扣非、低波动等，A4/B4与12股九因子得分不直接比较。</p><div class="scroll">{table(weights)}</div>
<p>另在59只PE(TTM)与股息率都有效的股票上增加盈利收益率与股息率，计算A6/B6；六因子并非优于四因子，同池重新计算B4后与B6名次相关系数为<b>{s['same_pool_B4_B6_rank_corr']:.3f}</b>，说明估值、分红维度可明显影响研究排序。该59股有完整数据选择偏差，不能替代122股广覆盖。A4/B4在122股同池排名相关为<b>{s['A4_B4_rank_corr']:.3f}</b>。</p>
<h3>122股B4模型示例：前十研究优先级</h3><div class="scroll">{table(top)}</div>
<p class="accent"><b>排序不是结论：</b>巨人网络、世纪华通、恺英网络位列本公开代理模型前三，均为游戏方向，提示产品周期与实际经营增长的重要性。但富春股份PE和股息率缺失、百纳千成ROE为负仍获靠前排名，表明利润同比受基数影响、四因子覆盖无法替代单股基本面核验；已设置风险标志，不把排名转换为交易指令。</p>
<h3>交叉验证：分众传媒为何从详细模型第2变为广覆盖第{int(focus.rank_B)}？</h3><p>分众传媒在122股B4中第{int(focus.rank_B)}、广告营销代理组第{int(focus.group_rank_B)}；加入估值股息的59股B6中第{int(focus6.rank_B)}。这不是同池得分变化，主要因为股票池和因子集合变化。两平台对12只详细样本收盘价及营收同比的核对全部一致，但分众股息率分别为6.74%与4.26%（差2.48个百分点）。单独替换12股模型的股息率数据并保持其他不变，名次相关为{s['dividend_rank_corr']:.3f}，最大变化{s['dividend_max_rank_change']}名，分众仍为第2。股息率定义待用公告与除权时点复核；该差异不应被当作确定收益。</p>
<h3>全量公开名单及评分检索</h3><p class="small">四因子、六因子分别在122/59只股票内计算；未纳入以“—”表示，不补分。原始与贡献数据均在ZIP内CSV。</p>
<div style="display:flex;gap:12px;flex-wrap:wrap;margin:12px 0"><input id="query" placeholder="输入股票名称或代码" aria-label="搜索股票" style="padding:9px;border:1px solid #b6c9d9;border-radius:7px"><select id="grp" aria-label="筛选代理组" style="padding:9px;border:1px solid #b6c9d9;border-radius:7px"><option value="">所有代理组</option><option>媒体</option><option>广告营销</option><option>文化娱乐</option><option>互联网媒体</option></select><span id="count" aria-live="polite">129只</span></div>
<div class="scroll" style="max-height:480px"><table id="allstocks"><thead style="position:sticky;top:0"><tr><th>代码</th><th>名称</th><th>申万二级</th><th>代理组</th><th>B4名次</th><th>B4分数</th><th>B6名次</th><th>B6分数</th><th>排除/缺失原因</th><th>风险提示</th></tr></thead><tbody>{tr}</tbody></table></div>
<script>const input=document.getElementById('query'),group=document.getElementById('grp'),list=Array.from(document.querySelectorAll('#allstocks tbody tr'));function filterStocks(){{let n=0;for(const tr of list){{let ok=(!group.value||tr.dataset.group===group.value)&&tr.textContent.toLowerCase().includes(input.value.trim().toLowerCase());tr.hidden=!ok;if(ok)n++;}}document.getElementById('count').textContent=n+'只';}}input.addEventListener('input',filterStocks);group.addEventListener('change',filterStocks);</script>
<p class="small">来源：公开第三方乐咕乐股申万传媒及六个二级成分股页面，盘后2026-12-18；可从 <a href="https://www.legulegu.com/stockdata/sw-industry-2021?industryCode=801760.SI">申万传媒行业页</a>进入六个二级列表。原始字段及逐行链接保留在data/public_sw_snapshot.csv。原12股财务来自另一公开平台，分别计算，不混用口径。</p></div>'''
h=h.replace('<h2 id="prior">',section+'<h2 id="prior">')
p.write_text(h)
