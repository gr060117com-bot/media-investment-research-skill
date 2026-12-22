"""Offline visual enhancement. Original report text and tables remain intact."""
import json,html
from pathlib import Path
import pandas as pd
from score import ROOT

def records(x):
    return json.loads(x.to_json(orient='records',force_ascii=False))
s=pd.read_csv(ROOT/'output/score_details.csv')
ab=pd.read_csv(ROOT/'output/market_factor_ablation.csv')
rank=s[['code','name','segment','score_A','rank_A','score_B','rank_B']].merge(ab[['code','score_B0','rank_B0']],on='code',validate='one_to_one')
coverage=pd.read_csv(ROOT/'output/public_coverage.csv')
groups=pd.read_csv(ROOT/'output/public_group_summary.csv')
quotes=pd.read_csv(ROOT/'data/quotes.csv')
q=quotes[quotes.code.eq('002027.SZ')][['date','close']].sort_values('date')
prior=pd.read_csv(ROOT/'data/prior_rank_ic_by_date.csv')[['date','period','factor','signed_rank_ic']].sort_values('date')
val=pd.read_csv(ROOT/'output/focus_valuation_bridge.csv')
data={'rank':records(rank),'coverage':records(coverage[['code','name','proxy_segment','reason4','reason6','rank_B']]),'groups':records(groups),'price':records(q),'prior':records(prior),'valuation':records(val[val.year.eq(2027)][['broker','pe_existing','pe_pro_forma_fixed_np']])}
d=json.dumps(data,ensure_ascii=False,separators=(',',':')).replace('</','<\\/')
p=ROOT/'report.html'
h=p.read_text(encoding='utf-8')
if 'id="enhanced-charts"' in h:raise ValueError('Run on unenhanced report; use replay first')
css=(ROOT/'scripts/visual.css').read_text()+'\n'+(ROOT/'scripts/motion.css').read_text()
js=(ROOT/'scripts/visual.js').read_text()+'\n'+(ROOT/'scripts/motion.js').read_text()
h=h.replace('</head>','<style>'+css+'</style></head>')
# Add executive indicator to existing summary card without changing original report.
header='<div class="hero-meta"><span class="hero-tag">MEDIA RESEARCH</span><span>量化研究 × AI Skill</span></div>'
h=h.replace('<header><div class="meta">','<header>'+header+'<div class="meta">',1)
def before(ident,content):
    global h
    # insert inside following card, directly after opening tag
    k=h.index('<h2 id="'+ident+'">')
    j=h.index('<div class="card">',k)+len('<div class="card">')
    h=h[:j]+content+h[j:]
before('results','''<section class="viz-panel" id="rank-panel"><div class="viz-head"><div><h3>同一股票池，三种评分视角</h3><p>12只样本 · 以模型实际名次为序，切换模型观察排序变化</p></div><button class="action" id="racePlay" type="button">▶ 播放模型对照</button></div>
<div class="controls" id="rankModes" role="group" aria-label="选择评分模型"><button data-mode="A" type="button">A 等权</button><button data-mode="B" type="button" class="active">B 差异权重</button><button data-mode="B0" type="button">B0 剥离量价</button></div><div class="viz-notice" id="rankNote" aria-live="polite"></div><div class="race-axis"><span>排名 / 股票</span><div class="axis-ticks"><span>0</span><span>25</span><span>50</span><span>75</span><span>100</span></div><span>分数</span></div><div id="raceRows" aria-label="股票模型评分动态排行"></div><div class="viz-legend group-legend"></div><p class="viz-foot">切换演示的是同一截止日的不同模型，并非时间序列，也不代表未来收益。</p></section>''')
before('public','''<section class="viz-panel"><div class="viz-head"><div><h3>129只公开股票：数据覆盖一目了然</h3><p>每个点代表一只股票，按经营逻辑代理组排列</p></div><div class="controls" id="coverageModes" role="group" aria-label="选择覆盖模型"><button data-cover="4" type="button" class="active">四因子</button><button data-cover="6" type="button">六因子</button></div></div>
<div class="cover-summary"><strong id="coverNumber">122</strong><span>/ 129 只可评分</span><div id="coverRatio" aria-live="polite">94.6%</div></div><div id="unitGroups"></div><div id="unitDetail" class="viz-notice" aria-live="polite">悬停或点击任意股票点查看名称及筛选状态。</div><div class="viz-legend"><span><i class="legend-dot filled"></i>字段齐全，可评分</span><span><i class="legend-dot empty"></i>排除或字段缺失</span></div><p class="viz-foot">申万传媒公开名单，非中信全量；六因子仅对具备完整字段的子样本评分。</p></section>''')
before('prior','''<section class="viz-panel"><div class="viz-head"><div><h3>逐期 RankIC｜历史因子证据</h3><p>既往中证1000项目 · 实际信号日 · 非本次传媒回测</p></div><button class="action" id="icPlay" type="button">▶ 描线回放</button></div><div class="controls" id="icModes" role="group" aria-label="选择历史因子"><button type="button" data-factor="reversal" class="active">反转</button><button type="button" data-factor="low_vol">低波动</button></div><div class="canvas-wrap"><canvas id="icCanvas" role="img" aria-label="历史逐期RankIC折线图"></canvas><div class="chart-tip" id="icTip" hidden></div></div><div class="scrubber"><span id="icDate"></span><input id="icRange" aria-label="历史日期进度" type="range" min="0" value="97" max="97"><span id="icValue"></span></div><p class="viz-foot">虚线为0；浅蓝、浅金背景区分原项目验证期与开发期。无定义IC保留断点。支持切换因子、回放和拖动日期。</p></section>''')
# place valuation chart near relevant discussion, before its table
key='<h3>两家机构盈利预测差异及并购摊薄检验（均以12月18日价格重算）</h3>'
v='''<section class="viz-panel"><div class="viz-head"><div><h3>2027E PE｜股本情景对照</h3><p>两家机构盈利假设，使用同一收盘价；增发情景固定利润</p></div></div><div id="valuationBars"></div><div class="viz-legend"><span><i class="legend-dot filled"></i>原股本</span><span><i class="legend-dot gold"></i>拟增发、净利不变</span></div><p class="viz-foot">条件测算，不是实际并购后预测，也不是目标价。</p></section>'''
assert key in h
h=h.replace(key,key+v,1)
# Add current price line below existing top metrics, before narrative.
key='<h3>商业模式与关键判断</h3>'
price='''<section class="viz-panel"><div class="viz-head"><div><h3>分众传媒｜20个交易日收盘价</h3><p>公开日行情快照 · 截止 2026-12-18</p></div><button class="action" id="pricePlay" type="button">▶ 描线回放</button></div><div class="canvas-wrap"><canvas id="priceCanvas" role="img" aria-label="分众传媒20个交易日收盘价格折线"></canvas><div class="chart-tip" id="priceTip" hidden></div></div><div class="scrubber"><span id="priceDate"></span><input id="priceRange" aria-label="收盘价日期进度" type="range" min="0" max="19" value="19"><span id="priceValue"></span></div><p class="viz-foot">原始公开收盘价；仅供观察样本期行情，不以这段走势推断未来表现。</p></section>'''
assert key in h;h=h.replace(key,price+key,1)
h=h.replace('</body>','<script type="application/json" id="enhanced-charts">'+d+'</script><script>'+js+'</script></body>')
p.write_text(h,encoding='utf-8')
print('Enhanced visual report:',p)
