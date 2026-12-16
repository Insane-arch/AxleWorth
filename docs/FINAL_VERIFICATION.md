# Release evidence · 16 December 2026

## Executed locally

- Windows, Python 3.13.17 in the existing .venv. pip check found no broken dependencies. The original 54 offline tests passed before changes. The expanded suite passed 57 tests including isolated notebook imports, viewer fallback, asset and secret rules and a mock partial failure in the language benchmark.
- Verified source hash, original counts, grouped split and three-fold separation. See REPORT_NOTES.md and results/metrics. No cleaning or estimator parameter changes were made.
- The standalone notebook ran 23 code cells across 26 sections. Execution through archive export took 435.5 seconds. The Windows kernel emitted event-loop and transport warnings. The PowerShell wrapper returned a nonzero status with stderr redirection. The notebook itself saved sequential execution counts, no cell errors, the final conclusion output and an intact archive. Verified CV, five test scores, importance and local contributions against the original outputs. Timings vary. The regenerated forest, schema and case fixture were byte-identical to the preserved copies. The notebook used offline mode locally. Its output is in notebook-runs/tmpfzk_919h and separate from the release archive.
- Model file SHA-256 is c47c0b2ae19753e6cd0d043cf0fc38fade7b7b9456a7576d5964184f35ce7984. The fitted pipeline includes category encoding and scaling. Reload assertions covered all 14,339 test rows. SHAP reconstruction tolerance is PKR 0.01.
- The separate live evaluation authenticated with Groq and processed the frozen suite. See LLM_EVALUATION.md for all denominators and retry caveats.
- Headless Edge checked four pages at 390, 768, 1366 and 1920 CSS pixels. The browser test used software WebGL, changed the rendered pixels by dragging and zooming and recovered the initial view on reset within rendering tolerance. A separate WebGL-disabled run showed the static fallback. No document overflow was detected. The 1366 run sent two live descriptions and verified gating at three and eight fields. All three other widths used manual entry. All four returned PKR 5,144,341 for the same example. These checks simulate phone and tablet dimensions. Physical device gestures and hardware GPU performance remain unverified.
- To repeat browser checks on Windows with Edge and Playwright installed, start the server and run `.\.venv\Scripts\python.exe tests/browser_demo.py --live`. Omit --live for a manual-only browser run.
- The 5,581,852-byte reviewed forest and the local Three.js bundle fit normal Git distribution. The viewer uses trusted iframe source and an embedded fallback. No external vehicle URL or static server route is required. Keep the MIT attribution with the renderer.
- No staged or tracked files were present at review. Git ignores local credentials, the original CSV and private per-case outputs. The scan compared content against the configured secret and credential patterns without printing values. Archives are checked against the source files and CRCs. Scan again immediately before publication.

## External checks still needed

The browser connector provided no authenticated Colab session. Follow COLAB_GUIDE.md and compare the resulting separate Colab ZIP before making a hosted-runtime claim. Linux x86-64 CPython 3.13 wheel resolution succeeded in a Windows pip dry run. No Linux runtime, Streamlit Cloud deployment, public GitHub repository, hosted asset policy or hosted URL was verified. No PDF or PowerPoint was generated.

## VS Code verification checkpoint

VS Code 1.147.0 reported Google.colab 0.9.7, ms-toolsai.jupyter 2025.9.1 and ms-python.python 2026.14.0. The extension manifest includes Upload to Colab and Download commands. The 26-section, 23-code-cell original retains Windows evidence. The separate 25-code-cell hosted working copy requires actual Google sign-in, CPU selection and diagnostic output. No hosted results are claimed. The desktop automation pipe was unavailable. See the [extension procedure](COLAB_GUIDE.md).

The new Edge pass confirmed the two-turn live valuation, manual agreement, all four page widths and WebGL fallback. The actual dashboard and orbit captures are in docs/screenshots. These local images do not establish Colab execution.

The final Windows preflight run passed 58 pytest cases in 30.74 seconds, including rejection of a ZIP lacking the hosted execution record. pip check found no broken requirements. The VS Code run copy is initially committed with cleared outputs. Review and scan any saved remote outputs before staging them. The working directory's other remote files remain ignored.
