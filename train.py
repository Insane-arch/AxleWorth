"""Grouped experiment. Run from the project root."""
import json
import platform
from importlib.metadata import version
from pathlib import Path
from time import perf_counter

import joblib
import numpy as np
import pandas as pd

from sklearn.compose import ColumnTransformer
from sklearn.ensemble import RandomForestRegressor
from sklearn.inspection import permutation_importance
from sklearn.linear_model import LinearRegression
from sklearn.metrics import mean_absolute_error, mean_absolute_percentage_error, mean_squared_error, r2_score
from sklearn.model_selection import GroupKFold, GroupShuffleSplit
from sklearn.pipeline import make_pipeline
from sklearn.preprocessing import OneHotEncoder, StandardScaler

from predictor import CAT, FIELDS, MODELS, NUM, digest, explain, load

DATA = Path("data/pakwheels_used_car_data_v02.csv")
SHA = "2d63885e4b6faaf3edf20d07c852981ee377c34bf12324101de10fb69bfbce8e"
OUT = Path("results/metrics")
FIG = Path("results/figures")
EXTRA = ["assembly", "body", "color", "registered"]
NAMES = ["Linear", "Forest", "CatBoost"]
for folder in [OUT, FIG, MODELS, Path("results/live"), Path("tests")]:
    folder.mkdir(exist_ok=True, parents=True)


def save(path, data):
    path.write_text(json.dumps(data, indent=2, default=str), encoding="utf8")


def read():
    if not DATA.is_file():
        raise FileNotFoundError("Supply the original v02 CSV in data/ before running the experiment.")
    if digest(DATA) != SHA:
        raise ValueError("Expected the original v02 CSV. Check the source and line endings.")
    raw = pd.read_csv(DATA)
    if raw.shape != (77878,14) or set(raw) != set(FIELDS + EXTRA + ["addref","price"]) or raw.price.isna().all():
        raise ValueError("Unexpected v02 columns, size or target.")
    return raw


def clean(raw):
    d = raw.drop_duplicates("addref").copy()
    counts = {"original": len(raw), "unique_ids": len(d)}
    for f in CAT + EXTRA:
        d[f] = d[f].str.strip().str.replace(r"\s+", " ", regex=True).replace("", np.nan)
    for f in NUM + ["price"]:
        d[f] = pd.to_numeric(d[f], errors="coerce")
    d = d.dropna(subset=FIELDS + ["price"])
    counts["complete"] = len(d)
    for f, low, high in [("year", 1990, 2022), ("engine", 500, 8500),
                         ("mileage", 1, 1000000), ("price", 1, np.inf)]:
        d = d[d[f].between(low, high) & (d[f] % 1 == 0)].copy()
        d[f] = d[f].astype(int)
        counts["after_" + f] = len(d)
    d[EXTRA] = d[EXTRA].fillna("Unknown")
    return d.reset_index(drop=True), counts


def describe(raw, d, counts):
    summary = dict(shape=raw.shape, sha256=digest(DATA), types=raw.dtypes.astype(str).to_dict(),
                   missing=raw.isna().sum().to_dict(), distinct=raw.nunique().to_dict(),
                   duplicate_ids=int(raw.addref.duplicated().sum()), duplicates=int(raw.duplicated().sum()),
                   duplicates_without_id=int(raw.drop(columns="addref").duplicated().sum()),
                   repeated_profiles=int(raw.duplicated(FIELDS).sum()),
                   pairs=len(raw.drop_duplicates(["make", "model"])),
                   numeric=raw[NUM+["price"]].describe().to_dict(),
                   clean_distinct=d.nunique().to_dict(), median_price=float(d.price.median()))
    save(OUT / "dataset.json", summary)
    save(OUT / "preprocessing.json", counts)
    return summary


def split(d):
    groups = d.groupby(FIELDS).ngroup()
    train, test = next(GroupShuffleSplit(n_splits=1, test_size=.2, random_state=42).split(d, groups=groups))
    folds = list(GroupKFold(3).split(train, groups=groups.iloc[train]))
    assert set(groups.iloc[train]).isdisjoint(groups.iloc[test])
    for a, b in folds:
        assert set(groups.iloc[train[a]]).isdisjoint(groups.iloc[train[b]])
    return d.iloc[train], d.iloc[test], folds


def build(name, extra=False):
    cats = CAT + (EXTRA if extra else [])
    if name == "CatBoost":
        from catboost import CatBoostRegressor
        return CatBoostRegressor(iterations=380, depth=7, learning_rate=.12, loss_function="MAE",
                                 random_seed=42, thread_count=4, cat_features=cats,
                                 allow_writing_files=False, verbose=False)
    encoder = ColumnTransformer([("category", OneHotEncoder(handle_unknown="ignore"), cats),
                                 ("numeric", StandardScaler(), NUM)])
    if name == "Linear":
        return make_pipeline(encoder, LinearRegression())
    forest = RandomForestRegressor(n_estimators=32, max_depth=18, min_samples_leaf=2,
                                   max_features=.35, random_state=42, n_jobs=4)
    return make_pipeline(encoder, forest)


def validate_models(train, folds):
    rows = []
    for name in NAMES + ["CatBoost with extras"]:
        extra = name.endswith("extras")
        x = train[FIELDS + (EXTRA if extra else [])]
        for i, (a, b) in enumerate(folds):
            model = build("CatBoost" if extra else name, extra)
            model.fit(x.iloc[a], train.price.iloc[a])
            row = dict(model=name, fold=i+1)
            for key, idx in [("train_MAE", a), ("MAE", b)]:
                row[key] = mean_absolute_error(train.price.iloc[idx], model.predict(x.iloc[idx]))
            rows.append(row)
            print(row, flush=True)
    cv = pd.DataFrame(rows)
    cv.to_csv(OUT / "cv.csv", index=False)
    winner = cv.groupby("model").MAE.mean().loc[NAMES].idxmin()
    return cv, winner


