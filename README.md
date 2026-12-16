# AxleWorth

**LLM-Assisted Used Car Price Prediction Using Machine Learning**  
Know the worth behind the wheels.

Air University, Kharian Campus · Computer Science · BS Cyber Security · BS-CYS-F24A  
Artificial Intelligence Lab · Fall 2026 · Amna Shahnawaz · due 20 December 2026

AxleWorth estimates **historical asking prices in PKR**. It has no live PakWheels feed, sale records, condition checks, inflation adjustment or official appraisal authority. A result cannot guarantee 2026 pricing or resale value. The source title says 2023, but the collection interval is undocumented.

## Run the showroom

From PowerShell in `D:\AxleWorth` with the existing Python 3.13 environment, run

```powershell
.\.venv\Scripts\python.exe -m pip install -r requirements-dev.txt
.\.venv\Scripts\python.exe -m streamlit run app.py --server.address 127.0.0.1
```

Open [the local app](http://127.0.0.1:8501). Enter Toyota, Corolla, 2018, 1.6L, Automatic, Petrol, 85 hazar km and Lahore in the labelled fields. Review the normalized summary, confirm and calculate. Edit any field to clear the result. Use Start over before describing a different car.

With a private key configured, try “Mere paas Toyota Corolla 2018 hai, Lahore mein.” Extract, review the four fields, then extract “automatic petrol, 1600cc, 85 hazar km chali hai.” The regression pipeline alone produces the estimate. See [API setup and evaluation](docs/LLM_EXPLANATION.md).

## Reproduce the study

Obtain the original v02 file from [Talha Barkaat Ahmad, Pakistan Used Car Prices 2023](https://www.kaggle.com/datasets/talhabarkaatahmad/pakistan-used-car-prices-2023). Save unchanged as `data/pakwheels_used_car_data_v02.csv`. The CSV is excluded from Git. Source data and adapted samples, including notebook outputs, are [CC BY-SA 4.0](https://creativecommons.org/licenses/by-sa/4.0/). Modifications include whitespace cleanup, filtering, aggregation and templated descriptions. Review the notebook outputs before sharing. Developed with OpenAI Codex assistance.

```powershell
.\.venv\Scripts\python.exe train.py
.\.venv\Scripts\python.exe evaluate.py
.\.venv\Scripts\python.exe -m pytest -q
```

The notebook is the primary academic deliverable. [AxleWorth.ipynb](AxleWorth.ipynb) contains the hosted run. Local training executes [AxleWorth-Windows.ipynb](AxleWorth-Windows.ipynb) and saves the rerun under notebook-runs. The reviewed deployment pipeline stays intact. The Windows notebook accepts an optional environment key. The separate evaluate.py command reads environment variables or the private Streamlit TOML and sends frozen cases when configured. It uses quota. Tests use mock HTTP and the local data and exports.

## Study results and app

Grouped training folds selected Random Forest with PKR 396,083 mean validation MAE. Test MAEs were PKR 1,113,383 for Linear Regression, 387,578 for Random Forest and 393,169 for CatBoost. The live Groq run reconstructed 24/24 complete profiles and left 16/16 absent slots empty. Direct and assisted MAE on those 24 were both PKR 308,520. Read [the actual denominators and caveats](docs/LLM_EVALUATION.md).

The app follows description → Groq JSON → Python checks → editable confirmation → fitted encoder and forest → historical price → SHAP. Analytics compares models and language results. Market covers historical observations. System explains the separate training path.

The [original WebGL concept](assets/3d/LICENSES.md) uses local Three.js. Drag horizontally, use arrow keys, zoom with + or − and reset with Home. The concept does not depict a specific listing. A flat illustration appears if WebGL is unavailable.

## Academic and release guides

- [VS Code hosted Colab CPU instructions](docs/COLAB_GUIDE.md) cover the separate results/colab/AxleWorth.ipynb working copy, extension transfers, masked input checks and evidence review. See [cross-platform results](docs/FINAL_VERIFICATION.md) for the measured differences. No local project modules are needed.
- [Walkthrough](docs/CODE_WALKTHROUGH.md), [viva](docs/VIVA.md) and [report notes](docs/REPORT_NOTES.md) explain the methodology.
- [Deployment](docs/DEPLOYMENT_GUIDE.md) covers private configuration and Cloud setup. Use app.py and Python 3.13 after approval. There is no verified public URL.
- [Verification](docs/FINAL_VERIFICATION.md) distinguishes executed checks from pending external steps.
