# Viva practice

## Opening answer

AxleWorth estimates historical Pakistani used-car asking prices. A person can describe a car in English or Roman Urdu. Groq extracts quoted details, Python checks them and a person confirms the eight inputs. Random Forest learned the price relationship from historical ads. SHAP explains the estimate. I used OpenAI Codex for development assistance.

## Problem and data

**What is AI?** Computer methods that perform tasks involving perception, reasoning, language or decisions. Language extraction and learned valuation are two examples here.

**What is machine learning?** Learning patterns from examples. Supervised learning uses examples with known answers. Here the answer is listing price in PKR.

**Why regression?** Price is a number with meaningful differences. Classification would assign a category such as budget or premium.

**Which variables are independent and dependent?** Make, model, year, engine, transmission, fuel, mileage and city are predictors. Price is the dependent variable. Predictors can be correlated with each other.

**Why eight inputs?** They define the fitted schema and describe identity, age, powertrain, use and location. The four extra inputs reduced CatBoost validation MAE by about PKR 3,727. We accepted that trade-off for a shorter form. Eight fields cannot capture all condition or trim differences.

**What is categorical data?** Labels such as Petrol or Hybrid. One-hot encoding creates one indicator per known category. Python builds those columns internally. *User sirf aath cheezen batata hai. Encoder khud category ke columns banata hai.*

**Why exclude addref?** It identifies a listing. Its number has no dependable meaning for a new car.

**Why remove incomplete records?** A missing target cannot supervise regression. Complete inputs match the interface. Exclusion can bias the sample if missingness is systematic.

**How do duplicates differ?** IDs identify ads. Matching eight-field profiles may have different legitimate prices. Keep separate ads together in one partition.

**Did you delete luxury cars?** No price ceiling was applied. A passenger-engine scope excluded 69 complete rows. Some extreme prices and suspicious capacities remain.

## Experiment

**Why reserve a test set?** To estimate performance on unseen groups after choosing the algorithm. There were 57,547 training and 14,339 test rows.

**Why is the test fraction approximate?** The splitter chooses 20% of groups. Groups have unequal sizes. Seed 42 makes the selection repeatable.

**How does cross-validation work?** Split training groups into three folds. Fit on two and evaluate the third. Rotate and average the three MAEs. All algorithms use identical positions.

**What causes leakage?** Using test information during fitting or selection. An example is fitting the encoder on every row before splitting. *Test ki maloomat training mein chali jaye to natija zaroorat se zyada acha lag sakta hai.*

**What is overfitting?** Learning training details that fail to generalize. The forest's training MAE was about PKR 323k versus 396k during validation. Underfitting produces large errors even on training data, as a simple additive model can do.

**How does linear regression work?** It fits an intercept and weighted sum to minimize squared residuals. Numeric coefficients describe a one-standard-deviation change after scaling. It can predict a negative price.

**What does a tree learn?** A sequence of splits that reduce within-node error. A squared-error regression leaf predicts the mean training target in that leaf.

**Why a Random Forest?** Bootstrap samples and random feature subsets diversify trees. Averaging reduces sensitivity to a single tree. Our 32-tree forest won on mean validation MAE.

**How does boosting differ?** Boosted trees are sequential. Each new tree improves the existing prediction according to a loss. CatBoost supports categorical inputs and here minimizes absolute loss. Its learning rate is 0.12.

## Evaluation

**What is MAE?** The average size of a miss in rupees, ignoring direction. The forest's test MAE was about PKR 387,578.

**MSE and RMSE?** Square each error and average for MSE. Take the square root for RMSE in PKR. Big errors receive more weight. A few expensive vehicles help explain the gap to MAE.

**What does R² of 0.9116 mean?** Squared error was about 8.84% of the error from always predicting the test mean. It is not a percentage of correctly priced cars.

**What does MAPE measure?** Average absolute error relative to the true price, times 100. Zero targets make it undefined. CatBoost had the lowest test MAPE, while the selection rule used validation MAE.

**What is a residual?** Actual minus predicted. Positive means the estimate was low.

**What is feature importance?** A global measure of model reliance. Forest split gains favor engine. Shuffling year raised sample MAE most. Different methods can rank differently.

**What is SHAP?** It allocates the difference between an expected output and an individual prediction across features. Sum all indicators belonging to each field. Baseline plus eight signed effects must match the estimate within one paisa. Correlation complicates interpretation and no causal effect follows.

## Language and release

**What is an LLM?** A large neural language model trained to process and generate text. Here it extracts evidence. The separate regression model estimates the price.

**What does the Groq API do?** It accepts an authenticated HTTPS request and returns the model response. The credential stays in private configuration. Manual entry works without it.

**What are prompts and JSON?** A system prompt defines extraction rules. The user prompt contains untrusted text. JSON represents named fields and nulls in a machine-readable object.

