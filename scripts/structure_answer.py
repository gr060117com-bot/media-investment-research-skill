"""Arrange the frozen deliverable in the original interview-question order."""
from pathlib import Path
from html import escape
import re
root=Path(__file__).resolve().parents[1]
p=root/'report.html'
s=p.read_text()
head,rest=s.split('</head>',1)
body,suffix=rest.split('<script type="application/json"',1)
# Move intact sections; preserve all tables and interactive element IDs.
matches=list(re.finditer(r'<h2 id="([^"]+)">.*?</h2>',body))
ids=[m[1] for m in matches]
assert ids==['industry','method','stock','results','public','prior','limits','workflow','sources']
end=body.index('</main>')
intro=body[:matches[0].start()]
sections={m[1]:body[m.start():matches[i+1].start() if i+1<len(matches) else end] for i,m in enumerate(matches)}
tail=body[end:]
def title(key,new,minor=False):
    sections[key]=re.sub(r'<h2 id="'+key+r'">.*?</h2>',f'<h2 id="{key}"'+(' class="subsection-title"' if minor else '')+'>'+new+'</h2>',sections[key],count=1)
title('workflow','核心 Skill：传媒行业智能投研')
title('industry','a. 收集传媒行业研报及二级行业投资逻辑')
title('stock','b. 分众传媒（002027.SZ）投资分析报告')
title('method','c. 结合市场分析，对传媒行业个股评分')
title('results','c.1 详细评分结果：12家公司',True)
title('public','c.2 扩大样本：129只申万传媒公开名单',True)
title('prior','c.3 结合此前量化项目检验历史因子',True)
title('limits','c.4 评分稳定性与研究局限',True)
title('sources','附录：资料及数据来源')
nav='<nav><a href="#workflow">核心 Skill</a><a href="#industry">a. 行业研报与投资逻辑</a><a href="#stock">b. 个股投资分析</a><a href="#method">c. 个股评分</a><a href="#public">广覆盖结果</a><a href="#prior">模型验证</a><a href="#sources">资料来源</a></nav>'
intro=re.sub(r'<nav>.*?</nav>',nav,intro,count=1,flags=re.S)
intro=intro.replace('传媒行业投资研究与个股评分系统','传媒行业智能投研 Skill 与研究成果',1)
intro=intro.replace('依据近期券商研报，梳理四类传媒公司的盈利驱动因素，并用公开财务和行情数据检验不同评分权重对个股排序的影响。报告以分众传媒为个股研究案例。','围绕面试题目，构建一套可复现的传媒行业投研 Skill，并用它完成行业研报分析、分众传媒个股研究和行业个股评分。',1)
# Replace redundant opening explanation with question-to-output map. Keep data scope.
a=intro.index('<h3>主要发现</h3>');b=intro.index('<p class="warn"><b>数据范围：</b>',a)
intro=intro[:a]+'''<div class="answer-map">
<a href="#workflow"><span>核心 Skill</span><strong>传媒行业智能投研</strong><p>研究流程、输入输出、执行规则及完整技能文件。</p></a>
<a href="#industry"><span>题目 a</span><strong>二级行业投资逻辑</strong><p>7份研报、18条证据，覆盖中信传媒四个二级行业。</p></a>
<a href="#stock"><span>题目 b</span><strong>分众传媒投资分析</strong><p>基本面、竞争优势、盈利预测、估值及风险。</p></a>
<a href="#method"><span>题目 c</span><strong>传媒个股评分</strong><p>12股九因子评分，122股公开名单四因子评分及验证。</p></a>
</div>'''+intro[b:]
# Show actual project skill, not four invented independent agents. Render source text as an audit appendix.
actual=escape((root/'skills/SKILL.md').read_text())
skill='''<div class="skill-id"><div><div class="skill-name">传媒行业智能投研 Skill</div><code>citics-media-research</code></div><span>项目级 Skill · 配合 Python 评分程序</span></div>
<p>这套 Skill 的目的是把券商研报中的行业观点转成可检查的投资逻辑和评分指标，完成行业研究、单股报告及横截面个股评分。AI负责检索、归纳和提出研究假设；Python按冻结权重计算分数，研究人员审核数据与结论。</p>
<div class="skill-io"><div><h3>需要输入什么</h3><p>研究日期、行业分类与成分股、研报及出处、财务数据、交易行情。历史收益验证另需历史时点数据。</p></div><div><h3>会输出什么</h3><p>二级行业投资逻辑、个股投资分析、因子定义及权重、排名和因子贡献、风险与数据缺失清单、运行日志。</p></div></div>
<h3>Skill 的四个子流程</h3>
<div class="skill-steps">
<article><span class="step-no">1</span><h4>研报检索与证据整理</h4><p>按中信四个二级行业检索近期多家券商材料；记录机构、日期、逻辑、风险和来源，去除重复转载。</p><div class="skill-result"><a href="#industry">对应 a：研报与投资逻辑</a><code>data/evidence.csv</code></div></article>
<article><span class="step-no">2</span><h4>投资逻辑与指标设计</h4><p>将行业逻辑对应到可量化指标，确定方向与权重；无法量化的指标保留至跟踪清单。</p><div class="skill-result"><a href="#method">对应 c：指标与权重</a><code>data/weights.json</code></div></article>
<article><span class="step-no">3</span><h4>个股投资研究</h4><p>核对公司公告及行情，分析主营业务、现金流、估值和经营风险，解释定性判断与评分是否一致。</p><div class="skill-result"><a href="#stock">对应 b：分众传媒分析</a><code>scripts/focus_valuation.py</code></div></article>
<article><span class="step-no">4</span><h4>评分与结果检验</h4><p>计算因子分位和加权贡献，比较等权与行业权重，检查敏感性、数据缺失及历史验证的限制。</p><div class="skill-result"><a href="#results">对应 c：个股评分结果</a><code>scripts/score.py</code></div></article>
</div>
<div class="skill-fallback"><b>数据不全时如何处理：</b>没有正式中信名单时，独立使用申万公开名单进行扩大样本筛选，不将其冒充中信成分股；模型缺少财务字段时采用独立的四因子或六因子方案。</div>
<details class="skill-source"><summary>查看完整 Skill 指令文件（skills/SKILL.md）</summary><pre>'''+actual+'''</pre></details>
'''
sections['workflow']=sections['workflow'].replace('<div class="card">','<div class="card">'+skill,1)
# Existing workflow section retains commands. Avoid repeated introductory paragraph.
sections['workflow']=sections['workflow'].replace('<p>研究流程分两部分：AI搜集与整理研报，帮助研究者确定需要关注的指标及行业权重；Python检查输入数据，计算九因子与公开名单评分，复核历史因子结果和分众估值公式。研究人员可以随时查看证据及计算过程，并在新财报或新研报发布后更新输入。</p>','')
def lead(key,txt):
    sections[key]=sections[key].replace('<div class="card">','<div class="card"><div class="answer-lead">'+txt+'</div>',1)
