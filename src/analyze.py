"""Reproducible historical used-car analysis. Python 3.10+, pandas and numpy."""
import argparse, hashlib, json, sqlite3, zipfile
from pathlib import Path
import numpy as np
import pandas as pd

ROOT = Path(__file__).resolve().parents[1]
SOURCE = "https://www.kaggle.com/datasets/austinreese/craigslist-carstrucks-data"
COLS = ["id","price","year","manufacturer","condition","odometer","type","state","posting_date"]
MILES = ["0–24,999","25–49,999","50–74,999","75–99,999","100–149,999","150,000+"]
AGES = ["0–3","4–7","8–12","13–20","21+"]
def analyze(input_path, root=ROOT, limit=30000):
    root=Path(root)
    for name in ["data","docs","outputs"]: (root/name).mkdir(parents=True,exist_ok=True)
    inp=Path(input_path)
    df=pd.read_csv(inp,compression="infer",usecols=COLS,low_memory=False)
    audit={"raw_rows":len(df)}
    df=df.drop_duplicates("id").copy(); audit["unique_listing_ids"]=len(df)
    for col in ["price","year","odometer"]:df[col]=pd.to_numeric(df[col],errors="coerce")
    df["posted"]=pd.to_datetime(df.posting_date.astype("string").str.slice(0,10),errors="coerce")
    step=df.price.between(1500,100000)
    df=df[step].copy();audit["valid_price"]=len(df)
    df=df[df.odometer.between(1,300000)].copy();audit["valid_mileage"]=len(df)
    df["age"]=df.posted.dt.year-df.year
    df=df[df.year.between(1980,df.posted.dt.year)&df.age.between(0,50)&df.posted.notna()].copy();audit["valid_year_date"]=len(df)
    for c in ["manufacturer","type","condition","state"]:
        df[c]=df[c].astype("string").str.strip().str.lower().replace("",pd.NA).fillna("unknown")
    valid=df.manufacturer.ne("unknown")&df.state.str.fullmatch("[a-z]{2}")
    df=df[valid].copy();audit["eligible_rows"]=len(df)
    if not len(df):raise ValueError("No valid listings after cleaning")
    df=df.sample(n=min(limit,len(df)),random_state=2027).reset_index(drop=True)
    df=df.rename(columns={"year":"model_year","odometer":"mileage","type":"body_type"})
    df["listing_month"]=df.posted.dt.strftime("%Y-%m")
    for c in ["price","model_year","mileage","age"]:df[c]=df[c].astype(int)
    df["state"]=df.state.str.upper()
    df["mileage_band"]=pd.cut(df.mileage,bins=[0,25000,50000,75000,100000,150000,300001],right=False,labels=MILES).astype(str)
    df["age_band"]=pd.cut(df.age,bins=[0,4,8,13,21,51],right=False,labels=AGES).astype(str)
    cols=["manufacturer","state","body_type","condition","model_year","age","mileage","price","listing_month","mileage_band","age_band"]
    df=df[cols]; audit["sample_rows"]=len(df)
    df.to_csv(root/"data/listings_clean.csv",index=False)
    # Only selected non-identifying fields are exported.
    conn=sqlite3.connect(root/"outputs/market.sqlite")
    df.to_sql("listings",conn,index=False,if_exists="replace")
    conn.execute("CREATE INDEX IF NOT EXISTS idx_segment ON listings(manufacturer,state,body_type)")
    conn.commit();conn.close()
    def grouped(c):
        g=df.groupby(c,observed=True).agg(listings=("price","size"),median_price=("price","median"),mean_price=("price","mean"),median_mileage=("mileage","median"),median_age=("age","median")).reset_index()
        return g.round(2)
    groups={}
    for key in ["manufacturer","state","body_type","mileage_band","age_band","condition"]:
        g=grouped(key);g.to_csv(root/f"outputs/by_{key}.csv",index=False)
        groups[key]=g.to_dict("records")
    # Like-for-like candidate diagnostic: only groups with >=30 observations.
    peer=df.groupby(["manufacturer","body_type","age_band","mileage_band","condition"],observed=True).price.agg(["size","median"]).reset_index()
    peer=peer[peer["size"]>=30].sort_values("size",ascending=False)
    peer.to_csv(root/"outputs/peer_benchmarks.csv",index=False)
    hash=hashlib.sha256()
    with inp.open("rb") as f:
        for block in iter(lambda:f.read(1024*1024),b""):hash.update(block)
    meta={"source":SOURCE,"dataset":"Austin Reese, Craigslist historical listings (CC0)","source_sha256":hash.hexdigest(),"date_start":min(df.listing_month),"date_end":max(df.listing_month),"sampling_seed":2027,"audit":audit,"metrics":{"count":len(df),"median_price":float(df.price.median()),"mean_price":float(df.price.mean()),"median_mileage":float(df.mileage.median()),"median_age":float(df.age.median()),"price_mileage_corr":float(df.price.corr(df.mileage)),"price_age_corr":float(df.price.corr(df.age))},"groups":groups}
    (root/"outputs/summary.json").write_text(json.dumps(meta,indent=2,allow_nan=False),encoding="utf-8")
    # Compact payload usable without a local web server or third-party services.
    order=["manufacturer","state","body_type","condition","model_year","age","mileage","price","listing_month"]
    payload={"meta":{k:v for k,v in meta.items() if k!="groups"},"columns":order,"rows":df[order].values.tolist()}
    js="window.MARKET_DATA = "+json.dumps(payload,ensure_ascii=True,separators=(",",":"))+";\n"
    (root/"docs/data.js").write_text(js,encoding="utf-8")
    print(json.dumps(meta["audit"],indent=2));print(json.dumps(meta["metrics"],indent=2))
    return meta
if __name__=="__main__":
    ap=argparse.ArgumentParser(description=__doc__);ap.add_argument("--input",required=True,help="vehicles.csv or the single-file Kaggle ZIP");ap.add_argument("--limit",type=int,default=30000);args=ap.parse_args()
    if args.limit<1:ap.error("--limit must be positive")
    analyze(args.input,limit=args.limit)
