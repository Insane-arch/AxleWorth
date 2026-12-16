# Release evidence · 16 December 2026

## Executed locally

- Windows, Python 3.13.17 in the existing .venv. pip check found no broken dependencies. The preflight included isolated notebook imports, viewer fallback, asset and secret rules and a mock partial failure in the language benchmark.
- Verified source hash, original counts, grouped split and three-fold separation. See REPORT_NOTES.md and results/metrics. No cleaning or estimator parameter changes were made.
- The standalone notebook ran 23 code cells across 26 sections. Execution through archive export took 435.5 seconds. The Windows kernel emitted event-loop and transport warnings. The PowerShell wrapper returned a nonzero status with stderr redirection. The notebook itself saved sequential execution counts, no cell errors, the final conclusion output and an intact archive. Verified CV, five test scores, importance and local contributions against the original outputs. Timings vary. The regenerated forest, schema and case fixture were byte-identical to the preserved copies. The notebook used offline mode locally. Its output is in notebook-runs/tmpfzk_919h and separate from the release archive.
- Model file SHA-256 is c47c0b2ae19753e6cd0d043cf0fc38fade7b7b9456a7576d5964184f35ce7984. The fitted pipeline includes category encoding and scaling. Reload assertions covered all 14,339 test rows. SHAP reconstruction tolerance is PKR 0.01.
- The separate live evaluation authenticated with Groq and processed the frozen suite. See LLM_EVALUATION.md for all denominators and retry caveats.
- Headless Edge checked four pages at 390, 768, 1366 and 1920 CSS pixels. The browser test used software WebGL, changed the rendered pixels by dragging and zooming and recovered the initial view on reset within rendering tolerance. A separate WebGL-disabled run showed the static fallback. No document overflow was detected. The 1366 run sent two live descriptions and verified gating at three and eight fields. All three other widths used manual entry. All four returned PKR 5,144,341 for the same example. These checks simulate phone and tablet dimensions. Physical device gestures and hardware GPU performance remain unverified.
- To repeat browser checks on Windows with Edge and Playwright installed, start the server and run `.\.venv\Scripts\python.exe tests/browser_demo.py --live`. Omit --live for a manual-only browser run.
- The 5,581,852-byte reviewed forest and the local Three.js bundle fit normal Git distribution. The viewer uses trusted iframe source and an embedded fallback. No external vehicle URL or static server route is required. Keep the MIT attribution with the renderer.

## Hosted Colab CPU verification

On 16 December 2026 VS Code ran [the notebook](../AxleWorth.ipynb) through Google Colab 0.9.7. Setup required a kernel restart for preloaded dependencies. The saved run has 26 sections, 25 code cells numbered 1 through 25 and no cell errors. The diagnostic at 08:32:41 UTC recorded Linux x86_64, Python 3.13.18, two CPU cores, 11.64 GiB available memory, 106.81 GiB free disk and no GPU. Time through export was 510 seconds including review and input waits. Pandas warned about an older optional bottleneck package. The study pins matched Windows.

The uploaded CSV had 77,878 rows, 14 columns and SHA-256 2d63885e4b6faaf3edf20d07c852981ee377c34bf12324101de10fb69bfbce8e. Cleaning left 71,886 rows. The feature schema, ordered identifiers of the 57,547 training and 14,339 test rows, and all three validation partitions matched Windows.

|Model|Colab CV MAE|Windows test MAE|Colab test MAE|Colab RMSE|R²|MAPE|
|---|---:|---:|---:|---:|---:|---:|
|Linear Regression|1,122,400.43|1,113,382.81|1,113,348.88|2,838,635.30|0.655923|53.58%|
|Random Forest|396,082.92|387,577.77|387,577.77|1,438,992.80|0.911579|11.33%|
|CatBoost|412,386.75|393,168.85|393,168.85|1,530,348.60|0.899996|10.63%|

Errors are in PKR. The [comparison](../results/colab/comparison.json) passed 14 of 15 checks. Running compare_colab.py returns a nonzero status because the original 1e-6 relative score tolerance flags Linear Regression. Its fold MAE differences were +32.14, +46.50 and −14.05 PKR. Its test MAE changed by −33.93 PKR (about −0.003%). Syntax tree comparison confirmed identical cleaning, split, estimator, CV and scoring functions. Full one-hot groups with an intercept introduce dependent columns. Numerical sensitivity in the sparse least-squares fit is plausible across platforms. The exact cause remains unproven. No tolerance or training settings changed.

Both runs selected Random Forest. All forest and CatBoost fold MAEs matched, including the supplemental CatBoost experiment. The maximum absolute difference over 40 forest predictions was 1.86e-9 PKR and the maximum hosted SHAP reconstruction error was 9.69e-8 PKR. The Linux model SHA-256 is 32bcb9a216a0de3763a34c22a5702ed10738cf42097f00ee0b59031666c612b7. The Windows deployment file remains unchanged.

