# 08. Project Milestones

| Milestone | Scope & Key Activities | Key Files / Modules | Status |
|---|---|---|---|
| **Milestone 1 – Dataset Understanding** | Load CSV with Pandas, display first 10 rows as sample preview, document all 12 columns, data types, and business meanings | `backend/preprocessing/data_loading.py`, `documentation/04_Dataset_Documentation.md`, `GET /api/schema` | Completed |
| **Milestone 2 – Business Requirements** | Project overview, business information, functional/non-functional requirements, business problems, objectives, and analysis questions | `documentation/01_Project_Overview.md`, `02_Business_Requirements.md`, `03_Business_Problems.md` | Completed |
| **Milestone 3 – Data Preprocessing** | Missing value audit & imputation, duplicate record removal, dtype conversion, spelling/category normalization, IQR/Z-score outlier investigation, standardization, and feature engineering | `backend/preprocessing/data_cleaning.py`, `data_validation.py`, `data_transformation.py`, `GET /api/preprocessing` | Completed |
| **Milestone 4 – Exploratory & Domain Analysis** | Sales, customer, product category, regional, and delivery SLA analysis across 100% of records | `backend/analysis/*.py` | Completed |
| **Milestone 5 – Flask REST API** | Endpoints for health, status, schema, preprocessing audit, upload, pipeline execution, filtering, pagination, and CSV export | `backend/app.py`, `backend/api/dashboard_api.py` | Completed |
| **Milestone 6 – Interactive Dashboard** | Responsive UI with filters, 8 KPI cards, 7 Chart.js visualizations, preprocessing audit, 10-row sample preview, and full record browser | `frontend/index.html`, `css/style.css`, `js/*.js` | Completed |
| **Milestone 7 – Integration & Testing** | Connect frontend with backend, validate dashboard math against Pandas, fix UI/test issues, and run automated unit + integration tests | `tests/test_ecommerce_analytics.py`, `frontend/js/dashboard.js` | Completed |
| **Milestone 8 – Reporting & Documentation** | Interactive Chart.js + Pillow PNG visualizations, business insights, actionable recommendations, final analytical report, and technical docs (`01–08`) | `reports/analysis_report.md`, `reports/business_insights.md`, `reports/charts/`, `documentation/*`, `README.md` | Completed |
