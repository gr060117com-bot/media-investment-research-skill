"""Public broad-universe screening: SW constituents only; not CITICS membership."""
from pathlib import Path
import json
import numpy as np
import pandas as pd
from score import ROOT,percentile,load_weights,raw_factors,score
ASOF='2026-12-18'
MAP={'出版':'媒体','电视广播Ⅱ':'媒体','广告营销':'广告营销','影视院线':'文化娱乐','游戏Ⅱ':'文化娱乐','数字媒体':'互联网媒体'}
N={'出版':29,'电视广播Ⅱ':13,'广告营销':28,'影视院线':19,'游戏Ⅱ':26,'数字媒体':14}
F4=['growth','profit_yoy','roe','reversal']
F6=F4+['value','dividend']
# Explicit hypothesis: projected original weights for proxies, renormalized per group.
# Net profit growth replaces core profit growth; reported ROE replaces core ROE.
KEY={'growth':'growth','profit_yoy':'core_growth','roe':'quality','reversal':'reversal','value':'value','dividend':'dividend'}
def load_snapshot(path):
    x=pd.read_csv(path,dtype={'code':str})
    if x.code.duplicated().any() or len(x)!=129 or x.groupby('sw2').size().to_dict()!=N:raise ValueError('Unexpected universe or duplicate')
    primary=pd.read_csv(ROOT/'data/public_sw_l1_codes.csv',dtype={'code':str})
    if primary.code.duplicated().any() or not primary.as_of.eq(ASOF).all() or set(primary.code)!=set(x.code):raise ValueError('L1/L2 universe mismatch')
    if not x.code.str.fullmatch(r'\d{6}\.(SH|SZ|BJ)').all():raise ValueError('Invalid stock code')
    if not x.as_of.eq(ASOF).all() or not x.report_date.eq('2026-09-30').all() or not x.in_date.le(ASOF).all():raise ValueError('Wrong as-of date')
    for c in ['close','pe_static','pe_ttm','pb','roe','dividend','market_cap_100m','return1','return5','return_ytd','profit_yoy','growth','profit_yoy_q2','growth_q2']:
        s=x[c].astype(str).str.replace('%','',regex=False).str.replace(',','',regex=False).replace({'—':np.nan,'-':np.nan,'nan':np.nan})
        x[c]=pd.to_numeric(s,errors='raise')
    x['proxy_segment']=x.sw2.map(MAP)
    x['classification_status']='申万二级公开名单；映射仅为中信四组经营逻辑代理，非中信成分'
    x['reversal']=-x.return5
    x['value']=100/x.pe_ttm.where(x.pe_ttm>0)
    x['is_st']=x.name.str.replace(' ','',regex=False).str.upper().str.startswith(('ST','*ST'))
    x['risk_flag']=np.select([(x.profit_yoy>0)&(x.roe<0),x.roe<0,x.pe_ttm.isna()],['利润同比为正但ROE为负；需查亏损基数','ROE为负','PE(TTM)缺失；不能视作低估'],default='需进一步核查利润质量')
    x['reason4']=np.where(x.is_st,'ST/*ST排除',np.where(x[F4].isna().any(axis=1),'四因子字段缺失',''))
    x['reason6']=np.where(x.reason4.ne(''),x.reason4,np.where(x[F6].isna().any(axis=1),'PE(TTM)或股息率缺失/PE非正',''))
    return x
def apply_weights(x,fs,cfg):
    z=x.copy()
    if z[fs].isna().any().any() or len(z)<2:raise ValueError('Incomplete factors')
    for f in fs:z[f+'_pct']=percentile(z[f])
    z['score_A']=z[[f+'_pct' for f in fs]].mean(axis=1)
    z['score_B']=0.
    for f in fs:
        w={s:ws[KEY[f]]/sum(ws[KEY[k]] for k in fs) for s,ws in cfg['weights_B'].items()}
        z[f+'_w']=z.proxy_segment.map(w);z[f+'_contrib']=z[f+'_pct']*z[f+'_w'];z['score_B']+=z[f+'_contrib']
    for m in ['A','B']:
        z['score_'+m]=z['score_'+m].round(10)
        z['rank_'+m]=z['score_'+m].rank(method='min',ascending=False).astype(int)
    z['group_rank_B']=z.groupby('proxy_segment').score_B.rank(method='min',ascending=False).astype(int)
    return z.sort_values(['rank_B','code'])
