"""Generate executive briefing PDF from analysis outputs. Optional: pip install reportlab."""
import json
from pathlib import Path
from reportlab.pdfgen import canvas
from reportlab.lib.pagesizes import letter
from reportlab.lib.colors import HexColor
from reportlab.lib.utils import simpleSplit
R=Path(__file__).resolve().parents[1]
meta=json.loads((R/"outputs/summary.json").read_text());model=json.loads((R/"outputs/model_evaluation.json").read_text())
m=meta["metrics"]; a=meta["audit"]
p=R/"outputs/executive-brief.pdf"; c=canvas.Canvas(str(p),pagesize=letter)
W,H=letter; navy=HexColor("#153047");teal=HexColor("#008C87");grey=HexColor("#547080");faint=HexColor("#E8F0F2")
def txt(x,y,t,size=10,color=navy,font="Helvetica"):
 c.setFillColor(color);c.setFont(font,size);c.drawString(x,y,t)
def wrap(x,y,t,width,size=9.5,leading=13,color=navy):
 for line in simpleSplit(t,"Helvetica",size,width):txt(x,y,line,size,color);y-=leading
 return y
c.setFillColor(navy);c.rect(0,H-120,W,120,fill=1,stroke=0)
txt(34,760,"MOTORSCOPE  /  INDEPENDENT CASE STUDY",10,HexColor("#83D8CD"),"Helvetica-Bold")
txt(34,725,"Used vehicle market intelligence",26,HexColor("#FFFFFF"),"Helvetica-Bold")
txt(34,700,f"Historical Craigslist asking prices | {meta['date_start']} to {meta['date_end']} | USD",11,HexColor("#D7E8EC"))
for i,(label,value,sub) in enumerate([("Sample listings",f"{m['count']:,}",f"{a['eligible_rows']:,} eligible"),("Median asking price",f"${m['median_price']:,.0f}","USD per listing"),("Median mileage",f"{m['median_mileage']:,.0f}","Odometer miles")]):
 x=34+i*184;c.setFillColor(faint);c.roundRect(x,590,172,65,7,fill=1,stroke=0);txt(x+10,635,label,9,grey,"Helvetica-Bold");txt(x+10,612,value,22,navy,"Helvetica-Bold");txt(x+10,598,sub,8,grey)
txt(34,564,"Mileage bands: median asking price",14,navy,"Helvetica-Bold")
order=["0–24,999","25–49,999","50–74,999","75–99,999","100–149,999","150,000+"]
items=[next(x for x in meta["groups"]["mileage_band"] if x["mileage_band"]==k) for k in order]
mx=max(x["median_price"] for x in items)
for i,r in enumerate(items):
 y=540-i*23;txt(34,y,r["mileage_band"].replace("–","-"),9,grey);c.setFillColor(faint);c.roundRect(127,y-3,304,11,3,fill=1,stroke=0);c.setFillColor(teal);c.roundRect(127,y-3,304*r["median_price"]/mx,11,3,fill=1,stroke=0);txt(440,y,f"${r['median_price']:,.0f}",10,navy,"Helvetica-Bold");txt(508,y,f"n={r['listings']:,}",8.5,grey)
txt(34,394,f"Pearson r = {m['price_mileage_corr']:.2f}. Association is descriptive; age and vehicle mix may confound it.",9,grey)
txt(34,369,"Business findings and next actions",14,navy,"Helvetica-Bold")
y=350
findings=[
 ("Benchmark within comparable groups.","SUVs had a sample median asking price of $11,999 (9,616 listings), versus $19,989 for pickups (4,592). Match make, age, mileage, type and condition before comparing prices."),
 ("Validate local market opportunities.","California had 5,863 listings and Washington had 2,515. These counts reflect listing coverage, not sales or demand. Validate using recent transaction and inventory data."),
 ("Treat condition as a data-quality issue.","Condition is unknown for 14,000 records (46.7%). Use unknown as a separate category and avoid unsupported comparisons.")
]
for name,body in findings:
 txt(34,y,name,10,teal,"Helvetica-Bold");y=wrap(34,y-13,body,544,9.2,12)-9
txt(34,y,"Exploratory model",12,navy,"Helvetica-Bold");y-=15
y=wrap(34,y,f"Random holdout of {model['test_rows']:,} rows: log-price ridge MAE ${model['ridge_mae_usd']:,.0f} versus training-median baseline ${model['baseline_mae_usd']:,.0f}; R-squared {model['ridge_r2']:.2f}. This is not a future appraisal model.",544,9.2,12)
y-=8
txt(34,y,"Scope and limitations",11,navy,"Helvetica-Bold");y-=14
wrap(34,y,f"Source: Austin Reese, Used Cars Dataset (CC0), Kaggle. Starting with {a['raw_rows']:,} listings, retain known make, valid dates, price $1,500-$100,000 and mileage 1-300,000; sample with fixed seed. Self-reported asking prices are not transactions or representative sales. No causal or profit claims.",544,8.5,11,grey)
c.setStrokeColor(faint);c.line(34,42,578,42);txt(34,27,"Independent educational project | AI-assisted analysis | No retailer affiliation",8,grey)
c.save()
