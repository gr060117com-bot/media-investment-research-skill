"""Optional authorized full-universe loader (requires an existing Tushare token/permissions).
Not live-tested in this environment. Does not write over the included public sample."""
import os, argparse
from pathlib import Path
import pandas as pd
from score import ROOT

def main():
    p=argparse.ArgumentParser()
    p.add_argument("--media-code",required=True,help="verified CITICS level-1 index code from your data terminal")
    p.add_argument("--date",required=True,help="YYYY-MM-DD")
    p.add_argument("--quarter",required=True,help="YYYYMMDD common financial period")
    p.add_argument("--out",type=Path,default=ROOT/"full_data")
    a=p.parse_args()
    token=os.environ.get("TUSHARE_TOKEN")
    if not token:raise SystemExit("请先在本机环境变量设置 TUSHARE_TOKEN；不要将token写入交付文件")
    import tushare as ts
    pro=ts.pro_api(token)
    day=a.date.replace("-","")
    a.out.mkdir(parents=True,exist_ok=True)
    # Retrieve both membership states, preserve original records, and filter by date.
    mem=pd.concat([pro.ci_index_member(l1_code=a.media_code,is_new=s) for s in ["Y","N"]],ignore_index=True).drop_duplicates()
    if mem.empty or set(mem.l1_name.dropna())!={"传媒"}:raise ValueError("Verify the supplied media index code")
    mem.to_csv(a.out/"membership_raw.csv",index=False,encoding="utf-8-sig")
    valid=mem.in_date.notna() & (mem.in_date.astype(str)<=day) & (mem.out_date.isna()|(mem.out_date.astype(str)>day))
    active=mem.loc[valid].drop_duplicates(["ts_code","l2_name"])
    if active.ts_code.duplicated().any():raise ValueError("Multiple active secondary classifications: review raw membership")
    segment_map={"媒体":"媒体","传媒Ⅱ":"媒体","传媒II":"媒体","广告营销":"广告营销","文化娱乐":"文化娱乐","互联网媒体":"互联网媒体"}
    active=active.copy()
    active["segment"]=active.l2_name.map(segment_map)
    if active.segment.isna().any():raise ValueError("Unrecognized industry taxonomy; update explicitly")
    common=pro.trade_cal(exchange="SSE",start_date=(pd.Timestamp(a.date)-pd.Timedelta(days=60)).strftime("%Y%m%d"),end_date=day,is_open="1")
    days=sorted(common.cal_date.astype(str))[-20:]
    if len(days)!=20 or days[-1]!=day:raise ValueError("Date must be a trading session")
    basics=pro.daily_basic(trade_date=day,fields="ts_code,trade_date,close,pe_ttm,pb,dv_ttm,total_mv").set_index("ts_code")
    rows=[];quotes=[];excluded=[]
    for _,s in active.iterrows():
        code=s.ts_code
        if str(s["name"]).upper().startswith(("ST","*ST")):
            excluded.append((code,"ST name flag; historical status must also be audited"));continue
        fi=pro.fina_indicator(ts_code=code,period=a.quarter,fields="ts_code,ann_date,end_date,eps,roe,roe_dt,grossprofit_margin,netprofit_margin,debt_to_assets,or_yoy,netprofit_yoy,dt_netprofit_yoy,bps,ocfps")
        fi=fi.loc[fi.ann_date.notna() & (fi.ann_date.astype(str)<=day)].sort_values("ann_date")
        if fi.empty or code not in basics.index:
            excluded.append((code,"no disclosed common-period or market data"));continue
        f=fi.iloc[-1]; b=basics.loc[code]
        hist=pro.daily(ts_code=code,start_date=days[0],end_date=day,fields="ts_code,trade_date,close,pct_chg,vol,amount")
        if sorted(hist.trade_date.astype(str))!=days:
            excluded.append((code,"incomplete 20-day trading window"));continue
        factor_input=[f.roe_dt,f.debt_to_assets,f.or_yoy,f.dt_netprofit_yoy,f.bps,f.ocfps,b.close,b.dv_ttm]
        if any(pd.isna(v) for v in factor_input) or f.bps<=0:
            excluded.append((code,"missing required financial or daily factor data"));continue
        rows.append(dict(code=code,name=s["name"],segment=s.segment,subsegment=s.l3_name,classification_status="CITICS provider membership; effective-date filter",
            report_date=pd.to_datetime(str(f.end_date)).date().isoformat(),disclosure_date=pd.to_datetime(str(f.ann_date)).date().isoformat(),
            market_date=a.date,eps=f.eps,roe=f.roe,core_roe=f.roe_dt,gross_margin=f.grossprofit_margin,net_margin=f.netprofit_margin,
            debt_ratio=f.debt_to_assets,revenue_yoy=f.or_yoy,net_profit_yoy=f.netprofit_yoy,core_profit_yoy=f.dt_netprofit_yoy,bvps=f.bps,ocfps=f.ocfps,
            close=b.close,pe_ttm=(b.pe_ttm if pd.notna(b.pe_ttm) else 0),pb=b.pb,dividend_yield=b.dv_ttm,market_cap_100m=b.total_mv/1e4,
            source_url="https://tushare.pro/document/2?doc_id=79"))
        for _,r in hist.iterrows():
            quotes.append(dict(code=code,date=pd.to_datetime(str(r.trade_date)).date().isoformat(),close=r.close,pct_change=r.pct_chg,
                volume_10k_shares=r.vol/100,amount_100m_cny=r.amount/100000,source_url="https://tushare.pro/document/2?doc_id=27"))
    pd.DataFrame(rows).to_csv(a.out/"fundamentals.csv",index=False,encoding="utf-8-sig")
    pd.DataFrame(quotes).to_csv(a.out/"quotes.csv",index=False,encoding="utf-8-sig")
    pd.DataFrame(excluded,columns=["code","reason"]).to_csv(a.out/"excluded.csv",index=False,encoding="utf-8-sig")
    print(f"Active membership={len(active)}, scored candidates={len(rows)}, excluded={len(excluded)}")
    if not rows:raise SystemExit("No eligible stocks; inspect logs, data permissions and coverage.")

if __name__=="__main__":main()
