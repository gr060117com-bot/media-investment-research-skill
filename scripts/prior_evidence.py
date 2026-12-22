"""Audit prior CSI1000 factor output and calculate a current media score ablation.
No historical CITICS media or fresh portfolio backtest is inferred from these prior results.
"""
import json
from pathlib import Path
import pandas as pd
import numpy as np
from score import ROOT,load_weights,raw_factors,score

def main():
    raw=pd.read_csv(ROOT/'data/prior_rank_ic_by_date.csv')
    old=pd.read_csv(ROOT/'data/prior_rank_ic_summary.csv')
    prior_q=pd.read_csv(ROOT/'data/prior_quintile_summary.csv')
    coverage=pd.read_csv(ROOT/'data/prior_label_coverage.csv')
    assert not raw.duplicated(['period','factor','date']).any()
    assert (raw.entry_date>raw.date).all()
    assert (raw.label_end>=raw.entry_date).all()
    assert raw.signed_rank_ic.dropna().between(-1,1).all()
    assert (coverage.valid_future<=coverage.candidates).all()
    assert not coverage.duplicated(['date','period']).any()
    source=raw.merge(coverage[['date','period','valid_future','entry_date','label_end']],on=['date','period','entry_date','label_end'],validate='many_to_one')
    assert len(source)==len(raw) and (source.n==source.valid_future).all()
    rebuilt=raw.groupby(['period','factor'],as_index=False).agg(windows=('signed_rank_ic','size'),mean_rank_ic=('signed_rank_ic','mean'),std_rank_ic=('signed_rank_ic','std'),positive_ic_share=('signed_rank_ic',lambda v:(v>0).mean()),mean_n=('n','mean'),start=('date','min'),end=('date','max'),label_end=('label_end','max'))
    rebuilt['valid_ic_windows']=raw.groupby(['period','factor']).signed_rank_ic.count().to_numpy()
    rebuilt['undefined_ic_windows']=rebuilt.windows-rebuilt.valid_ic_windows
    rebuilt['icir']=rebuilt.mean_rank_ic/rebuilt.std_rank_ic
    merged=rebuilt.merge(old,on=['period','factor'],suffixes=('','_source'),validate='one_to_one')
    for c in ['windows','mean_rank_ic','std_rank_ic','icir','positive_ic_share','mean_n']:
        assert np.allclose(merged[c],merged[c+'_source'],atol=1e-9),c
    top=prior_q.loc[prior_q.quintile.eq(5),['period','factor','windows','mean_gross_week_return']].rename(columns={'windows':'complete_quintile_windows','mean_gross_week_return':'top_quintile_gross_return'})
    bottom=prior_q.loc[prior_q.quintile.eq(1),['period','factor','windows','mean_gross_week_return']].rename(columns={'windows':'bottom_windows','mean_gross_week_return':'bottom_quintile_gross_return'})
    top_bottom=top.merge(bottom,on=['period','factor'],validate='one_to_one')
    assert (top_bottom.complete_quintile_windows==top_bottom.bottom_windows).all()
    top_bottom['top_bottom_return_diff']=top_bottom.top_quintile_gross_return-top_bottom.bottom_quintile_gross_return
    result=rebuilt.merge(top_bottom.drop(columns='bottom_windows'),on=['period','factor'],validate='one_to_one')
    result['scope']='历史中证1000（旧项目逐期IC复核；分层为旧项目聚合底稿，不是本次传媒回测）'
    result.to_csv(ROOT/'output/prior_factor_audit.csv',index=False,encoding='utf-8-sig',float_format='%.10f')
    # Ablation uses same date and same factor percentiles: B0 excludes prior two price-derived factors.
    cfg,cols=load_weights(ROOT/'data/weights.json')
    f=pd.read_csv(ROOT/'data/fundamentals.csv');q=pd.read_csv(ROOT/'data/quotes.csv')
    r=raw_factors(f,q,'2026-12-18');base=score(r,cfg,cols)
    w={s:ws.copy() for s,ws in cfg['weights_B'].items()}
    for ws in w.values():
        ws['reversal']=0.;ws['lowvol']=0.
        den=sum(ws.values())
        for k in ws:ws[k]/=den
    reduced=score(r,{**cfg,'weights_B':w},cols)
    a=base[['code','name','segment','score_B','rank_B','contrib_reversal','contrib_lowvol']].merge(reduced[['code','score_B','rank_B']],on='code',suffixes=('','_B0'),validate='one_to_one')
    a=a.rename(columns={'score_B_B0':'score_B0','rank_B_B0':'rank_B0'})
    a['rank_change_B0_minus_B']=a.rank_B0-a.rank_B
    a['tech_contribution_points']=a.contrib_reversal+a.contrib_lowvol
    a.to_csv(ROOT/'output/market_factor_ablation.csv',index=False,encoding='utf-8-sig',float_format='%.6f')
    summary={'prior_ic_rows':len(raw),'prior_signal_windows':raw.date.nunique(),'prior_aggregate_match':True,'scope':'旧中证1000因子输出复核；不可视作本次传媒历史验证',
             'current_ablation_rank_correlation':float(a.rank_B.corr(a.rank_B0)), 'max_abs_rank_change':int(a.rank_change_B0_minus_B.abs().max()),
             'full_citics_backtest':'not run: missing dated membership, original label-level data and point-in-time fundamentals'}
    (ROOT/'output/v2_validation_summary.json').write_text(json.dumps(summary,ensure_ascii=False,indent=2),encoding='utf-8')
    print(result[['period','factor','windows','mean_rank_ic','icir','complete_quintile_windows','top_bottom_return_diff']].to_string(index=False))
    print(a[['name','rank_B','rank_B0','rank_change_B0_minus_B']].to_string(index=False))
    print(json.dumps(summary,ensure_ascii=False,indent=2))
if __name__=='__main__':main()
