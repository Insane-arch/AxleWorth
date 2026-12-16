# Reproduce and deploy AxleWorth

## Windows

Use Python 3.13.17 in the existing environment. From PowerShell run

```powershell
Set-Location D:\AxleWorth
.\.venv\Scripts\python.exe -V
.\.venv\Scripts\python.exe -m pip install -r requirements-dev.txt
.\.venv\Scripts\python.exe -m pip check
.\.venv\Scripts\python.exe train.py
.\.venv\Scripts\python.exe evaluate.py
.\.venv\Scripts\python.exe -m pytest -q
.\.venv\Scripts\python.exe -m streamlit run app.py --server.address 127.0.0.1
```

Training, evaluation and tests need the original CSV under data. Skip all three to serve the reviewed export. Stop the app before replacing the bundle. The notebook reads environment keys locally. The evaluation script also reads the [private TOML](LLM_EXPLANATION.md). A configured key enables network evaluation and consumes quota. Run evaluate.py before pytest on a fresh checkout to regenerate ignored examples and the local ZIP. The reviewed app bundle remains independent of notebook-runs. Keep aggregate summary.json for deployed analytics. Per-case evaluation.json is private by default.

Open http://127.0.0.1:8501 and try the README example. Check all four pages. Remove one value and verify that calculation becomes unavailable. Check startup from a second PowerShell window with `Invoke-RestMethod http://127.0.0.1:8501/_stcore/health`. Stop with Ctrl+C.

## Colab

Use [the VS Code extension guide](COLAB_GUIDE.md). After a successful remote run, download AxleWorth-Colab-Results.zip to results/colab and compare it with compare_colab.py. Keep it separate from the reviewed Windows archive.

On Windows place it in a **new** directory and run `py -3.13 -m zipfile -t AxleWorth-Colab-Results.zip` there. Extract with `Expand-Archive -LiteralPath .\AxleWorth-Colab-Results.zip -DestinationPath .\review` to a fresh folder. Inspect environment.json, case and source checksums, metrics, both artifact hashes and all expected files. Review provenance before loading any joblib file. CRC and SHA checks detect accidental changes but cannot authenticate an unknown author. Keep local verified outputs separate until comparison succeeds. No Drive sync is required.

## GitHub after approval

The app reads local models, figures, assets and summaries. Keep the files in one revision. The raw CSV, frozen private cases, largest individual errors, per-case API results, secrets, logs and ZIPs are ignored. A fresh checkout regenerates ignored fixtures during training. Notebook outputs still include sample rows. Review redistribution and attribution before any publication. Retain the CC BY-SA notice in README.

Create an empty **private** GitHub repository named AxleWorth after approval. Leave its initialization options unchecked. With Git authenticated and the project root selected, stage only reviewed paths.

```powershell
git status --short
git add .gitattributes .gitignore .streamlit/config.toml .streamlit/secrets.toml.example README.md AxleWorth.ipynb AxleWorth-Windows.ipynb compare_colab.py app.py train.py predictor.py evaluate.py charts.py llm_backend.py requirements.txt requirements-dev.txt assets docs models results tests
git diff --cached --stat
git diff --cached --check
git check-ignore .streamlit/secrets.toml .env data/pakwheels_used_car_data_v02.csv
git grep --cached -IlE 'gsk_[[:alnum:]_-]{16,}|github_pat_[[:alnum:]_]{16,}|ghp_[[:alnum:]]{20,}|BEGIN (RSA |EC )?PRIVATE KEY|sk-(proj-)?[[:alnum:]_-]{32,}'
```

Inspect the staged paths and contents including notebook outputs in VS Code. The grep prints filenames only. Exit code 1 means no matches. Investigate every match or scan error privately. Remove any actual secret from staging and revoke it if exposed. Repeat the scan before every push and review any existing history. After review and approval, replace YOUR_ACCOUNT with your GitHub username and run

```powershell
git commit -m "Add AxleWorth training study and Streamlit showroom"
git branch -M main
git remote -v
git remote add origin https://github.com/YOUR_ACCOUNT/AxleWorth.git
git push -u origin main
```

Skip adding origin if it already points to the intended repository. Stop if it points elsewhere. Never force a push. Keep a private repository private unless public sharing has been explicitly authorized.

## Streamlit Community Cloud after approval

1. Sign in at [Community Cloud](https://share.streamlit.io/), connect the approved GitHub account and grant the required repository access.
2. Choose Create app and select the GitHub deployment option. Choose YOUR_ACCOUNT/AxleWorth, branch main and main file app.py.
3. In [Advanced settings](https://docs.streamlit.io/deploy/streamlit-community-cloud/deploy-your-app/deploy) explicitly select Python **3.13**. Paste the private TOML values into Secrets if using Groq. Keep the example free of credentials. Check visibility with the owner before deployment.
4. Deploy after approval. Inspect build logs for the Python version and installed pins. The root requirements.txt drives installation. No CSV or notebook execution is needed for inference.
5. Test manual entry, a partial extraction, Roman Urdu follow-up, edit invalidation, SHAP, four sections and phone width. Verify the hosted result against the same local profile. Record the actual URL and date only after checking it.

The Windows run and Linux x86-64 wheel resolution are separate checks. A dry run cannot verify Cloud resource limits, cold-start behavior or a live key. If loading fails, verify the selected Python version, matching library pins, Git binary handling and exact bundle hashes. Restore a trusted matching revision instead of disabling integrity checks.
