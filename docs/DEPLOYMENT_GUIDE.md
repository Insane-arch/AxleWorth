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

## GitHub and Community Cloud

Use [Insane-arch/AxleWorth](https://github.com/Insane-arch/AxleWorth), branch `main` and entry point `app.py`. The [Colab notebook](https://colab.research.google.com/github/Insane-arch/AxleWorth/blob/main/AxleWorth.ipynb) contains the executed outputs. Clone the repository before running the Windows commands above.

Select Python 3.13 in [Advanced settings](https://docs.streamlit.io/deploy/streamlit-community-cloud/deploy-your-app/deploy) and set GROQ_API_KEY and GROQ_MODEL in private Cloud Secrets. The root requirements.txt supplies the dependencies. The app needs the tracked models, assets, figures, metrics and language summary. No dataset upload or training is needed at startup. Check Cloud logs and verify both manual and assisted valuation in a signed-out browser after each release.

## Public extraction limits

Descriptions are limited to 800 characters. A session may start 10 extractions across all vehicle resets. Consecutive duplicate submissions are suppressed after normalization. A shared process allows 8 starts per rolling minute and 60 per rolling hour. Failed calls consume budget. Each start permits up to three HTTP attempts with a four-second connection timeout and 15-second read timeout. Manual entry remains available.

A new session resets the session counter. Process restarts and multiple replicas limit the shared cap’s effectiveness. Use a dedicated Groq project and key with provider-side limits for sustained public traffic. Disable the credential if usage is unexpected. Before each push scan the Git history, staged files, notebook outputs and screenshots. Keep private configuration, raw data, per-case files and ZIP archives outside Git.

## Publication checkpoint

See [the verification record](FINAL_VERIFICATION.md#publication-verification--16-december-2026) and [public captures](screenshots/deployment/). The public source was tested from a fresh local clone. [Open AxleWorth](https://axleworth.streamlit.app/) on Streamlit Community Cloud. The live deployment uses Insane-arch/AxleWorth, main, app.py, Python 3.13.18 and two private Cloud Secrets. The signed-out two-turn example and manual valuation agreed. Community Cloud can put idle apps to sleep. Streamlit's [deployment policy](https://docs.streamlit.io/deploy/streamlit-community-cloud/deploy-your-app/deploy) covers released Python versions receiving [security updates](https://devguide.python.org/versions/), including Python 3.13. The deployment selector offered 3.11, 3.12, 3.13 and 3.14. The build log confirmed Python 3.13.18.

## AxleWorth Intelligence · V2

Serve the same app.py with Python 3.13 and the existing pins. Include intelligence.py, showroom.py and results/intelligence. No source CSV is needed for serving. To rebuild only the market derivative and interval experiment run prepare_v2.py with the licensed original. The original deployment model stays read-only. Run tests/browser_v2.py with the app URL using Edge and Playwright in the development environment.

The concierge shares the session and process budgets with extraction, including local turns. Reset does not replenish them. Multiple workers, browser sessions and restarts limit enforcement. Use a separate provider project with hard quotas or authenticated access before sustained traffic. No server-side conversation database is created. For rollback, restore the tracked tree from v1.0-verified in a new reviewed commit on main. Preserve local secrets.
