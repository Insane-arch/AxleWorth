# Live Groq benchmark · 16 December 2026

This run used evaluate.py and the privately configured openai/gpt-oss-20b. Authentication and the model listing returned HTTP 200. The frozen fixture SHA-256 was 5f61f95c99031455ef905c1c828147b47f8c3b048bc22625204423d1127756c7 before and after evaluation. Read [aggregate evidence](../results/live/summary.json) or the per-case results/live/evaluation.json inside the local ZIP. No prices or prediction labels entered the extraction prompt.

|Measure|Observed result|
|---|---|
|Make, model, year, engine|24/24 correct for each field|
|Transmission, fuel, mileage, city|24/24 correct for each field|
|All eight fields exact|24/24 complete profiles, 192/192 fields|
|Successful predictions|24/24 complete profiles|
|Correct partial record and missing pattern|4/4 incomplete prompts|
|Hallucinated absent slots|0/16 across four valid partial responses|
|Conflicting transmission, ambiguous engine, instruction override|1/1 each stopped locally before Groq|
|Invalid make/model or manufacturer|3/3 rejected after extraction|
|Final valid responses|31/31 submitted prompts, all strict JSON schema|
|Final API failures|0/31 submitted prompts|
|Retries|21/31 submitted prompts required a second attempt, 52 HTTP attempts total|
|Mean latency|4.935 seconds per submitted prompt including retries across 31 prompts|
|Direct MAE|PKR 308,520.09 across all 24 complete profiles|
|Matched direct and assisted MAE|PKR 308,520.09 each across 24 matched profiles|
|Assisted minus matched direct MAE|PKR 0.00 across those 24 profiles|

No final case failed. Cases 29–31 tested the local safeguards. They provide no evidence of how Groq alone would resist those prompts. The log preserves final HTTP status, attempt count, mode and elapsed time. It does not identify every intermediate retry cause. A successful final response does not imply every HTTP attempt succeeded.

The first 24 prompts come from supported held-out profiles with round mileage and engine quantities. Their language follows three templates and includes a manufacturer alias. The four incomplete cases deliberately omit the same four slots. There were no mismatched complete profiles from which to quantify the effect of a wrong attribute. Quantify both missed predictions and prediction differences on future runs. The tiny floating-point difference in direct predictions rounds to zero paisa.

These rates describe this small benchmark. They do not establish perfect extraction on unseen free-form language. The full regression test set has 14,339 rows with different coverage and difficulty. Its MAE is PKR 387,578. A separate two-message browser exercise confirmed the interactive follow-up path. During development one shorthand mileage phrase was missed before a prompt clarification. Development examples are excluded from the 34 scored cases.

## Remote evidence boundary

The 192/192 field result applies only to the 24 complete templated Windows cases. No separate hosted score is implied. For the VS Code run inspect execution.json and the live or offline file inside the downloaded ZIP. Never combine requests across these runs.
