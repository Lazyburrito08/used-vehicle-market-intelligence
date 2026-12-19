"""Exploratory price model with deterministic holdout and transparent ridge baseline."""
from pathlib import Path
import json
import numpy as np
import pandas as pd
ROOT=Path(__file__).resolve().parents[1]
df=pd.read_csv(ROOT/"data/listings_clean.csv")
# Random split measures predictive fit within this historical snapshot, not future performance.
rng=np.random.default_rng(2027);perm=rng.permutation(len(df));cut=int(.8*len(df));train=perm[:cut];test=perm[cut:]
x=pd.get_dummies(df[["manufacturer","state","body_type","condition"]],dtype=float)
x.insert(0,"log_miles",np.log1p(df.mileage));x.insert(1,"age",df.age)
X=x.to_numpy(dtype=float);mean=X[train].mean(0);scale=X[train].std(0);scale[scale==0]=1
X=(X-mean)/scale;X=np.column_stack([np.ones(len(X)),X])
y=np.log(df.price.to_numpy()); penalty=np.eye(X.shape[1])*10;penalty[0,0]=0
beta=np.linalg.solve(X[train].T@X[train]+penalty,X[train].T@y[train])
actual=df.price.to_numpy()[test];pred=np.exp(X[test]@beta);base=np.full(len(test),np.median(df.price.to_numpy()[train]))
mae=lambda a,b:float(np.mean(np.abs(a-b)))
out={"train_rows":len(train),"test_rows":len(test),"baseline_mae_usd":mae(actual,base),"ridge_mae_usd":mae(actual,pred),"ridge_rmse_usd":float(np.sqrt(np.mean((actual-pred)**2))),"ridge_r2":float(1-np.sum((actual-pred)**2)/np.sum((actual-actual.mean())**2)),"scope":"Random holdout of one historical sample; no causal or future-price claim. Repeated vehicles across listings may leak across split."}
(ROOT/"outputs/model_evaluation.json").write_text(json.dumps(out,indent=2));print(json.dumps(out,indent=2))
