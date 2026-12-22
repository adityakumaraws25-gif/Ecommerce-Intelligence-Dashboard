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
Create a separate GitHub repository with this folder's files and the reviewed aggregate JSON, then select `app.py` as the entry point on Streamlit Community Cloud. No database secrets are needed. Do not include local database scripts, credentials, backups or raw datasets in the deployment repository.

## Methodology and limitations
Metrics are independently computed for each year and all years; distinct customers cannot be summed across years. The public snapshot supports year selection only. The original local application supports year, month and customer state. The 2018 period is incomplete. Revenue is delivered merchandise price, excluding freight. Repeat customers are measured within the selected purchase period. Cohort follow-up uses the available historical data. The RFM-style segments are rule-based, not an ML model. The dashboard is not a live commercial service and does not demonstrate measured causal impacts.

[Original project](https://github.com/adityakumaraws25-gif/Ecommerce-Business-Intelligence)

## Data attribution
Source: [Brazilian E-Commerce Public Dataset by Olist](https://www.kaggle.com/datasets/olistbr/brazilian-ecommerce), licensed [CC BY-NC-SA 4.0](https://creativecommons.org/licenses/by-nc-sa/4.0/). The derived aggregate snapshot is shared under the same license for noncommercial educational use. The original data is not included. Changes: cleaned data, computed statistics and grouped summaries. No customer or order identifiers are included by design.
