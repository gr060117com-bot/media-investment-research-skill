"""Reproducible, local, research-only scoring engine. No trading/API credentials."""
from pathlib import Path
import argparse, json
import numpy as np
import pandas as pd

ROOT = Path(__file__).resolve().parents[1]

def load_weights(path):
    x=json.loads(Path(path).read_text(encoding="utf-8"))
    cols=list(x["factors"])
    for name,w in [("A",x["weights_A"]),*x["weights_B"].items()]:
        if set(w)!=set(cols) or any(v<0 for v in w.values()) or not np.isclose(sum(w.values()),1):
            raise ValueError(f"Invalid weights: {name}")
    return x,cols

def raw_factors(f,q,date):
    f=f.copy()
    required=["code","name","segment","report_date","market_date","close","revenue_yoy","core_profit_yoy","core_roe","pe_ttm","dividend_yield","debt_ratio","ocfps","bvps"]
    if f[required].isna().any().any() or f.code.duplicated().any():
        raise ValueError("Missing required fundamentals or duplicate code")
    if (f.market_date!=date).any() or (f.report_date>date).any() or f.report_date.nunique()!=1:
        raise ValueError("As-of date mismatch or mixed reporting periods")
    if "disclosure_date" in f and ((f.disclosure_date>date)|f.disclosure_date.isna()).any():
        raise ValueError("Financial statement unavailable at signal date")
    q=q[q.date<=date].copy()
    if q[["code","date","close","pct_change"]].isna().any().any() or q.duplicated(["code","date"]).any():
        raise ValueError("Duplicate or missing market data")
    if (q.close<=0).any() or (q["pct_change"]<=-100).any(): raise ValueError("Invalid price or return")
    recent=q.sort_values("date").groupby("code").tail(20)
    metrics=[]
    dates=sorted(q.date.unique())[-20:]
    for code,block in recent.groupby("code"):
        if code not in set(f.code): continue
        if sorted(block.date)!=dates or len(block)!=20 or dates[-1]!=date:
            raise ValueError(f"Insufficient common trading days: {code}")
        if not np.isclose(block.close.iloc[-1],f.set_index("code").loc[code,"close"],atol=0.01):
            raise ValueError(f"Last close inconsistent: {code}")
        metrics.append({"code":code,"reversal":-100*((1+block["pct_change"].tail(5)/100).prod()-1),
                        "lowvol":-block["pct_change"].std(ddof=1),
                        "return20":100*((1+block["pct_change"]/100).prod()-1),
                        "amount20":block.amount_100m_cny.mean()})
    f=f.merge(pd.DataFrame(metrics),on="code",how="left",validate="1:1")
    if f[["reversal","lowvol"]].isna().any().any(): raise ValueError("Incomplete market factors")
    f["growth"]=f.revenue_yoy
    f["core_growth"]=f.core_profit_yoy
    f["quality"]=f.core_roe
    f["pe_flag"]=np.where(f.pe_ttm>0,"有效正PE","非正PE或数据平台无有效PE")
    f["value"]=0.0
    valid=f.pe_ttm>0
    f.loc[valid,"value"]=100/f.loc[valid,"pe_ttm"]
    f["dividend"]=f.dividend_yield
    f["leverage"]=-f.debt_ratio
    if (f.bvps<=0).any():raise ValueError("Non-positive BVPS; investigate manually")
    f["cash"]=100*f.ocfps/f.bvps
    return f

def percentile(x):
    n=x.notna().sum()
    if n<2: raise ValueError("Insufficient cross section")
    return (x.rank(method="average")-1)/(n-1)*100

def score(raw,cfg,cols):
    x=raw.copy()
    if x[cols].isna().any().any(): raise ValueError("Missing factor; no imputation")
    if x.segment.isin(cfg["weights_B"]).sum()!=len(x): raise ValueError("Unmapped segment")
    for c in cols:x[c+"_pct"]=percentile(x[c])
    x["score_A"]=sum(x[c+"_pct"]*cfg["weights_A"][c] for c in cols)
    x["score_B"]=0.
    for c in cols:
        x["w_"+c]=x.segment.map({s:w[c] for s,w in cfg["weights_B"].items()})
        x["contrib_"+c]=x[c+"_pct"]*x["w_"+c]
        x["score_B"]+=x["contrib_"+c]
    x[["score_A","score_B"]]=x[["score_A","score_B"]].round(10)
    x["rank_A"]=x.score_A.rank(ascending=False,method="min").astype(int)
    x["rank_B"]=x.score_B.rank(ascending=False,method="min").astype(int)
    x["segment_rank_B"]=x.groupby("segment").score_B.rank(ascending=False,method="min").astype(int)
    x["rank_improvement"]=x.rank_A-x.rank_B
    x["delta_score"]=x.score_B-x.score_A
    def drivers(row):
        return ";".join(sorted(cols,key=lambda c: row["contrib_"+c],reverse=True)[:3])
    x["top_contributors"]=x.apply(drivers,axis=1)
    return x.sort_values(["rank_B","code"])

