# Evidence for the technical report

**AxleWorth · LLM-Assisted Used Car Price Prediction Using Machine Learning**  
Air University, Kharian Campus · Department of Computer Science · BS Cyber Security · BS-CYS-F24A  
Artificial Intelligence Lab · Fall 2026 · Amna Shahnawaz · 20 December 2026

## Study population

The question is how closely eight seller-supplied fields can reproduce historical Pakistani asking prices. [Talha Barkaat Ahmad's Kaggle dataset](https://www.kaggle.com/datasets/talhabarkaatahmad/pakistan-used-car-prices-2023) describes PakWheels listings, engine displacement in cc, mileage in km and price in PKR. The title references 2023. Neither the description nor the CSV establishes a collection interval. Model year spans 1990–2022. No live 2026 market feed, inflation adjustment, verified sale amounts, inspection, official appraisal or guaranteed resale value is available.

The source and derived samples are [CC BY-SA 4.0](https://creativecommons.org/licenses/by-sa/4.0/). Credit the creator, source, cleanup and adaptations when sharing. OpenAI Codex assisted with implementation and documentation. Retain that disclosure.

Original SHA-256 is `2d63885e4b6faaf3edf20d07c852981ee377c34bf12324101de10fb69bfbce8e`. The 77,878 × 14 file has 68 makes, 435 model labels, 465 observed pairs and 297 cities. Toyota leads with 24,910 ads. Lahore accounts for 16,674. No duplicate addref or exact duplicate rows occurred. Ignoring ID yields 388 repeated records. Considering only eight inputs gives 6,715 repeats beyond the first occurrence. Multiple ads can describe similar cars with different condition or prices.

## Decisions and possible bias

- Drop repeated IDs defensively. Trim whitespace. Preserve location labels because truncated names such as Abdul cannot be expanded reliably. A model label can occur under several makes. Accept only observed training pairs at inference. This checks support, not manufacturer authenticity.
- Missing year 4,779, engine 3, fuel 906 and price 583 overlap. Complete cases leave 71,955. Dropping incomplete rows may favor well-described cars. Never impute the target. The same eight inputs are mandatory at inference.
- Require whole years within observed limits, positive whole prices and 1–1,000,000 km. Raw engines range from 3 to 15,000. Retain 500–8,500 cc for this passenger-vehicle study. Removing 69 complete rows leaves 71,886. Unusual vehicles can be lost. The retained PKR 110,000–529,000,000 span includes a suspect Corolla maximum. No defensible correction was available. Extreme in-range entries such as 6,603 cc on a Roox can still distort estimates.
- Exclude addref because it identifies ads. Assembly is missing 53,689 times and has only one observed label. Body overlaps vehicle identity and lacks 8,904 entries. Color has 396 labels and 1,480 omissions. Registered identifies a registration location which can differ from the listing city. The four-field CatBoost ablation used Unknown for absent values and lowered validation MAE from PKR 412,387 to 408,660. This modest gain does not establish that each field is useless. Eight fields preserve the simpler form.
- Median cleaned price was PKR 2.7 million. Automatic and manual medians were 4.1 and 1.55 million. This comparison mixes different cars. Log price plots reveal both ordinary and extreme observations.

## Comparison

One seeded grouped split gives 57,547 training and 14,339 test rows. Groups use identical normalized eight-field values. Similar cars with different mileage or spelling may still cross partitions. Three training folds share the same grouping. Only mean validation MAE selects the eight-input winner. See [folds](../results/metrics/cv.csv) and [full test scores, MSE and batch timings](../results/metrics/comparison.csv).

|Model|Mean validation MAE|Test MAE|Test RMSE|R²|MAPE|
|---|---:|---:|---:|---:|---:|
|Linear|1,122,379|1,113,383|2,838,711|0.6559|53.58%|
|Random Forest|396,083|387,578|1,438,993|0.9116|11.33%|
|CatBoost|412,387|393,169|1,530,349|0.9000|10.63%|

The forest's mean fitting MAE was about PKR 323,469. The gap to validation suggests some overfitting. Trees can represent interactions between year and vehicle identity. The experiment did not isolate the reason for the lead. CatBoost had the lowest test MAPE. The linear baseline produced 1,244 nonpositive estimates. Retain them for honest evaluation. The interface rejects a nonfinite or nonpositive result.

## Where estimates fail

Forest MAE in PKR was about 153,496 for Suzuki and 519,124 for Toyota. Mehran averaged 89,050 versus Corolla at 346,785. Model year 2018 averaged 562,689 versus 449,461 for 2021. Up to 50,000 km averaged 503,867 versus 250,956 beyond 200,000 km. Above PKR 10 million the mean miss was 2,679,268 across 560 rows versus 121,500 across 2,043 rows up to a million. The BMW X7 listed at 95 million received about 18.79 million. Avoid generalizing from a single ad. Examine group sizes and vehicle mix in errors_*.csv.

Shuffling year raised sampled MAE by about 1.54 million and engine by 1.27 million. Forest split importance ranked engine first. These measures ask different questions. Permutations can create unrealistic cars. Local Tree SHAP effects sum with the baseline to the prediction. They describe model behavior without proving cause.

## Evidence boundary

Use the seven figures under results/figures and the executed notebook. Direct prediction MAE on 24 selected profiles is about PKR 308,520. Treat this separately from all 14,339 test rows. The remaining ten language cases test omissions and rejection. Before claiming live extraction performance include the actual model ID, case hash, failure and retry rates, exact matches, latency, usable count, assisted MAE and difference from direct predictions. A mock run supplies none of that evidence. Attach a hosted URL only after a verified deployment.

## Verified language results and presentation sequence

[Live benchmark and denominators](LLM_EVALUATION.md) are now available. Present the following sequence using the genuine plots in results/figures.

1. Explain the historical asking-price question and dataset provenance.
2. Show market.png, distributions.png and outliers.png. Discuss missing fields, mileage and extreme prices.
3. Explain the eight inputs, grouped split and training-only ablation.
4. Use comparison.png to explain the validation rule and the MAPE trade-off. Use residuals.png to illustrate the expensive tail.
5. Use importance.png to compare the effect of shuffling a feature, mean absolute SHAP and signed local effects.
6. Demonstrate a partial description, follow-up, explicit confirmation and historical valuation. Show the 3D camera controls separately from model inputs.
7. Report 24/24 reconstructions, 0/16 invented missing slots, 21/31 retries and the same PKR 308,520 matched MAE. Explain selection bias in the small language sample.
8. Close with reproducibility, source attribution, AI assistance and limitations. Include the Colab comparison and reserve public app claims for a verified deployment.

## Cross-platform evidence

See [the hosted comparison](FINAL_VERIFICATION.md) for the three models, runtime, split verification, paired estimates and archive checksum. Keep the two language evaluations separate. The Linear Regression difference exceeds the strict score threshold. The selected forest agrees on all 40 sampled predictions within one paisa.

## Publication evidence

[Public GitHub repository](https://github.com/Insane-arch/AxleWorth) · [Open the executed notebook in Colab](https://colab.research.google.com/github/Insane-arch/AxleWorth/blob/main/AxleWorth.ipynb) · [Public screenshots](screenshots/deployment/)

Cite the public notebook for the hosted CPU experiment and the [verification record](FINAL_VERIFICATION.md) for the clean checkout test. [Open AxleWorth](https://axleworth.streamlit.app/) for the separately verified Streamlit Community Cloud demo on Python 3.13.18. The public two-turn estimate agreed with manual entry at PKR 5,144,341. Keep the 34-case benchmark separate from this smoke test. The app limits extraction per session and process. Neither prevents all abuse. Use the [deployment guide](DEPLOYMENT_GUIDE.md) for exact limits and Cloud status.

## AxleWorth Intelligence · V2

The reviewed forest remains fixed. prepare_v2.py fits disposable forest copies only on the original three training folds. For 57,547 out-of-fold rows it computes absolute error divided by prediction and takes the higher empirical 90th percentile (0.222325). The interval multiplies the deployed prediction by one plus or minus this fraction with a zero floor. No held-out labels enter calibration. On the original 14,339 held-out rows coverage was 89.87%, mean width PKR 1,673,991 and median width PKR 1,214,972. This separate diagnostic reuses a previously examined test set. It is an empirical cross-validation band, without a formal split-conformal guarantee. Group sizes, distribution shifts and rare vehicles limit interpretation.

The deal screen measures (seller minus estimate) divided by estimate. Near means within 5%, a presentation convention. Check the interval and comparable ad prices alongside the difference. Maintenance, damage, trim, accident history and market changes are unobserved. What-if differences are associations.

The compressed derived market table retains eight features, recorded body label and historical asking price from 71,886 cleaned rows. No listing links or identifiers were added. Credit Talha Barkaat Ahmad and the [Kaggle source](https://www.kaggle.com/datasets/talhabarkaatahmad/pakistan-used-car-prices-2023), filtered and adapted under [CC BY-SA 4.0](https://creativecommons.org/licenses/by-sa/4.0/).
