# From a sentence to one row

## Private setup

Generate a key in the [Groq console](https://console.groq.com/keys). In VS Code create `.streamlit/secrets.toml` locally from the example, replace the placeholder privately and save. Keep this file out of Git. Alternatively set GROQ_API_KEY in the process environment. GROQ_MODEL overrides the default. Restart the server. On Cloud enter the same TOML in Advanced settings. For VS Code follow the [masked prompt check](COLAB_GUIDE.md). Browser Colab Secrets are separate and are not assumed available through the extension. Never paste the key in a cell or a vehicle description.

[Groq lists the model](https://console.groq.com/docs/models) and [documents strict outputs](https://console.groq.com/docs/structured-outputs) for openai/gpt-oss-20b. Account access, availability and quota still need a real request. Choose a strict-schema model when changing the ID.

## Trace a request

1. Only clicking Extract calls `extract(text, key, model, stats)` in the app. A separate evaluation loop calls it on frozen descriptions. The optional stats dictionary counts attempts. Input longer than 800 characters, common instruction overrides, alternatives and detected conflicts stop before HTTP. Ask the person to restate one value. These filters are conservative and can reject ordinary prose.
2. The fixed system message limits the task to copying evidence in English or Roman Urdu. The separate user message contains the description. The key goes in the Authorization header. The model receives no price labels, prediction function or tools. Leave personal data out. Temperature zero reduces variation without guaranteeing identical responses.
3. The strict schema requires eight keys. Each value is a verbatim string or null. A string preserves units. For “2018 Toyota Corolla in Lahore” the intended intermediate response is

```json
{"make":"Toyota","model":"Corolla","year":"2018","engine":null,"transmission":null,"fuel":null,"mileage":null,"city":"Lahore"}
```

4. `parse` checks the response shape, duplicate keys, types, length and bounded substrings. A fabricated city fails. Bare engine or odometer numbers in prose become null because units are uncertain. The manual form labels bare integers as cc and km. Python converts 1.6L to 1600, 85k or 85 hazar km to 85000 and 1.2 lakh km to 120000. The displayed row uses integers.
5. `validate` returns two dictionaries. The first holds canonical fields, the second explains missing or invalid ones. The app asks about engine, transmission, fuel and mileage in this example. A complete extraction replaces the record. A partial follow-up fills gaps. If any supplied field conflicts, the entire message waits for a decision. Apply corrections keeps unspecified fields, Use as new vehicle clears them and Discard message restores the original draft. New valuation clears the draft and description without resetting the usage budget. Edits clear confirmation and price.
6. `frame` refuses incomplete rows. The saved model estimates PKR and SHAP explains it. *LLM sirf alfaaz se maloomat nikaalta hai. Qeemat trained regression model lagata hai. Jo baat likhi nahin, us ka andaza nahin lagana.*

A substring may still refer to the wrong field. A malicious message may evade keyword checks. There is no claim of perfect injection detection. The final review, closed schema, independent validation and absence of executable output limit the consequences.

## Failure and evaluation

Requests use four-second connection and fifteen-second read timeouts. Network failures, 429 and 5xx may retry within three total attempts. Numeric Retry-After is capped at five seconds. A recoverable schema generation failure or malformed success switches to JSON object mode under the same parser. Authentication and ordinary configuration errors stop immediately. Only status codes or a network warning reach application logs. Use manual entry during outages.

Run `.\.venv\Scripts\python.exe evaluate.py` from the root after training. The held-out case file is frozen before extraction. The first 24 profiles require supported categories and conveniently convertible units. They form a small, selected language benchmark. Four cases omit fields and six probe contradictions, ambiguity, instructions or invalid pairs. Use the README examples for development. Keep the frozen benchmark separate.

Read `results/live/evaluation.json` after a live run. Per-field and exact rates include all 24 complete prompts. Missing recognition checks the null pattern. Partial exactness checks the values too. Unsupported rejection requires an explicit invalid pair or category. Preflight blocks are reported separately from API failures. Validity, failure, latency and retry rates use attempted cases. Latency includes retries. Assisted MAE and mean absolute difference from direct predictions use usable predictions only. Always report their count. The offline JSON contains only a direct baseline. Mock HTTP responses test wiring and cannot establish extraction quality.

## Verified run and fair comparisons

See [live evaluation](LLM_EVALUATION.md) for the scored results. The matched baseline uses only rows with a valid assisted estimate. MAE_delta subtracts that baseline from assisted MAE. The absolute difference between two predictions is a separate quantity. Missing-slot hallucinations are counted on valid partial responses with a separate count of checked slots. A permanent HTTP failure stops further submissions and preserves not_attempted rows. The per-case file stays local. The aggregate summary can be included in the application repository.

## AxleWorth Intelligence · V2

The [Groq tool matrix](https://console.groq.com/docs/tool-use/overview) lists local function support for openai/gpt-oss-20b. One call per turn avoids parallel execution. A maximum of two HTTP attempts is allowed for concierge routing with 4 s connect and 18 s read timeouts. The server discards free text. General answers are limited to curated topics. Ambiguous or unsupported phrasing may require a reworded question. Verify the displayed filters. Use Clear conversation before changing search scope.

*Groq kaam chunta hai. Python asal data se hisaab karta hai. Purane ishtihar aaj ki sale nahin hain.* See tests/assistant_cases.json and the two saved reports. Running evaluate_intelligence.py consumes quota and replaces the local evaluation file. Archive old runs first.
