# 🏦 European Bank Customer Retention Analytics

**Internship Project | European Central Bank | 2025**

A fully interactive Streamlit dashboard for analyzing customer churn, engagement behavior, and product utilization in European banking.

---

## 📊 Project Overview

This project investigates **what drives customer churn** in a European bank using behavioral and product-utilization data — going beyond demographics to uncover actionable retention insights.

**Dataset:** 10,000 customers | 14 variables | France, Germany, Spain

---

## 🔍 Key Findings

| Insight | Finding |
|---|---|
| Overall Churn Rate | 20.37% |
| Inactive High-Balance Churn | 32.77% 🚨 |
| 1-Product Churn | 27.71% |
| 2-Product Churn | 7.58% ✅ |
| Age 51-60 Churn | 56.21% 🚨 |
| Germany Churn | 32.44% |

---

## 🚀 How to Run

```bash
# 1. Clone this repository
git clone https://github.com/YOUR_USERNAME/european-bank-retention.git
cd european-bank-retention

# 2. Install dependencies
pip install -r requirements.txt

# 3. Run the app
streamlit run app.py
```

---

## 📁 File Structure

```
european-bank-retention/
│
├── app.py                        # Main Streamlit dashboard
├── European_Bank.csv             # Dataset (10,000 customers)
├── requirements.txt              # Python dependencies
└── README.md                     # This file
```

---

## 📋 Dashboard Tabs

| Tab | Content |
|---|---|
| 📊 Overview | Churn distribution, geography, gender, age group |
| 🎯 Engagement Analysis | Engagement profiles, RSI scoring, active vs inactive |
| 📦 Product Utilization | Product depth index, credit card stickiness |
| 🔍 Customer Segmentation | Tenure, credit score, high-value disengaged detector |
| 💡 Retention Strategy | Prioritized recommendations with live filters |

---

## 🛠️ Tech Stack

- **Python** — Data processing
- **Streamlit** — Web dashboard
- **Plotly** — Interactive charts
- **Pandas / NumPy** — Data analysis

---

## 👤 Author

Internship Student | European Central Bank Internship Programme | 2025
