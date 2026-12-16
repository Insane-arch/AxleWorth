import hashlib
import json
import re
from pathlib import Path

import numpy as np
import pandas as pd


FIELDS = "make model year engine transmission fuel mileage city".split()
NUM = ["year", "engine", "mileage"]
CAT = [f for f in FIELDS if f not in NUM]
MODELS = Path("models")
ALIASES = {"make": {"pak suzuki": "Suzuki", "toyota indus": "Toyota", "hunday": "Hyundai"},
           "model": {"corola": "Corolla", "wagon r": "Wagon", "wagonr": "Wagon",
                     "land cruiser": "Land", "civic reborn": "Civic"},
           "transmission": {"auto": "Automatic"}, "fuel": {"gasoline": "Petrol"},
           "city": {"lhr": "Lahore", "isb": "Islamabad", "khi": "Karachi"}}


def digest(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()


def number(field, value):
    pattern = r"(\d{1,3}(?:,\d{3})+|\d+)(\.\d+)?\s*([a-z]*)\s*(km|kilometres?|kilometers?)?"
    match = re.fullmatch(pattern, str(value).strip().lower())
    if not match:
        raise ValueError
    whole, decimal, unit, suffix = match.groups()
    factors = {"": 1}
    if field == "engine":
        factors.update(cc=1, l=1000, litres=1000, liter=1000, litre=1000, liters=1000)
    if field == "mileage":
        factors.update(k=1000, hazar=1000, hazaar=1000, lakh=100000, lac=100000,
                       km=1, kilometres=1, kilometers=1, kilometer=1, kilometre=1)
    if unit not in factors or (suffix and (field != "mileage" or factors[unit] == 1)):
        raise ValueError
    from decimal import Decimal
    result = Decimal(whole.replace(",", "") + (decimal or "")) * factors[unit]
    if result != int(result):
        raise ValueError
    return int(result)


def token(value):
    return re.sub(r"[\s-]+", "", str(value).casefold())


def validate(raw, schema):
    valid, issues = {}, {}
    for field in FIELDS:
        value = str(raw.get(field) or "").strip() if raw.get(field) != 0 else "0"
        if not value:
            issues[field] = "Missing"
        elif field in NUM:
            low, high = schema["ranges"][field]
            try:
                n = number(field, value)
                if not low <= n <= high:
                    raise ValueError
                valid[field] = n
            except ValueError:
                issues[field] = f"Check units or range {low:,} to {high:,}"
        else:
            value = ALIASES.get(field, {}).get(value.casefold(), value)
            matches = [v for v in schema["categories"][field] if token(v) == token(value)]
            if value in matches:
                valid[field] = value
            elif len(matches) == 1:
                valid[field] = matches[0]
            else:
                issues[field] = "Unsupported or ambiguous"
    if "make" in valid and "model" in valid:
        if valid["model"] not in schema["pairs"][valid["make"]]:
            valid.pop("model")
            issues["model"] = "Unsupported make and model combination"
    return valid, issues


def frame(raw, schema):
    values, issues = validate(raw, schema)
    if issues:
        raise ValueError("Check " + ", ".join(issues))
    return pd.DataFrame([values], columns=FIELDS)


def read_schema():
    meta = json.loads((MODELS / "model_metadata.json").read_text())
    path = MODELS / "feature_schema.json"
    if digest(path) != meta.get("schema_sha256"):
        raise ValueError("Schema checksum mismatch")
    return json.loads(path.read_text(encoding="utf8"))


def load():
    meta = json.loads((MODELS / "model_metadata.json").read_text())
    path = MODELS / meta["file"]
    if digest(path) != meta["sha256"]:
        raise ValueError("Model checksum mismatch")
    if path.suffix == ".cbm":
        from catboost import CatBoostRegressor
        model = CatBoostRegressor().load_model(str(path))
    else:
        import joblib
        model = joblib.load(path)
    return model, meta


def explain(model, x):
    from catboost import CatBoostRegressor, Pool
    if isinstance(model, CatBoostRegressor):
        parts = model.get_feature_importance(Pool(x, cat_features=CAT), type="ShapValues")
        np.testing.assert_allclose(parts.sum(axis=1), model.predict(x), atol=0.01, rtol=0)
        return pd.DataFrame(parts, columns=FIELDS + ["baseline"])
    encoder, regressor = model[0], model[-1]
    encoded = encoder.transform(x).toarray()
    if hasattr(regressor, "coef_"):
        values = encoded * regressor.coef_
        baseline = regressor.intercept_
    else:
        import shap
        explanation = shap.TreeExplainer(regressor)(encoded)
        values = explanation.values
        baseline = explanation.base_values.ravel()
    names = encoder.get_feature_names_out()
    parts = pd.DataFrame()
    for field in FIELDS:
        mask = (names == "numeric__" + field if field in NUM else
                np.char.startswith(names.astype(str), "category__" + field + "_"))
        parts[field] = values[:, mask].sum(axis=1)
    parts["baseline"] = baseline
    np.testing.assert_allclose(parts.sum(axis=1), model.predict(x), atol=.01, rtol=0)
    return parts


def quote(model, x):
    price = float(model.predict(x)[0])
    if not np.isfinite(price) or price <= 0:
        raise ValueError("No usable estimate for this profile.")
    return price, explain(model, x).iloc[0]