def sensitivity(scored,cfg,cols):
    out=[]
    # Change each industry's factor weights 20% up/down in turn, then renormalize.
    base=scored.set_index("code").score_B
    for c in cols:
        for m in [.8,1.2]:
            w={k:v.copy() for k,v in cfg["weights_B"].items()}
            for weights in w.values():
                weights[c]*=m
                total=sum(weights.values())
                for z in weights:weights[z]/=total
            model={**cfg,"weights_B":w}
            s=score(scored,model,cols).set_index("code").score_B
            corr=base.rank().corr(s.rank())
            for code in base.index:
                out.append({"factor_perturbed":c,"multiplier":m,"code":code,"score":s[code],"rank":s.rank(ascending=False,method="min")[code],"rank_correlation":corr})
    return pd.DataFrame(out)

def historical_diagnostic(panel,cfg,cols):
    """Optional: input strictly PIT factor panel, one date/code, precomputed non-overlapping future returns.
    Weights can only be pre-specified or trained earlier. This function does not assert data provenance."""
    needed=["date","code","name","segment","feature_available_date","return_start","return_end","future_return",*cols]
    if panel[needed].isna().any().any() or panel.duplicated(["date","code"]).any():raise ValueError("Invalid panel")
    if ((panel.feature_available_date>panel.date)|(panel.return_start<=panel.date)|(panel.return_end<=panel.return_start)).any():
        raise ValueError("Lookahead / invalid target dates")
    if (panel.return_end>pd.Timestamp.today().strftime("%Y-%m-%d")).any(): raise ValueError("Future return unavailable")
    windows=panel.groupby("date").agg(start=("return_start","min"),end=("return_end","max")).sort_index()
    if (windows.start.iloc[1:].to_numpy()<windows.end.iloc[:-1].to_numpy()).any():raise ValueError("Overlapping evaluation windows")
    r=[]
    for date,block in panel.groupby("date"):
        if len(block)<5:continue
        x=score(block,cfg,cols)
        for m in ["A","B"]:
            k=max(1,len(x)//5)
            ordered=x.sort_values([f"score_{m}","code"])
            r.append({"date":date,"model":m,"n":len(x),"rank_ic":x[f"score_{m}"].rank().corr(x.future_return.rank()),
                      "top_mean":ordered.future_return.tail(k).mean(),"bottom_mean":ordered.future_return.head(k).mean()})
    return pd.DataFrame(r)

def main():
    p=argparse.ArgumentParser()
    p.add_argument("--fundamentals",type=Path,default=ROOT/"data/fundamentals.csv")
    p.add_argument("--quotes",type=Path,default=ROOT/"data/quotes.csv")
    p.add_argument("--weights",type=Path,default=ROOT/"data/weights.json")
    p.add_argument("--date",default="2026-12-18")
    p.add_argument("--out",type=Path,default=ROOT/"output")
    p.add_argument("--historical-panel",type=Path)
    a=p.parse_args();a.out.mkdir(parents=True,exist_ok=True)
    cfg,cols=load_weights(a.weights)
    f=pd.read_csv(a.fundamentals,dtype={"code":str})
    q=pd.read_csv(a.quotes,dtype={"code":str})
    raw=raw_factors(f,q,a.date);x=score(raw,cfg,cols)
    x.to_csv(a.out/"score_details.csv",index=False,encoding="utf-8-sig",float_format="%.6f")
    summary=["code","name","segment","classification_status","score_A","rank_A","score_B","rank_B","segment_rank_B","rank_improvement","pe_flag","top_contributors","return20"]
    x[summary].to_csv(a.out/"rankings.csv",index=False,encoding="utf-8-sig",float_format="%.4f")
    s=sensitivity(x,cfg,cols);s.to_csv(a.out/"sensitivity.csv",index=False,encoding="utf-8-sig",float_format="%.6f")
    stability=s.groupby("code")["rank"].agg(["min","max"]).reset_index()
    stability.to_csv(a.out/"rank_stability.csv",index=False,encoding="utf-8-sig")
    stats={"as_of":a.date,"n_stocks":len(x),"n_quote_records":len(q),"n_industries":x.segment.nunique(),
           "A_B_rank_corr":float(x.rank_A.corr(x.rank_B)),"sensitivity_min_corr":float(s.rank_correlation.min()),
           "sensitivity_max_corr":float(s.rank_correlation.max()),"historical_validation":"未执行；需要历史PIT成分、财务披露日及未来收益"}
    if a.historical_panel:
        h=historical_diagnostic(pd.read_csv(a.historical_panel,dtype={"code":str}),cfg,cols)
        h.to_csv(a.out/"historical_diagnostic.csv",index=False,encoding="utf-8-sig")
        stats["historical_validation"]="已计算输入面板的IC及分层结果；历史成分与披露时点仍须审计"
    (a.out/"run_summary.json").write_text(json.dumps(stats,ensure_ascii=False,indent=2),encoding="utf-8")
    print(json.dumps(stats,ensure_ascii=False,indent=2))
    print(x[["name","segment","rank_A","score_A","rank_B","score_B"]].to_string(index=False))

if __name__=="__main__":main()