def metrics(y, pred):
    mse = mean_squared_error(y, pred)
    return dict(MAE=mean_absolute_error(y, pred), MSE=mse, RMSE=float(np.sqrt(mse)),
                R2=r2_score(y, pred), MAPE_pct=100*mean_absolute_percentage_error(y, pred))


def benchmark(train, test, winner):
    models, scores, predictions = {}, [], {}
    for name in NAMES:
        model = build(name)
        start = perf_counter()
        model.fit(train[FIELDS], train.price)
        fit = perf_counter() - start
        start = perf_counter()
        pred = model.predict(test[FIELDS])
        elapsed = perf_counter() - start
        scores.append(dict(model=name, **metrics(test.price, pred), fit_s=fit, predict_s=elapsed,
                           nonpositive=int((pred <= 0).sum())))
        models[name], predictions[name] = model, pred
    table = pd.DataFrame(scores)
    table.to_csv(OUT / "comparison.csv", index=False)
    save(OUT / "metrics.json", dict(selected=winner, train=len(train), test=len(test), scores=scores))
    errors = test.copy()
    errors["prediction"] = predictions[winner]
    errors["error"] = (errors.price - errors.prediction).abs()
    errors["price_band"] = pd.cut(errors.price, [0, 1e6, 3e6, 5e6, 10e6, np.inf])
    errors["km_band"] = pd.cut(errors.mileage, [0, 50000, 100000, 200000, np.inf])
    for f in ["make", "model", "price_band", "year", "km_band"]:
        errors.groupby(f, observed=True).error.agg(["size", "mean"]).to_csv(OUT / f"errors_{f}.csv")
    errors.nlargest(10, "error")[FIELDS+["price","prediction","error"]].to_csv(OUT/"largest.csv", index=False)
    return models, table, predictions


def attribution(models, winner, test):
    x = test.sample(min(600, len(test)), random_state=42)
    model = models[winner]
    perm = permutation_importance(model, x[FIELDS], x.price, scoring="neg_mean_absolute_error",
                                  n_repeats=3, random_state=42)
    parts = explain(model, x[FIELDS].head(40))
    parts.to_csv(OUT/"local.csv", index=False)
    ranks = pd.DataFrame({"permutation_PKR": perm.importances_mean,
                          "CatBoost_importance": models["CatBoost"].feature_importances_,
                          "mean_abs_local_PKR": parts[FIELDS].abs().mean()}, index=FIELDS)
    for name in NAMES[:2]:
        encoder, estimator = models[name].steps[0][1], models[name][-1]
        values = estimator.coef_ if name == "Linear" else estimator.feature_importances_
        weights = pd.Series(values, index=encoder.get_feature_names_out())
        weights.to_csv(OUT / (name + "_weights.csv"))
        ranks[name] = [weights[weights.index.str.startswith("category__"+f+"_")].abs().sum()
                       if f in CAT else abs(weights["numeric__"+f]) for f in FIELDS]
    ranks = ranks.sort_values("permutation_PKR", ascending=False)
    ranks.to_csv(OUT/"importance.csv")
    return ranks, parts


def export(model, winner, train, test):
    pairs, configs = {}, {}
    for (make, vehicle), rows in train.groupby(["make", "model"]):
        pairs.setdefault(make, {})[vehicle] = len(rows)
        configs.setdefault(make, {})[vehicle] = [list(t) for t in rows[
            ["engine", "fuel", "transmission"]].drop_duplicates().itertuples(index=False, name=None)]
    schema = dict(fields=FIELDS, types=train[FIELDS].dtypes.astype(str).to_dict(),
                  categories={f: sorted(train[f].unique()) for f in CAT}, pairs=pairs, configs=configs,
                  ranges={f: [int(train[f].min()), int(train[f].max())] for f in NUM})
    save(MODELS/"feature_schema.json", schema)
    path = MODELS / ("trained.cbm" if winner == "CatBoost" else "trained.joblib")
    if winner == "CatBoost":
        model.save_model(str(path))
    else:
        joblib.dump(model, path, compress=3)
    env = {p: version(p) for p in ["numpy","pandas","scikit-learn","catboost","joblib","scipy","matplotlib","shap","requests"]}
    env["platform"] = platform.system()
    env["python"] = platform.python_version()
    save(OUT/"environment.json", env)
    meta = json.loads((OUT/"metrics.json").read_text())
    meta.update(file=path.name, sha256=digest(path), dataset=SHA, environment=env,
                schema="feature_schema.json", schema_sha256=digest(MODELS/"feature_schema.json"), parameters=model.get_params())
    save(MODELS/"model_metadata.json", meta)
    loaded, _ = load()
    np.testing.assert_allclose(loaded.predict(test[FIELDS]), model.predict(test[FIELDS]), atol=.01, rtol=0)
    return schema


if __name__ == "__main__":
    import nbformat
    from nbclient import NotebookClient
    path = Path("AxleWorth-Windows.ipynb")
    notebook = nbformat.read(path, as_version=4)
    NotebookClient(notebook, timeout=1200, kernel_name="python3").execute()
    nbformat.write(notebook, Path("notebook-runs") / path.name)

