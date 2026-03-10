# 📊 SaaS Customer Churn & Revenue Analysis

> **🚧 Work in Progress — Dashboards are currently being updated.**

A end-to-end data analytics project analyzing customer churn patterns, revenue impact, and retention strategies for a SaaS business. Built using SQL, Python, and Excel.

---

## 📁 Project Structure

```
Saas-Churn-Analysis/
├── SaaS_Churn_Revenue_Analysis.xlsx   # Excel dashboards (Executive, Segmentation, Risk)
├── churn_analysis.sql                 # SQL queries for core metrics
├── churn_analysis_python.py           # Python analysis & visualizations
└── README.md
```

---

## 🎯 Objectives

- Analyze customer churn trends across subscription plans and regions
- Identify behavioral patterns associated with higher churn risk
- Calculate key SaaS metrics: MRR, CLV, and churn rate by segment
- Visualize churn drivers and revenue impact across three dashboards
- Provide data-driven recommendations to reduce churn

---

## 🔑 Key Findings

| Metric | Value |
|---|---|
| Overall Churn Rate | 38.7% |
| Active MRR | $141,345 |
| Revenue Lost to Churn | $62,810/month |
| Monthly Contract Churn | 47.1% |
| Annual Contract Churn | 28.2% |
| Highest Churn Plan | Starter (49.2%) |
| Lowest Churn Plan | Enterprise (19.6%) |

- **Monthly contracts churn 19pp higher** than annual — the single biggest retention lever
- **Low login frequency is the top behavioral predictor** of churn
- **Direct Sales produces the highest CLV** across all acquisition channels
- Customers submitting **4+ support tickets** show significantly elevated churn risk

---

## 🛠️ Tools Used

- **SQL** — Churn rates, MRR, CLV, window functions, segment ranking
- **Python** — Pandas, Matplotlib, data cleaning, visualizations, logistic regression
- **Excel** — Executive, Segmentation, and Risk Monitoring dashboards

---

## 📊 Dashboards

### 📋 Executive Dashboard
- Total customers, churn rate, MRR, revenue lost
- Churn by plan type, region, and contract type

### 🎯 Segmentation Dashboard
- CLV by acquisition channel
- Churn heatmap (Plan × Contract)
- Churn by customer tenure cohort

### ⚠️ Risk Monitoring Dashboard
- Low-usage and high-ticket customer flags
- Top 25 at-risk active customers (prioritized intervention list)
- Revenue at risk by activity segment

---

## 💡 Top Recommendations

1. **Annual Upsell Campaign** — Target monthly subscribers with discounts to switch to annual contracts
2. **Low-Usage Engagement Automation** — Trigger campaigns when login frequency drops below threshold
3. **Starter Plan Onboarding Overhaul** — Redesign onboarding to reduce 49.2% churn rate
4. **Proactive Support Intervention** — Reach out to customers with 3+ tickets in first 90 days
5. **Direct Sales Investment** — Reallocate budget toward the highest-CLV acquisition channel

---

## 🚧 In Progress

- [ ] Updating Excel dashboards with additional visualizations
- [ ] Logistic regression churn prediction model
- [ ] Power BI dashboard version
- [ ] Cohort retention heatmap

---

## 👤 Author

**Muhammad Aslam**  
[github.com/muhammad-aslam-repo](https://github.com/muhammad-aslam-repo)
