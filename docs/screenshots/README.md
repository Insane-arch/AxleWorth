# Evidence checklist

The hosted captures show the VS Code notebook. Captures 01 and 15 include the connected CPU resources after execution. Screenshots 06–08 each show the same three-model results table. Long lines are horizontally clipped in VS Code. Use the saved notebook and [verification record](../FINAL_VERIFICATION.md) for full digests.

|Filename|Capture point|
|---|---|
|01-colab-kernel.png|Connected Colab CPU kernel label and Resources after execution|
|02-runtime.png|Section 04 first cell with diagnostic output|
|03-dataset.png|Section 06 shape, schema and checksum|
|04-eda.png|Section 10 labelled plots|
|05-split.png|Section 13 grouped split sizes and fold hashes|
|06-linear.png|Section 18 Linear row with metric headers|
|07-forest.png|Section 18 Forest row with metric headers|
|08-catboost.png|Section 18 CatBoost row with metric headers|
|09-comparison.png|Section 19 model comparison chart|
|10-predictions.png|Section 19 actual versus predicted plots|
|11-shap.png|Section 20 SHAP chart and signed contributions|
|12-extraction.png|Section 23 first message and extracted attributes after closing the password UI|
|13-missing.png|Section 23 five missing fields, no price and follow-up|
|14-valuation.png|Section 23 confirmed 8/8 estimate and SHAP sum|
|15-export.png|Section 25 ZIP path and checksum alongside the refreshed Contents view|
|16-streamlit-dashboard.png|Local browser test before orbit|
|17-vehicle-orbit.png|Local browser test after drag|
|18-pytest.png|VS Code terminal after running .\.venv\Scripts\python.exe -m pytest -q, with command and final summary visible|

## Public access

Signed-out Edge captured the [repository](deployment/01-repository.png), [README](deployment/02-readme.png), [GitHub notebook preview](deployment/03-github-notebook.png) and [Colab view](deployment/04-colab.png). The dashboard and orbit images above come from the local app.

[Live Streamlit application](https://axleworth.streamlit.app/) · [Cloud startup](deployment/05-cloud-startup.png)

| Public check | Evidence |
|---|---|
| Showroom | [Initial view](deployment/06-valuation.png) · [Orbit](deployment/07-orbit.png) · [Fallback](deployment/16-webgl-fallback.png) |
| English and Roman Urdu | [3/8](deployment/08-incomplete.png) · [8/8](deployment/09-complete.png) |
| Confirmed prediction | [Price](deployment/10-estimate.png) · [SHAP](deployment/11-shap.png) |
| Navigation | [Analytics](deployment/12-analytics.png) · [Market](deployment/13-market.png) · [System](deployment/14-system.png) |
| Responsive layout | [390 px viewport](deployment/15-mobile.png) |
