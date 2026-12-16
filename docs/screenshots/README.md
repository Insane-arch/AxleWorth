# Evidence checklist

Use Win+Shift+S and save just the relevant VS Code region here. Exclude account menus, authentication prompts, tokens, private paths outside the project and secret files. The names below are targets. Only files present on disk have been captured.

|Filename|Capture point|
|---|---|
|01-colab-kernel.png|Connected Colab CPU kernel label and Resources before running|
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

If the live API is unavailable, label any manual demonstration accordingly and leave live-only evidence pending.
