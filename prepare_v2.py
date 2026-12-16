"""Separate grouped out-of-fold relative-error experiment. Never writes deployment weights."""
import numpy as np
from train import clean,read,split,build,save
from predictor import load,FIELDS
from intelligence import DATA

def prepare():
    DATA.mkdir(parents=True,exist_ok=True)
    d=clean(read())[0]
    d[FIELDS+["body","price"]].to_csv(DATA/"market.csv.gz",index=False,compression={"method":"gzip","mtime":0})
    train,test,folds=split(d)
    forest,meta=load()
    scores=[]
    for a,b in folds:
        fit=train.iloc[a]
        hold=train.iloc[b]
        model=build("Forest").fit(fit[FIELDS],fit.price)
        p=model.predict(hold[FIELDS])
        scores.extend(abs(hold.price.to_numpy()/p-1))
    q=float(np.quantile(scores,.90,method="higher"))
    p=forest.predict(test[FIELDS])
    widths=p*(q+min(1,q))
    report=dict(method="Grouped OOF absolute relative residual",nominal=.90,q=q,
                calibration=len(scores),test=len(test),coverage=float(np.mean(abs(test.price/p-1)<=q)),
                mean_width=float(widths.mean()),median_width=float(np.median(widths)),model=meta["sha256"])
    print(report)
    save(DATA/"interval.json",report)

if __name__=="__main__":
    prepare()