lead('industry','<b>本题结论：</b>媒体行业重点关注现金流与分红，广告营销关注预算恢复与利润质量，文化娱乐关注新品周期与增长，互联网媒体关注内容成本、用户留存及变现。以下逐项说明研报依据及风险。')
lead('stock','<b>研究结论：</b>分众传媒的现金流和资本回报在详细样本中表现较好，但2026年前三季度扣非净利润同比下滑10.41%。下文结合财报、广告需求、并购及估值说明这一判断。')
lead('method','<b>评分结论：</b>九因子行业加权模型中，恺英网络、分众传媒、新媒股份分别位列12只详细样本前三；申万公开名单中，122只股票满足四因子评分条件，前三为巨人网络、世纪华通和恺英网络。两批样本的因子和覆盖范围不同，分数不可直接比较。<div class="c-jumps"><a href="#method">评分规则</a><a href="#results">12股详细结果</a><a href="#public">122股广覆盖结果</a><a href="#prior">验证与局限</a></div>')
order=['workflow','industry','stock','method','results','public','prior','limits','sources']
body=intro+''.join(sections[i] for i in order)+tail
body=body.replace('B0的计算方法见第六节。','B0的计算方法见 c.3。').replace('七份行业研报见第一节的研报观点及出处。','七份行业研报见题目 a 的研报观点及出处。')
css='''
.answer-map{display:grid;grid-template-columns:repeat(4,minmax(0,1fr));gap:12px;margin:18px 0 22px}
.answer-map a{display:block;color:#183d55;background:#f7fafc;padding:15px;border-radius:11px;border:1px solid #dbe8ed;text-decoration:none;transition:transform .15s ease-out,box-shadow .15s ease-out,border-color .15s ease-out}
.answer-map a:hover{transform:translateY(-2px);box-shadow:0 5px 18px #113c541a;border-color:#90b7c5}
.answer-map a>span{display:block;color:#147b86;font-size:12px;font-weight:700;margin-bottom:6px}
.answer-map strong{display:block;font-size:17px;line-height:1.45}
.answer-map p{font-size:12px;line-height:1.65;margin:8px 0 0;color:#607182}
.skill-id{display:flex;justify-content:space-between;align-items:center;gap:12px;flex-wrap:wrap;background:#eef5f8;border:1px solid #dbe7ee;border-radius:12px;padding:18px 20px}
.skill-name{font-size:22px;font-weight:700;color:#163b52;margin-bottom:6px}.skill-id>span{font-size:13px;color:#587386}
.skill-id code,.skill-result code{font-size:12px;overflow-wrap:anywhere;color:#16707a}
.skill-io,.skill-steps{display:grid;grid-template-columns:1fr 1fr;gap:12px;margin:15px 0}
.skill-io>div,.skill-steps article{border:1px solid #dce8ed;padding:16px 18px;border-radius:12px;background:#fafcfd}
.skill-io h3,.skill-steps h4{margin:0 0 8px;color:#214962;font-size:16px}
.skill-io p,.skill-steps p{margin:0;font-size:14px;line-height:1.78}
.step-no{font-size:13px;display:inline-grid;place-items:center;width:27px;height:27px;border-radius:7px;color:#155b6a;background:#e2eff2;font-weight:700;margin-bottom:9px}
.skill-result{display:flex;flex-direction:column;gap:5px;margin-top:13px;border-top:1px solid #e0e9ee;padding-top:9px;font-size:13px}
.skill-result a,.c-jumps a{color:#137684;font-weight:600;text-decoration:underline;text-underline-offset:3px}
.skill-fallback,.answer-lead{padding:14px 17px;background:#edf5f7;border-left:3px solid #1b8492;border-radius:7px;margin:8px 0 20px;font-size:14px;line-height:1.85;color:#25465a}
.skill-source{border:1px solid #d6e4e9;border-radius:9px;padding:12px 15px;margin:16px 0}
.skill-source summary{color:#175c72;cursor:pointer;font-size:14px;font-weight:650}.skill-source pre{white-space:pre-wrap;overflow-wrap:anywhere;font-size:12px;max-height:680px;overflow:auto;line-height:1.75}
.c-jumps{display:flex;flex-wrap:wrap;gap:16px;font-size:13px;margin-top:8px}
main>h2.subsection-title{font-size:clamp(17px,2vw,21px);border-left-width:3px;color:#34596d;margin-top:32px}
@media(max-width:900px){.answer-map{grid-template-columns:repeat(2,minmax(0,1fr))}}
@media(max-width:600px){.skill-io,.skill-steps{grid-template-columns:1fr}.answer-map strong{font-size:15px}.answer-map a{padding:12px}}
'''
head=head.replace('<title>传媒行业投资研究与个股评分系统</title>','<title>传媒行业智能投研 Skill 与研究成果</title>')+'<style>'+css+'</style>'
new=head+'</head>'+body+'<script type="application/json"'+suffix
assert sorted(re.findall(r'<table\b.*?</table>',new,re.S))==sorted(re.findall(r'<table\b.*?</table>',s,re.S))
assert re.findall(r'<script type="application/json" id="enhanced-charts">.*?</script>',new,re.S)==re.findall(r'<script type="application/json" id="enhanced-charts">.*?</script>',s,re.S)
assert set(re.findall(r'href="https?[^"]+"',new))==set(re.findall(r'href="https?[^"]+"',s))
p.write_text(new)
print('Question order and actual Skill presented; all tables, chart data and web source links preserved.')
