# AxleWorth code walkthrough

Start with [the notebook](../AxleWorth.ipynb). The academic copy embeds the study functions so a student needs only the notebook and CSV. The application imports the corresponding Python modules. Keep both copies synchronized when changing methodology. The executed outputs and comparison checks are evidence for the current versions.

## Notebook map

Sections 01–03 introduce the problem and goals. Each row below explains the executable cell under that section.

|Section|What to follow|
|---|---|
|04|Detect Colab, install scientific pins there and create a new working directory. The timer starts before setup and includes time waiting for uploads.|
|05|Select one CSV source. Copy the file into this run so the original bytes stay unchanged.|
|06|Define the schema and checksum reader. Check package versions, columns, target and dimensions before printing a sample.|
|07|Loop over the five categorical fields and display common labels.|
|08|Compare quartiles and null counts before applying filters.|
|09|Count duplicate IDs, records and profiles separately. Inspect shared model names and unusual engine values.|
|10|Define cleaning and plotting functions. Apply filters in sequence and show four EDA panels including the mileage histogram.|
|11|Print mandatory inputs and optional comparison fields.|
|12|Define build to construct a fresh unfitted estimator for each fold.|
|13|Split group numbers into holdout and train. Reuse training folds. Inspect row counts.|
|14–16|Display linear and forest pipelines and CatBoost settings. These cells demonstrate the unfitted estimators.|
|17|Fit each fold, aggregate errors, freeze the winner, then quantify the four-field ablation.|
|18|Fit all three candidates on the full training portion and time predictions on the untouched groups.|
|19|Plot scores, predictions and residuals. Inspect errors by subgroup and the largest misses.|
|20|Compute permutation importance, raw weights and signed contributions. Add the first baseline and effects to reconstruct a prediction.|
|21|Export and reload only this run’s model. Check the full test batch within one paisa.|
|22|Define validation and HTTP functions. Verify the masked password prompt and supply an optional runtime credential.|
|23|Merge the two live messages and verify the eight reviewed fields before pricing. Offline mode uses a labelled fixture.|
|24|Build and freeze the cases, join prices locally by ad ID and compare valid assisted estimates against direct estimates on the same rows.|
|25|Record the runtime and demonstration, then checksum the exported ZIP.|
|26|Review overfitting gaps, top shuffled feature, final metrics and limitations.|

## train.py

Path builds portable paths. The top-level directory loop creates missing output folders. hashlib in predictor computes SHA-256. pandas represents listings as rows and named columns. NumPy provides numeric operations. JSON stores dictionaries and CSV stores tables. Running the file invokes NotebookClient with the Python kernel and a per-cell timeout of 1,200 seconds. The notebook is written after successful execution. Importing the module only defines the experiment and ensures directories exist.

**read, clean and describe.** read returns the original DataFrame. clean(raw) copies one record per addref, strips repeated whitespace and converts invalid numbers into missing values. Only mandatory columns and price enter dropna. The bounds loop filters progressively, records cumulative counts and converts whole values to integers. Additional fields get a constant Unknown label only for the comparison. Resetting the index simplifies positional selection. describe(raw, d, counts) writes the raw profile, cleaned cardinalities and step counts. save(path, data) serializes a dictionary. Changing the checksum bypasses an important provenance check. Investigate any change first.

**Grouping.** The essential lines are

```python
groups = d.groupby(FIELDS).ngroup()
folds = list(GroupKFold(3).split(train, groups=groups.iloc[train]))
```

GroupShuffleSplit first selects train and test positions with seed 42. Each distinct tuple gets one group number regardless of its price. A fold pair a,b contains positions inside train. The assertions map back through train[a] and train[b] to ensure no overlap. Reusing the list avoids exhausting a generator. *Aik jaisi specifications walay ads aik hi taraf rehte hain. Warna model ko imtihan ka sawaal pehle mil sakta hai.*

**build(name, extra=False)** returns a fresh estimator. CAT contains make, model, transmission, fuel and city. NUM contains year, engine and mileage. ColumnTransformer joins one-hot indicators and scaled numbers. StandardScaler uses training mean and standard deviation. OneHotEncoder learns categories during fit. Unseen categories map to an all-zero block during benchmarking. The public form uses stricter validation. Forest scaling is unnecessary mathematically but allows shared preprocessing.

- LinearRegression fits ŷ = b + Σwⱼxⱼ by least squares. A one-standard-deviation increase in mileage changes the fitted amount by about −223,420 PKR with other columns fixed. For two levels of one category subtract their weights. All levels plus an intercept make individual category offsets non-unique.
- The forest averages 32 bootstrap trees. Each split considers about 35% of encoded columns and reduces squared error. Depth 18 and at least two rows per leaf limit memorization. Four workers bound parallelism.
- CatBoost uses categorical names directly. Successive trees correct the ensemble under absolute loss. Depth seven limits complexity, 380 iterations set the tree budget and 0.12 shrinks each update. The extra run appends four fields solely to measure the change in validation error.

