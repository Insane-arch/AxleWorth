# AxleWorth

**What did similar cars list for in Pakistan?** AxleWorth estimates a historical asking price in PKR from eight vehicle specifications. Describe a car in English or Roman Urdu, or fill in the form manually. Review the record before the Random Forest estimates a price.

**[Open AxleWorth](https://axleworth.streamlit.app/)** · [GitHub](https://github.com/Insane-arch/AxleWorth) · [Cloud verification](docs/FINAL_VERIFICATION.md#streamlit-community-cloud)

[![Open in Colab](https://colab.research.google.com/assets/colab-badge.svg)](https://colab.research.google.com/github/Insane-arch/AxleWorth/blob/main/AxleWorth.ipynb)
[Executed notebook](AxleWorth.ipynb) · [Study results](docs/FINAL_VERIFICATION.md) · [Setup guide](docs/DEPLOYMENT_GUIDE.md) · [Publication evidence](docs/screenshots/deployment/)

![Midnight Showroom valuation page with the graphite sedan and vehicle form](docs/screenshots/16-streamlit-dashboard.png)

## AxleWorth Intelligence

**Your personal automotive concierge.** Open AI Concierge in the sidebar. Ask “Mere paas 50 lakh ka budget hai. Automatic sedan chahiye.” or “Corolla aur Civic compare karo.” Complete a profile in English or Roman Urdu, ask about a seller quote, or transfer a validated record to Valuation for review. Start a fresh conversation for unrelated searches.

![Historical budget results](docs/screenshots/v2/budget.png)

Compare & Simulate accepts two or three profiles. Copy one and change a field to see the actual model difference. Check the seller's asking price, nearest historical advertisements and Tree SHAP. The showroom includes three illustrative bodies and four finishes. These controls do not affect prediction.

[Supplementary notebook](AxleWorth-Intelligence.ipynb) · [V2 evidence](docs/screenshots/v2/) · [42-case report](results/intelligence/evaluation.json)

The hybrid evaluation routed 40/42 correctly, including 28 local decisions and 14 requests sent to Groq across 17 attempts. One validation rejection and one rate limit remained in the measured run. The separate empirical 90% interval covered 89.87% of held-out rows. Neither benchmark guarantees results on new inputs.

## Try the Midnight Showroom

The public app runs on Streamlit Community Cloud with Python 3.13.18. See [the partial profile](docs/screenshots/deployment/08-incomplete.png), [reviewed fields](docs/screenshots/deployment/09-complete.png) and [SHAP explanation](docs/screenshots/deployment/11-shap.png). If extraction reaches its quota, enter the same fields manually.

1. Enter **Toyota Corolla 2018**. Extraction fills the make, model and year. Five fields remain blank and the valuation stays disabled.
2. Add **automatic petrol 1600cc, 85 hazar chali hai aur Lahore mein hai**. Review the engine displacement, transmission, fuel, mileage (85,000 km) and listing city.
3. Confirm all eight fields and calculate. The reviewed model estimates **PKR 5,144,340.97** for this example. Editing a field clears the result.

**Changing vehicles.** A complete description replaces the record. Choose **New valuation** before starting a different car with partial details. A follow-up can fill missing fields. If it conflicts, review the proposed values and choose **Apply corrections**, **Use as new vehicle** or **Discard message**. Changes clear the previous price and require fresh confirmation.

For example, “Mere paas Toyota Corolla 2018 hai, automatic petrol, 1800cc, 15 hazar km chali hai, Lahore mein.” sets the engine to 1,800 cc and the mileage to 15,000 km, even after a previous estimate.

Drag the procedural Three.js sedan or use the arrow keys. Zoom with + and − and reset with Home. A static illustration replaces the viewer when WebGL is unavailable. Analytics compares the models, Market charts the source listings, and System explains the pipeline.

<details>
<summary>See the rotated vehicle in the local browser test</summary>

![Graphite sedan after orbiting the camera](docs/screenshots/17-vehicle-orbit.png)
</details>

## How the estimate works

<img src="assets/architecture.svg" alt="Description, extraction, review, preprocessing, forest and SHAP" width="360">

Groq’s `openai/gpt-oss-20b` extracts stated attributes. Python checks the quoted evidence, units, supported categories and make/model pair. Manual entry skips Groq. The fitted preprocessing pipeline encodes the confirmed row and the forest predicts the asking price. Tree SHAP adds signed feature contributions to a baseline to reconstruct that prediction. The contributions describe the model and cannot establish cause.

## Study results

Cleaning retained 71,886 of 77,878 listings. Identical eight-field profiles stayed together across the 57,547 training and 14,339 held-out rows. Three grouped training folds selected Random Forest by lowest mean validation MAE. CatBoost achieved the lowest percentage error on the test set.

| Colab CPU model | CV MAE (PKR) | Test MAE (PKR) | Test RMSE (PKR) | Test R² | MAPE |
|---|---:|---:|---:|---:|---:|
| Linear Regression | 1,122,400 | 1,113,349 | 2,838,635 | 0.6559 | 53.58% |
| **Random Forest** | **396,083** | **387,578** | **1,438,993** | **0.9116** | 11.33% |
| CatBoost | 412,387 | 393,169 | 1,530,349 | 0.9000 | 10.63% |

Windows and Colab passed [14 of 15 comparison checks](results/colab/comparison.json). Linear Regression test MAE was PKR 33.93 lower on Colab, outside the original tolerance. Both platforms selected the same forest and agreed within one paisa on 40 sampled predictions.

**Frozen Groq benchmark.** All 34 cases met their expected outcomes. The 24 complete templated profiles yielded 192/192 correct fields (100% on this sample). Four partial profiles left all 16 absent slots blank. Three cases stopped locally and three unsupported profiles were rejected. Of 31 submitted prompts, 21 needed retries. Direct and assisted MAE both measured PKR 308,520.09 on the same 24 examples. [Benchmark scope and limitations](docs/LLM_EVALUATION.md)

The listings span model years 1990–2022. The collection interval is uncertain. Condition, trim, inflation, verified sale prices and live market demand are unavailable. **This estimate cannot establish a 2026 market value.**

## Run locally

Use Python 3.13. From the project directory in PowerShell run

```powershell
python -m venv .venv
.\.venv\Scripts\python.exe -m pip install -r requirements.txt
.\.venv\Scripts\python.exe -m streamlit run app.py
```

Open [localhost:8501](http://localhost:8501). The bundled model supports manual valuation without training, the source CSV or an API key.

For optional extraction, copy `.streamlit/secrets.toml.example` to the ignored `.streamlit/secrets.toml` and set `GROQ_API_KEY` privately. Keep `GROQ_MODEL` set to `openai/gpt-oss-20b`. Use Cloud Secrets on Community Cloud. Only send vehicle details. Each extraction can make three HTTP attempts. [Usage limits](docs/DEPLOYMENT_GUIDE.md#public-extraction-limits)

## Reproduce and test

Download the original v02 CSV from [Talha Barkaat Ahmad’s Pakistan Used Car Prices 2023](https://www.kaggle.com/datasets/talhabarkaatahmad/pakistan-used-car-prices-2023). Save it as `data/pakwheels_used_car_data_v02.csv` locally. On a fresh hosted runtime, upload the CSV to `/content` through the Files panel before section 05. Use [the VS Code guide](docs/COLAB_GUIDE.md) for the verified workflow. Work on a copy to preserve the saved outputs.

```powershell
.\.venv\Scripts\python.exe -m pip install -r requirements-dev.txt
.\.venv\Scripts\python.exe evaluate.py
.\.venv\Scripts\python.exe -m pytest -q
```

Evaluation regenerates ignored test fixtures and the local results ZIP. With a key configured it consumes Groq quota. Pytest uses mocked API responses. Optional `train.py` runs the [Windows notebook](AxleWorth-Windows.ipynb) under notebook-runs and leaves the deployment model intact.

## Project map

| Path | Purpose |
|---|---|
| `app.py`, `assets/` | Streamlit pages, charts, SVG illustrations and the [Three.js viewer](assets/3d/LICENSES.md) |
| `predictor.py`, `models/` | Schema validation, fitted pipeline, checksums and explanations |
| `llm_backend.py`, `evaluate.py` | Extraction, frozen cases and export |
| `train.py`, `charts.py`, `compare_colab.py` | Experiment, figures and cross-platform review |
| `results/`, `tests/`, [screenshots](docs/screenshots/README.md) | Metrics, regression tests and execution evidence |

**Air University, Kharian Campus** · Computer Science · BS Cyber Security · BS-CYS-F24A · Artificial Intelligence Lab · Fall 2026 · Amna Shahnawaz · due 20 December 2026

[Code walkthrough](docs/CODE_WALKTHROUGH.md) · [Viva preparation](docs/VIVA.md) · [Technical report notes](docs/REPORT_NOTES.md)

Source data and adapted samples, including notebook outputs, retain [CC BY-SA 4.0](https://creativecommons.org/licenses/by-sa/4.0/). Changes include whitespace cleanup, filtering, aggregation and templated descriptions. The original CSV is excluded. Three.js retains its MIT notice. No additional open-source license is granted for the project. OpenAI Codex assisted with implementation and documentation.
