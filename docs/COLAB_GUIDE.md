# Hosted Colab CPU in VS Code

The [primary notebook](../AxleWorth.ipynb) contains the hosted outputs. The [Windows notebook](../AxleWorth-Windows.ipynb) preserves the original local run. For a repeat, make a fresh copy of results/colab/AxleWorth.ipynb, clear its outputs and use a fresh CPU runtime. Keep earlier notebooks, archives and the deployment model separate.

## 1. Connect

- In VS Code open D:\AxleWorth. Ctrl+Shift+X opens Extensions. Check Google.colab, ms-toolsai.jupyter and ms-python.python. If missing, run `code --install-extension Google.colab`, `code --install-extension ms-toolsai.jupyter` or `code --install-extension ms-python.python` as needed, then reload the window.
- In the working copy click Select Kernel at top right, or the existing kernel name → Select Another Kernel → Colab → New Colab Server. Select CPU or no hardware accelerator. Complete Google's sign-in in your own browser and return to VS Code. If the picker shows a server name, check the Colab activity bar → Resources. Don't select a local .venv or enter a Jupyter URL. See the [official extension](https://marketplace.visualstudio.com/items?itemName=Google.colab) and [Google's server and file guide](https://github.com/googlecolab/colab-vscode/wiki/User-Guide).
- Run only the first code cell under section 04 with its triangle. Save with Ctrl+S. Capture screenshots 01 and 02. Check Linux, CPU, /content, Colab indicators, memory, disk, package versions and timestamp together with the kernel label. These checks alone cannot authenticate a provider. Stop if they disagree. Report the kernel label and any sanitized error. Never share account tokens or authentication screenshots.

## 2. Transfer and validate

Once the diagnostic is verified, run the second section 04 cell. It installs the study pins and creates a unique folder under /content/axleworth/notebook-runs. If a runtime has incompatible Python or preloaded packages, stop and review the version list. If a kernel restart is needed, reselect the same server, rerun diagnostics and setup, then verify files again. Do not repeatedly rerun training.

In local Explorer right-click **only** data/pakwheels_used_car_data_v02.csv → Upload to Colab. Select the same server if prompted. Refresh the Colab activity bar → Contents. Check /content/pakwheels_used_car_data_v02.csv. Do not upload the project folder or secrets. If the menu is missing, verify the extension and server connection. If necessary, open the folder as a trusted workspace only after reviewing the files. Google also documents Mount Google Drive to Server, but it requires separate authorization and is not needed here.

Run sections 05 and 06. Confirm shape (77878, 14) and SHA-256 2d63885e4b6faaf3edf20d07c852981ee377c34bf12324101de10fb69bfbce8e. The cell checks the column set and price availability. If any check fails, reacquire the exact source file. Do not change the expected digest. Continue sections 07–21 in order. Save regularly. Capture the numbered evidence in [the checklist](screenshots/README.md).

## 3. Language stage

Google's [compatibility notes](https://github.com/googlecolab/colab-vscode/wiki/Known-Issues-and-Workarounds) identify limitations in browser upload, download and userdata calls. This copy uses the extension's own file commands. It requires no browser widgets, JavaScript SHAP output, input() or Drive mount. Matplotlib writes PNGs displayed through IPython. The ordinary Colab options remain in the preserved original.

Section 22 tries the kernel's Jupyter password request. The December run verified the password field with Windows UI Automation before each submission. First type only the harmless word test. If characters are hidden and a second password box appears, enter the key privately in that box only. Never put it into chat, a notebook cell, terminal or screenshot. If the first input is visible, cancel or submit blank. If no prompt appears, interrupt the cell, set key to None in memory and continue offline. Record the blocker. The local TOML is never uploaded. The benchmark clears the key variable. Disconnect the kernel afterwards.

In section 23 run the two messages. Inspect 3/8, five null fields and no price, then 8/8. The confirmation condition records the eight reviewed Corolla values. Check them before executing the valuation cell. A changed profile needs a new review. Save the actual prediction and signed contributions. Offline mode is a labelled manual example. Section 24 uses 34 frozen cases, checks the fixture digest with normalized line endings and reuses a completed live evaluation in the same working directory. Run it once. Preserve all failed cases.

## 4. Export and review

Run sections 25 and 26. Save with Ctrl+S. In Colab → Contents refresh and expand axleworth → notebook-runs → the folder printed in section 25. Right-click AxleWorth-Colab-Results.zip → Download… and save to D:\AxleWorth\results\colab. The installed extension declares this command. The recorded run transferred the ZIP through temporary notebook output chunks, removed the transfer cell and verified the exact byte count and SHA-256 locally. If the menu is absent, refresh Contents and check the active server. Keep the runtime connected until the file is safe locally.

From the Windows project folder run `Get-FileHash .\results\colab\AxleWorth-Colab-Results.zip` and compare with section 25. Then run `.\.venv\Scripts\python.exe compare_colab.py`. Examine results/colab/comparison.json and the saved notebook. The comparison reads data from the archive without loading remote joblib code. It compares group membership, metrics, versions, sample predictions and SHAP. Different binary hashes or fit times across platforms alone do not indicate a methodology change. Resolve discrepancies before promoting the notebook. Keep the original Windows notebook backup, scan the new outputs and metadata and reopen the saved copy in VS Code before accepting it. Only then save a verified AxleWorth-Colab-Executed.ipynb and replace the primary notebook.