**validate_models(train, folds)** loops over configurations then fold pairs. Fit on a, predict both a and b, append one dictionary per fold and convert the list to a table. The key selection line is

```python
winner = cv.groupby("model").MAE.mean().loc[NAMES].idxmin()
```

Restricting to NAMES prevents the twelve-field experiment from silently changing the input contract. Using test results here would bias the final comparison.

**metrics(y, pred)** returns five scores. For e = y − ŷ, MAE = mean(|e|), MSE = mean(e²), RMSE = √MSE, R² = 1 − Σe² / Σ(y − mean(y))² and MAPE = 100 × mean(|e/y|). Positive prices make division valid. MSE uses squared rupees. R² can be negative. benchmark(train, test, winner) returns fitted estimators, a score table and predictions keyed by name. perf_counter times fit and prediction separately. pd.cut assigns price and mileage bands for analysis after prediction. Group means use absolute errors.

**attribution(models, winner, test)** shuffles each field three times on 600 sampled rows. With negative MAE scoring, original score minus shuffled score equals the increase in MAE. It explains 40 rows, saves individual signed weights and sums encoded forest importances or absolute linear weights by prefix. High-cardinality fields can accumulate larger totals. export(model, winner, train, test) derives categories, supported pairs, combinations and ranges only from training. Joblib includes the fitted encoder. A CatBoost winner would use CBM. The metadata links the schema and model by checksum. Reloading and comparing every test estimate with zero relative tolerance catches a missing preprocessing step.

## charts.py

Agg renders without a desktop display. market(raw, d) draws missingness and counts, distributions, 5,000 sampled points and Pearson correlations, then city medians and raw engine extremes. performance(test, table, predictions, cv, winner) highlights the selected bars and draws one column per estimator. The diagonal marks perfect prediction. Positive residuals indicate underestimates. Symmetric log axes allow negative values. importance(ranks, parts) contrasts global shuffling with one signed explanation. finish(fig, name) lays out, saves and closes each figure to release memory.

## predictor.py

FIELDS fixes the exact order. number(field, value) matches the entire string, checks grouped commas and unit suffixes and multiplies with Decimal. Fractional base units fail. token removes spacing and hyphens for comparison. validate(raw, schema) applies aliases, checks training limits and unique category matches, then rejects invalid make/model pairs. A missing entry has its own issue. frame rejects any remaining issue before constructing

```python
pd.DataFrame([values], columns=FIELDS)
```

The list creates one row. Column order prevents feature swaps. load checks the reviewed file digest before deserialization. read_schema independently checks its digest. Trust the original bundle as a whole because someone who replaces both payload and metadata can change both hashes.

quote(model, x) returns a positive finite price and one attribution row. explain transforms the row using the fitted encoder. TreeExplainer computes signed effects for encoded columns relative to the expected output. Prefix masks sum all indicators for each original field, including inactive indicators. The baseline is counted once. CatBoost uses native ShapValues and a linear model uses coefficient products. assert_allclose checks baseline plus effects within PKR 0.01. *Baseline se shuru karein. Har feature ka plus ya minus jorain to prediction milti hai.* A feature effect describes this model and reference population.

## llm_backend.py and evaluate.py

Read the [request and response trace](LLM_EXPLANATION.md). settings returns the key and configurable model ID. check_text can stop an ambiguous prompt before billing. unique receives JSON key/value pairs so repeated keys cannot silently overwrite earlier ones. parse(content, text) checks verbatim evidence and converts numeric spans. extract keeps the system instruction separate from user text. The retry loop changes response format only for recoverable generation errors.

freeze(test, schema) samples reproducibly and refuses a changed fixture. evaluate(cases, test, schema, key, model_id) joins labels locally by addref, records elapsed seconds and attempts, and distinguishes blocked, failed and valid responses. Without a key it saves offline.json. archive(report) selects the corresponding result, checks required files, writes a temporary ZIP, verifies entries, preserves a prior archive by hash and replaces the destination. The script entry point rebuilds the split without fitting.

## app.py and tests

Streamlit reruns the script on interaction. Session state holds one person's draft. The initial key loop preserves it across pages. changed clears confirmation and any previous estimate. reset removes the draft. After extraction, update_record replaces all eight fields for a complete message. A partial message with a conflict stays pending until the user chooses how to apply it. resolve_changes applies the proposed fields together. Calculation remains disabled during review. The dial shows len(valid). A warning flags fewer than 30 examples or an unfamiliar configuration. This threshold is a caution, never a confidence score. Only a confirmed complete row can reach quote. resources caches the trusted estimator across sessions. Restart after artifact replacement. read and chart load saved outputs. analytics separates live and direct evidence, market presents historical distributions and system explains the pipeline. CSS respects reduced motion. The seven local SVGs contain the logo, sedan, wheel, engine, two dials and architecture.