**Why validate strict JSON?** A schema controls structure. A valid string can still be the wrong city. Check source evidence, units, training limits and supported combinations. Refuse Honda Corolla.

**What if only four fields are present?** Show 4/8 and ask about the other four. Preserve earlier answers. *Khali field zero nahin hoti.* Confirmation and eight valid fields are both required.

**How would you measure the language stage?** Compare reconstructed fields with frozen profiles, count failed requests, then compare direct and assisted predictions on usable cases. Mocks only demonstrate the code path.

**What is serialization?** Saving a fitted pipeline for reuse. Verify the file hash and compare reloaded predictions. Loading an untrusted joblib file can execute code.

**Why Streamlit?** Python widgets rerun the script. Session state preserves the draft. Resource caching reuses the model. The extraction button limits API calls.

**How does deployment work?** Cloud reads app.py and requirements.txt from the approved repository. Select Python 3.13 and add private secrets in settings. Verify the hosted app before giving a URL.

**Can this price a car today?** It estimates historical listing patterns. We lack verified sale amounts, collection dates, condition, future demand and live market updates. Current valuation would require recent representative data and a time-based evaluation.

## Final demonstration

**Why PakWheels listings?** They provide real Pakistani ad prices with vehicle attributes, useful for supervised regression. They have incomplete fields and no verified transaction prices.

**How can a perfect extraction result coexist with a price error?** All 24 templated profiles were reconstructed, but their asking prices still differ from the forest estimates. The language layer preserves the model’s inputs. It cannot eliminate regression error.

**How do we prevent hallucinations?** Ask for literal spans or null, check evidence and units, reject unsupported pairs and require confirmation. Sixteen omitted slots remained empty in four cases. That is limited evidence.

**How do rate limits affect the demo?** Temporary failures can retry up to three total attempts with capped waiting. A permanent authorization error stops further requests in the batch. Manual entry remains available. We observed 21 retried cases out of 31 submitted.

**Why run in Colab?** A lecturer can retrain from the notebook and original CSV on a CPU. Each run gets its own model directory. *Har run alag folder mein hai, is liye purana model mehfooz hai.*

**How is the car genuinely 3D?** We connect transverse sections into triangles. Normals control reflected light. The perspective camera orbits the mesh using sine and cosine. WebGL draws the scene. A still SVG is available if rendering fails. It never supplies model features.

**What would improve the study?** Collect recent listings with dates and trim, compare time-based validation and test a larger set of independent conversational prompts with spelling errors and changing answers.

## Hosted CPU verification

**Where does the code execute?** VS Code edits the local file. The selected hosted Colab kernel executes the cells on Google infrastructure. The kernel label, diagnostic output, remote file tree and exported execution record form the evidence.

**Why hash group membership?** Equal row counts alone can hide a different split. Hashing ordered listing IDs checks which rows entered each partition and validation fold.

**Why compare estimates across platforms?** The same model can serialize differently on different platforms. We compare validation decisions, errors, sample estimates and SHAP sums.

**Why is this regression?** An error of PKR 10,000 differs from one of PKR 1,000,000. The target is continuous. The language model supplies evidence for eight fields. The fitted forest maps those fields to a numeric estimate.

## Public demonstration

[Public GitHub repository](https://github.com/Insane-arch/AxleWorth) · [Open the executed notebook in Colab](https://colab.research.google.com/github/Insane-arch/AxleWorth/blob/main/AxleWorth.ipynb) · [Public screenshots](screenshots/deployment/)

**Can a reviewer inspect the study without paying for API calls?** Open the saved notebook outputs or run the app manually. The fitted model and local Three.js bundle are included. Live extraction needs a private key.

**Why cap requests twice?** Session limits discourage repeated submissions by one visitor. Shared limits protect the running process across visitors. New sessions and process restarts can reset these counters. Provider controls remain necessary. [Open AxleWorth](https://axleworth.streamlit.app/) on Streamlit Community Cloud (Python 3.13.18). The [public test](FINAL_VERIFICATION.md#streamlit-community-cloud) checked all four pages and the two-message valuation. Show the saved screenshots if the app is asleep or the API is limited.

## AxleWorth Intelligence · V2

**Who decides the price?** The verified Random Forest. *Groq sawal samajhta hai, forest qeemat ka andaza lagata hai.*

**Why can two cars have different estimates?** Their confirmed specifications differ. SHAP decomposes the prediction. A simulated difference cannot prove causation.

**Is the interval guaranteed?** No. *Purane test data par taqreeban nabbe feesad qeematain is had mein theen.* Rare combinations can have different error rates.

**What failed?** A city change and a complete Roman Urdu prompt failed in the hybrid run. The saved benchmark includes both failures. The source listings describe historical asking prices only.
