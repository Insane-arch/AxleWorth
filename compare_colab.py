"""Compare the downloaded study with Windows without deserializing remote code."""
import hashlib
import json
from pathlib import Path
from zipfile import ZipFile

import numpy as np
import pandas as pd

from predictor import FIELDS, MODELS, digest, load, read_schema
from train import OUT, SHA, clean, read, split

REMOTE = Path("results/colab")


def membership(rows):
    return hashlib.sha256(",".join(map(str,rows.addref)).encode()).hexdigest()


def compare():
    archive = REMOTE/"AxleWorth-Colab-Results.zip"
    train,test,folds = split(clean(read())[0])
    model,meta = load()
    checks = {}
    with ZipFile(archive) as z:
        if len(set(z.namelist()))!=len(z.namelist()) or sum(f.file_size for f in z.infolist())>100_000_000:
            raise ValueError("Unexpected archive size or duplicate files")
        if z.testzip() or any(Path(n).name in {"secrets.toml","kaggle.json",".env","pakwheels_used_car_data_v02.csv"} for n in z.namelist()):
            raise ValueError("Check archive integrity and contents")

        def metric(name):
            return json.loads(z.read((OUT/name).as_posix()))

        evidence=metric("execution.json")
        runtime=evidence["runtime"]
        checks["runtime_indicators"]=bool(runtime["os"]=="Linux" and runtime["colab_markers"] and not runtime["gpu_device"])
        checks["dataset"]=metric("dataset.json")["sha256"]==SHA
        checks["cleaning"]=metric("preprocessing.json")==json.loads((OUT/"preprocessing.json").read_text())
        metrics=metric("metrics.json")
        checks["counts"]=[metrics["train"],metrics["test"]]==[len(train),len(test)]
        checks["groups"]=evidence["partitions"]==[membership(train),membership(test)]+[membership(train.iloc[b]) for _,b in folds]
        checks["schema"]=json.loads(z.read("models/feature_schema.json"))==read_schema()
        exported=json.loads(z.read("models/model_metadata.json"))
        checks["bundle"]=all(hashlib.sha256(z.read("models/"+exported[file])).hexdigest()==exported[sha]
                             for file,sha in [("file","sha256"),("schema","schema_sha256")])
        cases=json.loads(z.read("tests/evaluation_cases.json"))
        checks["cases"]=cases==json.loads(Path("tests/evaluation_cases.json").read_text())
        cv=pd.read_csv(z.open("results/metrics/cv.csv")).set_index(["model","fold"])
        local_cv=pd.read_csv(OUT/"cv.csv").set_index(["model","fold"])
        checks["folds"]=cv.index.equals(local_cv.index)
        checks["selection"]=metrics["selected"]==meta["selected"]==cv.MAE.groupby(level=0).mean().loc[[r["model"] for r in meta["scores"]]].idxmin()
        local=pd.DataFrame(meta["scores"]).set_index("model")
        remote=pd.DataFrame(metrics["scores"]).set_index("model")
        cols=["MAE","MSE","RMSE","R2","MAPE_pct"]
        delta=remote[cols]-local[cols]
        delta["validation_MAE"]=(cv.MAE-local_cv.MAE).groupby(level=0).mean()
        checks["scores"]=bool(set(remote.index)==set(local.index)
                              and np.allclose(remote.loc[local.index,cols],local[cols],rtol=1e-6,atol=1e-8)
                              and np.allclose(cv.MAE,local_cv.MAE,rtol=1e-6,atol=.01))
        sample=test.sample(600,random_state=42).head(40)
        prices=model.predict(sample[FIELDS])
        other=np.array(evidence["sample_predictions"])
        parts=pd.read_csv(z.open("results/metrics/local.csv"))
        checks["predictions"]=other.shape==prices.shape and np.allclose(other,prices,atol=.01,rtol=1e-6)
        checks["SHAP"]=evidence["max_shap_error"]<=.01 and np.allclose(parts[FIELDS+["baseline"]].sum(axis=1),other,rtol=0,atol=.01)
        live="evaluation" if evidence["language_status"]=="executed" else "offline"
        language=json.loads(z.read(f"results/live/{live}.json"))
        checks["language_artifact"]=language["model_sha256"]==exported["sha256"] and language["cases"]==len(cases)
        windows=json.loads(Path("results/live/summary.json").read_text())
        rows=language["results"]
        checks["live_suite"]=(language["status"]=="executed"
                              and language["provider_model"]==windows["provider_model"]
                              and [(r["case"],r["kind"]) for r in rows]==
                              [(i,c["kind"]) for i,c in enumerate(cases,1)])
        keys=("groups","complete_predictions","exact_rate","requests","retry_rate",
              "failure_rate","hallucinated_fields","mean_absolute_error","mean_direct_error")
        comparison={key:{"windows":windows[key],"colab":language.get(key)} for key in keys}
        report=dict(archive_sha256=digest(archive),checks=checks,remote_minus_windows=delta.to_dict("index"),
                    validation_MAE_by_fold=(cv.MAE-local_cv.MAE).unstack().to_dict("index"),
                    live_comparison=comparison, max_shap_error=evidence["max_shap_error"],
                    max_prediction_difference=float(np.max(abs(other-prices))),
                    demonstration_PKR=evidence["demo_price"],language=language["status"],
                    windows_versions=meta["environment"],remote_versions=metric("environment.json"))
    (REMOTE/"comparison.json").write_text(json.dumps(report,indent=2),encoding="utf8")
    return checks


if __name__=="__main__":
    checks=compare()
    print(checks)
    if not all(checks.values()):
        raise SystemExit("Review differences before accepting this run.")