tests/test_llm.py uses pytest parameters and mocked HTTP responses to exercise units, hostile JSON, timeouts and fallback. tests/test_pipeline.py checks the real CSV, partition assertions, metrics, saved model, explanations, archive and SVG parsing. AppTest simulates edits, navigation, confirmation and follow-up calls. Mocking requests.post isolates network behavior while keeping real Python validation and prediction. Run from the root as described in the [deployment guide](DEPLOYMENT_GUIDE.md).

## Interactive preview and browser checks

app.py reads only the reviewed local HTML, JavaScript and SVG. showroom encodes the SVG in base64 and fills the two fixed template slots. Streamlit 1.68.0 embeds that document using [st.iframe](https://docs.streamlit.io/develop/api-reference/text/st.iframe). No customer input or API response enters the frame. Three.js is an MIT library. Its minified implementation is a dependency, separate from the student-written geometry.

In assets/3d/showroom.html, mesh places a shape and material at a 3D position. box and line create panels and curved details. sample interpolates height and width between body stations. skin connects neighboring cross-sections with two triangles per quad. Vertex normals determine surface lighting. Repeating positive and negative lateral coordinates produces both sides. Cylinders and toruses form wheels. The studio canvas is a reflection environment. The car itself consists of meshes. A perspective camera uses sine and cosine to orbit at constant radius. Zoom changes distance. A resize observer updates aspect ratio. Pointer capture keeps a drag attached to the canvas while pan-y preserves page scrolling. Draw only on input or resize. A lost context or missing library falls back to the illustration.

*Gaari ke points teen dimensions mein hain. Camera ghoomta hai, is liye peechay ka hissa bhi nazar aata hai.*

tests/browser_demo.py is an optional Edge integration test using Playwright and Pillow. Run it against the local server. It compares rendered pixels after rotation, zoom and reset, checks form gating and price consistency, visits four pages and disables WebGL to verify the fallback. Add --live explicitly to send two descriptions. It is separate from the offline pytest suite.

## VS Code hosted verification differences

Compared with the preserved Windows notebook, the hosted run adds one diagnostic cell to section 04 and separates review from confirmation in section 23. It began with 25 cleared code cells. The first cell reads an allowlist of indicator names, OS and resource details without printing environment values. The second installs pinned packages. Section 05 copies the extension upload. Section 06 checks data integrity before training. Section 13 hashes ordered ad IDs for the two partitions and three validation folds. Section 21 records actual predictions for the first 40 sampled explanation rows. Section 22 uses masked kernel input only after a harmless test. Section 23 merges supplied fields, preserving prior answers and missing slots. Confirmation is an explicit gate. Section 24 checks the fixed case set and avoids rebilling a completed run. Section 25 records execution.json inside the checked ZIP. The transfer used VS Code notebook output and a local SHA-256 check.

compare_colab.py uses pathlib and zipfile to read the downloaded study without extracting executable files. membership hashes ordered listing IDs. compare recreates the Windows split without fitting, predicts with the reviewed local model and compares the saved remote predictions. It checks the selected estimator against fold averages and examines score differences using relative tolerance 1e-6. SHAP sums must match their predictions within PKR 0.01. It writes comparison.json and flags any failed check. Inspect the actual kernel evidence separately.

*Editor laptop par hai, lekin Python Google ke server par chalti hai. Isi liye CSV alag upload hoti hai aur ZIP wapas download karni hoti hai.*

## AxleWorth Intelligence · V2

The sidebar selects Valuation, AI Concierge, Compare & Simulate, Analytics, Market or System. The original eight fields and prediction pipeline are unchanged. intelligence.py contains named tool schemas. Local parsing recognizes explicit filters. Otherwise Groq proposes one native function call. checked rejects extra fields and requires source substrings or an allowed topic. execute dispatches only known operations. The model cannot access files, arbitrary URLs, Python or SQL. Python renders numbers and curated automotive notes directly. The UI shows progress while waiting for the whole call, with no streaming of unvalidated arguments.

showroom.py holds eight turns in session memory. It separates conversation, pending corrections and the editable form. Transfer copies validated fields and clears the previous estimate. Copy a profile twice in Compare, change mileage and inspect the difference. SHAP on Compare is calculated on request. The nearest five records must match make and model. Distance adds absolute year gap divided by two, engine gap divided by 300 and mileage gap divided by 30,000, plus one per transmission, fuel or city mismatch. Zero is exact. Search filters on archived records are separate from this relaxed ranking. Body type uses only source labels. The procedure is heuristic.

*Pehle sawal se zaroori fields nikalti hain. Phir Python unhein check karta hai. Adhuri maloomat par qeemat nahin di jati. Nayi gaari ke liye chat saaf karein.*
