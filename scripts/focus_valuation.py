"""Compute valuation bridges from disclosed facts and explicitly attributed analyst forecasts."""
import pandas as pd
import json
from score import ROOT
def main():
    facts=pd.read_csv(ROOT/'data/focus_facts.csv')
    forecasts=pd.read_csv(ROOT/'data/focus_forecasts.csv')
    assert facts.id.is_unique and facts.metric.is_unique
    assert facts.published.le('2026-12-20').all() and forecasts.published.le('2026-12-20').all()
    a=facts.set_index('metric').value
    prices=pd.read_csv(ROOT/'data/fundamentals.csv')
    price=float(prices.loc[prices.code.eq('002027.SZ'),'close'].iloc[0])
    shares=a.shares; enlarged=shares+a.proposed_new_shares
    cap=price*shares
    ttm=a['2025_fy_np']+a['2026_q3_ytd_np']-a['2025_q3_ytd_np']
    core=a['2025_fy_core']+a['2026_q3_ytd_core']-a['2025_q3_ytd_core']
    d=facts[facts.metric.str.endswith('_dividend')]
    recent=d.loc[d.period.gt('2025-12-18') & d.period.le('2026-12-18'),'value'].sum()
    summary={'price':price,'share_count':int(shares),'market_cap_100m':cap/1e8,'ttm_np_100m':ttm/1e8,'ttm_core_np_100m':core/1e8,'ttm_pe':cap/ttm,'ttm_core_pe':cap/core,
      '2025_q4_np_100m':(a['2025_fy_np']-a['2025_q3_ytd_np'])/1e8,'annual_2025_np_100m':a['2025_fy_np']/1e8,
      '2025_affiliate_impact_100m':a.affiliate_loss_impairment_2025/1e8,
      'ttm_dividend_per_share':recent,'ttm_dividend_yield_pct':100*recent/price,
      'ocf_to_np_ytd':a['2026_q3_ytd_ocf']/a['2026_q3_ytd_np'],
      'proposed_new_shares':int(a.proposed_new_shares),'post_shares':int(enlarged),'share_count_increase_pct':100*(enlarged/shares-1),
      'eps_dilution_pct_if_profit_fixed':100*(1-shares/enlarged)}
    rows=[]
    for r in forecasts.itertuples():
        for year in [2026,2027,2028]:
            np100=getattr(r,f'np_{year}_100m')
            rows.append(dict(broker=r.broker,published=r.published,year=year,net_profit_100m=np100,eps_existing=np100*1e8/shares,
              pe_existing=cap/(np100*1e8),eps_pro_forma_fixed_np=np100*1e8/enlarged,pe_pro_forma_fixed_np=price*enlarged/(np100*1e8),
              required_incremental_np_100m=np100*(enlarged/shares-1),
              source_url=r.source_url))
    out=pd.DataFrame(rows)
    assert abs(summary['ttm_pe']-25.60)<0.1
    assert abs(summary['ttm_dividend_yield_pct']-4.26)<0.01
    assert out.eps_existing.gt(out.eps_pro_forma_fixed_np).all()
    out.to_csv(ROOT/'output/focus_valuation_bridge.csv',index=False,encoding='utf-8-sig',float_format='%.6f')
    (ROOT/'output/focus_valuation_summary.json').write_text(json.dumps(summary,ensure_ascii=False,indent=2),encoding='utf-8')
    print(json.dumps(summary,ensure_ascii=False,indent=2)); print(out.to_string(index=False))
if __name__=='__main__':main()
