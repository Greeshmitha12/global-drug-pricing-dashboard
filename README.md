# Global Drug Pricing & Reimbursement Dashboard

An interactive Market Access analytics dashboard built with **Python, Streamlit, Pandas, and Plotly** comparing international drug prices, time-to-reimbursement, and HTA decision outcomes across 6 major markets (US, UK, Germany, France, Canada, Japan).

> *Note: Uses illustrative benchmark figures modeled on real-world HTA patterns for portfolio demonstration.*

## Key Features
- **Dynamic KPI Cards:** Average annual list price, estimated net price, time-to-reimbursement, and full recommendation rate.
- **Price Benchmarking:** Grouped bar charts (List vs. Net USD) and a relative Price Index heatmap vs. US list price (`US = 1.00`).
- **Access & Reimbursement:** Country-level approval-to-HTA delay and reimbursement status breakdown (`Recommended`, `Restricted`, `Not Recommended`).
- **Discount Scenario Simulator:** Interactive slider to model additional confidential rebates / Managed Entry Agreement (MEA) discounts and compare net-price parity vs. the US.
- **Comparison Matrix & Export:** Filterable data table with one-click CSV download.

## Tech Stack
- Python, Streamlit, Pandas, Plotly

## Run Locally
```bash
python -m venv venv
venv\Scripts\activate
pip install -r requirements.txt
streamlit run app.py