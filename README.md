# E-Commerce Business Intelligence & Customer Analytics
Public analytics portfolio by Aditya Kumar.

This application demonstrates sales, customer and fulfillment analysis of historical Olist marketplace transactions. It uses aggregated snapshots precomputed using Python and MySQL, and includes six dashboard pages. It does not need a database connection or a password.

## Run locally
Copy the approved exported `public_dashboard_data.json` file next to `app.py`, then:
```bash
pip install -r requirements.txt
python snapshot.py
python -m streamlit run app.py
```

## Deploy
Update the existing Ecommerce-Intelligence-Dashboard repository (main branch, app.py entry point) only after verifying the new snapshot and all dashboard pages locally. Keep the same Streamlit application and URL. No database secrets are needed. Do not include local database scripts, credentials, backups or raw datasets in the deployment repository.

## Methodology and limitations
Metrics are independently computed for all 1,456 combinations of purchase year, purchase month of year, and customer state. All selections include an All option; selecting a month without a year selects that calendar month across all years. Distinct customers, repeat counts and averages cannot be summed across slices. A specific year and month uses a daily trend; other selections use monthly trends. Empty selections are explicitly identified. Geographic concentration is omitted when a single state is selected. The 2018 period is incomplete. Revenue is delivered merchandise price, excluding freight. Repeat customers are measured within the selected purchase period. Cohort year and month refer to first delivered purchase within the chosen geography; follow-up uses the available historical data in that geography, not just the selected purchase period. The RFM-style segments are rule-based, not an ML model. The dashboard is not a live commercial service and does not demonstrate measured causal impacts.

[Original project](https://github.com/adityakumaraws25-gif/Ecommerce-Business-Intelligence)

## Data attribution
Source: [Brazilian E-Commerce Public Dataset by Olist](https://www.kaggle.com/datasets/olistbr/brazilian-ecommerce), licensed [CC BY-NC-SA 4.0](https://creativecommons.org/licenses/by-nc-sa/4.0/). The derived aggregate snapshot is shared under the same license for noncommercial educational use. The original data is not included. Changes: cleaned data, computed statistics and grouped summaries. No customer or order identifiers are included by design.

## Privacy scope
The public file contains aggregate results only, but narrowly filtered counts or revenue can describe very small groups in the already-public historical Olist dataset. This is not an anonymization or differential-privacy guarantee. Do not reuse this public export for confidential data without additional disclosure controls.