def main():
    x=load_snapshot(ROOT/'data/public_sw_snapshot.csv');cfg=json.loads((ROOT/'data/weights.json').read_text())
    a=apply_weights(x.loc[x.reason4.eq('')],F4,cfg)
    c=apply_weights(x.loc[x.reason6.eq('')],F6,cfg)
    a6=apply_weights(x.loc[x.reason6.eq('')],F4,cfg)
    comp=a6[['code','name','rank_B']].merge(c[['code','rank_B']],on='code',suffixes=('_4','_6'),validate='one_to_one')
    # Exclude ST and missing data but retain every raw constituent in coverage ledger.
    cols=['code','name','sw2','proxy_segment','classification_status','risk_flag','reason4','reason6']
    cover=x[cols].merge(a[['code','score_A','rank_A','score_B','rank_B','group_rank_B']],on='code',how='left')
    cover.to_csv(ROOT/'output/public_coverage.csv',index=False,encoding='utf-8-sig')
    spec=['code','name','sw2','proxy_segment','close','growth','profit_yoy','roe','return5','pe_ttm','dividend','risk_flag','score_A','rank_A','score_B','rank_B','group_rank_B']
    for out,z,fs in [('public_rankings4',a,F4),('public_rankings6',c,F6)]:
        z[spec+[f+'_'+s for f in fs for s in ['pct','w','contrib']]].to_csv(ROOT/f'output/{out}.csv',index=False,encoding='utf-8-sig',float_format='%.6f')
    comp.to_csv(ROOT/'output/public_same_pool_comparison.csv',index=False,encoding='utf-8-sig')
    g=x.groupby('proxy_segment').agg(total=('code','size'),eligible4=('reason4',lambda v:v.eq('').sum()),eligible6=('reason6',lambda v:v.eq('').sum()),median_return5=('return5','median'),median_growth=('growth','median'),median_profit_yoy=('profit_yoy','median'),median_roe=('roe','median'),median_positive_pe=('pe_ttm','median'),median_available_dividend=('dividend','median')).reset_index()
    g.to_csv(ROOT/'output/public_group_summary.csv',index=False,encoding='utf-8-sig',float_format='%.6f')
    # Verify snapshot denominator against 12 existing stocks with same quoted prices and revenue YoY.
    original=pd.read_csv(ROOT/'data/fundamentals.csv')
    check=original[['code','name','close','revenue_yoy','pe_ttm','dividend_yield','roe']].merge(x[['code','close','growth','pe_ttm','dividend','roe']],on='code',suffixes=('_detailed','_public'),validate='one_to_one')
    check['close_abs_diff']=(check.close_detailed-check.close_public).abs()
    check['growth_abs_diff']=(check.revenue_yoy-check.growth).abs()
    check['dividend_pp_diff']=check.dividend_yield-check.dividend
    check.to_csv(ROOT/'output/public_cross_source_check.csv',index=False,encoding='utf-8-sig')
    # Recalculate 12-stock scores with only the alternate dividend field changed.
    cfg9,cols9=load_weights(ROOT/'data/weights.json')
    q=pd.read_csv(ROOT/'data/quotes.csv')
    original_score=score(raw_factors(original,q,ASOF),cfg9,cols9)
    alt=original.drop(columns='dividend_yield').merge(x[['code','dividend']].rename(columns={'dividend':'dividend_yield'}),on='code',validate='one_to_one')
    alternate_score=score(raw_factors(alt,q,ASOF),cfg9,cols9)
    dd=original_score[['code','name','segment','rank_B','score_B','dividend_yield']].merge(alternate_score[['code','rank_B','score_B','dividend_yield']],on='code',suffixes=('_detailed','_alternate'),validate='one_to_one')
    dd['rank_change']=dd.rank_B_alternate-dd.rank_B_detailed
    dd.to_csv(ROOT/'output/dividend_source_sensitivity.csv',index=False,encoding='utf-8-sig')
    report={'snapshot_date':ASOF,'scope':'公开申万传媒129只；非中信全量',
            'universe':len(x),'eligible_4':len(a),'eligible_6':len(c),'excluded_4':x.loc[x.reason4.ne(''),'reason4'].value_counts().to_dict(),
            'A4_B4_rank_corr':float(a.rank_A.corr(a.rank_B)), 'same_pool_B4_B6_rank_corr':float(comp.rank_B_4.corr(comp.rank_B_6)),
            'cross_source_matches':len(check),'close_matching':int(check.close_abs_diff.le(.01).sum()),'growth_matching':int(check.growth_abs_diff.le(.011).sum()),
            'dividend_rank_corr':float(dd.rank_B_detailed.corr(dd.rank_B_alternate)), 'dividend_max_rank_change':int(dd.rank_change.abs().max()), 'dividend_max_abs_diff_pp':float(check.dividend_pp_diff.abs().max()),'notes':'完整快照筛选；不代表预期收益。4因子不使用缺失估值和股息率；6因子只在完整数据子样本中计算，不填补缺失。'}
    (ROOT/'output/public_screen_summary.json').write_text(json.dumps(report,ensure_ascii=False,indent=2),encoding='utf-8')
    print(json.dumps(report,ensure_ascii=False,indent=2));print(a[spec].head(10).to_string(index=False));print(g.to_string(index=False))
if __name__=='__main__':main()
