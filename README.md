# Sovereign debt sustainability analysis

![CI](https://github.com/narasimhamungi/sovereign-debt-sustainability/actions/workflows/ci.yml/badge.svg)

Public debt dynamics for a sovereign: the debt-to-GDP projection with a foreign-currency share, the standard decomposition of each year's change, one-standard-deviation shocks, and a fan chart that keeps the historical co-movement of the shocks. The model is checked line by line against a published IMF debt-decomposition table for Costa Rica.

> The shipped example, "Country H", is **hypothetical**: synthetic history and projections, not a real country. This is not the IMF's or any rating agency's model, and not a rating.

[![One-page overview](docs/overview.png)](docs/overview.pdf)

## Checked against the IMF (Costa Rica, Country Report 24/359)

| Check | Result |
|---|---|
| Transcription (contributions add up) | Pass every year |
| Automatic dynamics rebuilt from the report's memo items | Pass every year (±0.05 pp to 2029; -0.24 pp by 2033) |
| Report's residual explains the remaining path gap | Fail: the model already matches the path without it |
| Model debt path vs the IMF's, nothing fitted | Within 0.28 pp of GDP, 2024-2033 |

The gap in the extended-projection years comes from the report's real-interest line, which is higher than its
published effective rate implies; the table alone does not say why. Details: [`docs/validation.md`](docs/validation.md).

## What the hypothetical example shows

On Country H, the final-year p10-p90 range is 25.2 pp of GDP with shocks drawn jointly and 14.4 pp with each
variable drawn independently. The synthetic history was **built** with strong co-movement (growth and the primary
balance correlate at 0.91), so this demonstrates the mechanism, not a fact about any country: when recessions bring
weaker primary balances and depreciation at the same time, independent draws understate the tail.

Full output: [`outputs/summary.md`](outputs/summary.md).

## What is in it

- Projection with domestic and foreign-currency debt, an exchange-rate term and other flows, and the decomposition of each year's change into primary deficit, real interest rate, real growth, exchange rate and other flows.
- A second implementation in levels (separate currency stocks, nominal GDP) that agrees with the ratio form to 1e-12 across random inputs (Hypothesis property tests).
- Deterministic one-standard-deviation shocks to growth, the interest rate, the primary balance and the exchange rate, alone and combined.
- A fan chart from historical shocks drawn **jointly** (bootstrap of whole years, or multivariate normal with the historical covariance), with independent draws alongside for comparison.
- A reconciliation tool for a transcribed published table: a transcription check, automatic dynamics rebuilt from the memo items, and the path with the report's residual carried rather than fitted.
- Model specification, limitations and test plan in [`docs/`](docs/); 21 pytest tests and CI.

## Run it

```bash
pip install -e ".[test]"
python -m pytest
sovereign-dsa-lab run --config examples/country_h_hypothetical.json --out outputs
sovereign-dsa-lab reconcile --benchmark benchmarks/costa_rica_pfa_2024.csv --out outputs/reconciliation_costa_rica_pfa_2024.md
python scripts/build_overview.py      # the one-page overview in docs/
```