The masked password field was checked first with harmless input. Only the credential entered the private prompt. The hosted two-turn Corolla demo withheld a price at 3/8 and produced PKR 5,144,340.97 after all eight reviewed values matched. The benchmark cleared its key variable. See [the live evaluation](LLM_EVALUATION.md).

The remote ZIP at results/colab/AxleWorth-Colab-Results.zip contains 29 files. Its 6,536,385 bytes transferred in 37 notebook output chunks. The temporary transfer cell was removed. Local CRC and SHA-256 checks matched the remote export (e7b8554a9db4f618e51b10dfc9f0b7181dc28b89add5c554541a2afce16b82c5). The archive and AxleWorth-Colab-Executed.ipynb are local copies. See [screenshots](screenshots/README.md).

## Release status

The Windows preflight passed 58 tests. The expanded suite checked both notebooks and passed all 59 tests in 16.44 seconds. The credential scan covered the Git index, notebook metadata and outputs, project logs and archive members with no matches. The original model, executed notebooks and historical measurements remain unchanged.

## Publication verification · 16 December 2026

[Public GitHub repository](https://github.com/Insane-arch/AxleWorth) · [Open the executed notebook in Colab](https://colab.research.google.com/github/Insane-arch/AxleWorth/blob/main/AxleWorth.ipynb) · [Public screenshots](screenshots/deployment/)

The public main branch first published at f5e28f49ab56eb9e16e68b2d34dba71f8f8ebaa7. Signed-out Edge rendered the GitHub repository, README images and notebook preview. Google Colab opened the notebook and displayed the recorded results. Anonymous downloads of the app, notebook, forest, model metadata, schema, viewer, Three.js and dashboard screenshot matched the Git blobs byte for byte.

The release suite passed 60 tests in 17.74 seconds including duplicate and session limit checks. A fresh clone ran locally on Windows with the existing Python 3.13 environment and a process-only credential. The clone had neither the dataset nor a private TOML file. The 1366 px run confirmed the 3/8 and 8/8 live flow, final valuation and SHAP. Manual entry at 390, 768 and 1920 px agreed at PKR 5,144,341 rounded. All four pages, orbit, zoom, reset and WebGL-disabled fallback passed. See [quota controls](DEPLOYMENT_GUIDE.md#public-extraction-limits).

## Streamlit Community Cloud

[Open AxleWorth](https://axleworth.streamlit.app/) · [Startup log](screenshots/deployment/05-cloud-startup.png) · [Public screenshots](screenshots/README.md#public-access)

On 16 December 2026 Community Cloud built Insane-arch/AxleWorth from main with app.py. Logs showed Python 3.13.18, installation from requirements.txt and Uvicorn startup. The two Groq settings were entered in private Cloud Secrets. Signed-out Edge loaded the Midnight Showroom and rendered the bundled Three.js sedan.

The public English description filled Toyota, Corolla and 2018. The Roman Urdu follow-up filled 1,600 cc, automatic, petrol, 85,000 km and Lahore. The app withheld calculation at 3/8 and again at 8/8 until confirmation. The displayed PKR 5,144,341 agrees with the reference PKR 5,144,340.97 rounded to whole rupees. SHAP displayed the baseline and eight signed effects. These interactive checks are separate from the frozen 34-case evaluation.

Valuation, Analytics, Market and System rendered at 390, 768, 1366 and 1920 CSS pixels without horizontal document overflow. Manual entry at the three other widths agreed with the live 1366 px flow. Browser tests compared rendered pixels after orbit, zoom and reset, and verified the static fallback with WebGL disabled. Physical touch and hardware GPU performance remain untested. Quota counters reset on new sessions or process restarts and cannot guarantee abuse prevention.

## AxleWorth Intelligence · V2

The local supplementary notebook reads saved evidence. No new hosted execution is claimed. The original hosted run and 34-case extraction study remain separate.

The 42 frozen cases include scripted profiles and one two-turn exchange. The first native-first run made 39 HTTP attempts and executed 13 cases. There were 26 final 429s. The revised hybrid run executed 40/42 with 40 correct routes and 40 exact argument sets (case-insensitive values). There were 28 local decisions and 14 provider cases, 17 HTTP attempts including three retries. Mean turn time was 0.966 s and median 0.173 s excluding deliberate spacing. Six of six incomplete cases requested clarification. Nineteen of nineteen numerical cases passed the forest, source row or aggregation checks. No unsupported numerical claim was detected in those checks. This is not a full semantic audit. The initial missing-information counter omitted failed calls. Inspect the per-case records for denominators.

Case 9 failed validation after HTTP 200. Case 32 hit a 429. Later deterministic handling for explicit city scenarios and complete records was tested separately. The saved scores were not rewritten. See results/intelligence for both runs.

Windows Streamlit AppTest timings include import through first render in a fresh process and one warm rerun. Baseline 6.95 s and 0.098 s, V2 5.41 s and 0.103 s. These single observations cannot establish a speedup. Medians over 30 warm local runs were 46.9 ms for one forest prediction without SHAP and 13.2 ms for a filtered historical search. Browser network and cloud cold starts vary.
