"""Skill runner: replay frozen evidence, or validate and recompute a new supplied snapshot.
Online document retrieval/extraction is performed by the invoking AI, not this Python program.
"""
from pathlib import Path
import argparse,json,hashlib,subprocess,sys
from datetime import date
import pandas as pd
from score import ROOT
SEG={'媒体','广告营销','文化娱乐','互联网媒体'}
def audit_evidence(path,asof):
    e=pd.read_csv(path,dtype=str)
    fields=['id','date','broker','report','segment','logic','risks','quant_proxy','source_url','source_type']
    if not set(fields)<=set(e.columns) or e[fields].isna().any().any() or any(e[c].str.strip().eq('').any() for c in fields):raise ValueError('Incomplete evidence')
    if not e.id.is_unique or not e.segment.isin(SEG).all():raise ValueError('Invalid ID or segment')
    d=pd.to_datetime(e.date,format='%Y-%m-%d',errors='raise')
    if (d>pd.Timestamp(asof)).any():raise ValueError('Evidence after information cutoff')
    if not e.source_url.str.startswith(('https://','http://')).all():raise ValueError('Missing URL')
    e['report_key']=e.broker.str.strip()+'|'+e.report.str.strip()+'|'+e.date
    return {'evidence_rows':len(e),'distinct_reports':e.report_key.nunique(),'covered_segments':sorted(e.segment.unique()),'latest_report':str(d.max().date()),'note':'检查字段、时点和去重，不代表Python已核实研报内容'}
def sha(path):return hashlib.sha256(Path(path).read_bytes()).hexdigest()
def step(script,args=()):
    r=subprocess.run([sys.executable,str(ROOT/'scripts'/script),*map(str,args)],cwd=ROOT,capture_output=True,text=True,encoding='utf-8')
    if r.returncode:raise RuntimeError(f'{script} failed:\n{r.stdout}\n{r.stderr}')
    return {'step':script,'status':'passed','stdout':r.stdout,'stderr':r.stderr}
def main():
    p=argparse.ArgumentParser();p.add_argument('--mode',choices=['replay','refresh'],default='replay')
    p.add_argument('--date',default='2026-12-18');p.add_argument('--information-cutoff',default='2026-12-20')
    p.add_argument('--evidence',type=Path);p.add_argument('--fundamentals',type=Path);p.add_argument('--quotes',type=Path);p.add_argument('--membership',type=Path)
    p.add_argument('--out',type=Path,default=ROOT/'refresh_output')
    a=p.parse_args();date.fromisoformat(a.date);date.fromisoformat(a.information_cutoff)
    if a.date>a.information_cutoff:raise ValueError('Market snapshot is after information cutoff')
    if a.mode=='replay':
        if a.date!='2026-12-18' or a.information_cutoff!='2026-12-20' or any([a.evidence,a.fundamentals,a.quotes,a.membership]):raise ValueError('Replay is frozen; use refresh for new inputs')
        out=ROOT/'output';out.mkdir(exist_ok=True)
        inputs=list(sorted((ROOT/'data').glob('*')))
        result=audit_evidence(ROOT/'data/evidence.csv',a.information_cutoff)
        log=[]
        for script in ['score.py','test_score.py','prior_evidence.py','public_screen.py','test_public_screen.py','focus_valuation.py','render_report.py','render_public.py','render_final.py','enhance_visual.py','rewrite_report.py','structure_answer.py']:
            log.append(step(script))
        scope='固定公开数据快照复现；不是在线检索或回测'
    else:
        if not all([a.evidence,a.fundamentals,a.quotes]):raise ValueError('Refresh requires all three input files')
        out=a.out.resolve()
        if out==ROOT/'output':raise ValueError('Use separate refresh output, do not overwrite frozen results')
        out.mkdir(parents=True,exist_ok=True)
        result=audit_evidence(a.evidence,a.information_cutoff)
        inputs=[a.evidence,a.fundamentals,a.quotes,ROOT/'data/weights.json']
        f=pd.read_csv(a.fundamentals,dtype={'code':str})
        if a.membership:
            m=pd.read_csv(a.membership,dtype=str)
            required=['code','segment','as_of','source_url']
            if m[required].isna().any().any() or not m.code.is_unique or not m.as_of.eq(a.date).all() or not m.segment.isin(SEG).all():raise ValueError('Invalid membership')
            if not m.source_url.str.startswith(('http://','https://')).all():raise ValueError('Membership provenance required')
            if not set(f.code)<=set(m.code):raise ValueError('Scored stocks outside supplied universe')
            z=f[['code','segment']].merge(m[['code','segment']],on='code',suffixes=('_data','_membership'),validate='one_to_one')
            if not z.segment_data.eq(z.segment_membership).all():raise ValueError('Membership segment mismatch')
            if 'disclosure_date' not in f or f.disclosure_date.isna().any() or not f.disclosure_date.le(a.date).all():raise ValueError('Financial release dates required in membership mode')
            m['scored_candidate']=m.code.isin(f.code)
            m['coverage_note']=m.scored_candidate.map({True:'included',False:'not supplied; eligibility reason must be reviewed'})
            m.to_csv(out/'membership_coverage.csv',index=False,encoding='utf-8-sig')
            inputs.append(a.membership)
            scope='用户提供分类文件的结构核验（未由Python外部认证）；完整性须人工确认'
        else:scope='未核实成分股；仅样本评分'
        log=[step('score.py',['--date',a.date,'--fundamentals',a.fundamentals.resolve(),'--quotes',a.quotes.resolve(),'--out',out])]
        # Copy reviewed evidence for reproducibility; not a stale narrative report.
        pd.read_csv(a.evidence).to_csv(out/'evidence_reviewed.csv',index=False,encoding='utf-8-sig')
    status={'mode':a.mode,'market_date':a.date,'information_cutoff':a.information_cutoff,'scope':scope,'evidence_audit':result,
      'inputs':[{'name':x.name,'sha256':sha(x)} for x in inputs],'steps':[{'step':v['step'],'status':v['status']} for v in log],
      'limitations':'刷新分支只输出评分与审核底稿；AI/研究者须重新写行业观点和单股报告，不会复制旧叙述。'}
    (out/'skill_run_manifest.json').write_text(json.dumps(status,ensure_ascii=False,indent=2),encoding='utf-8')
    (out/'skill_run_log.txt').write_text('\n\n'.join(f"=== {v['step']} ===\n{v['stdout']}\n{v['stderr']}" for v in log),encoding='utf-8')
    print(json.dumps(status,ensure_ascii=False,indent=2))
if __name__=='__main__':main()
