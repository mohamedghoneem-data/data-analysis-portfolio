# Mohamed Ghoneem — Data Analyst

SQL · Power BI · DAX · Power Query · Advanced Excel · Python (pandas, scikit-learn, matplotlib)

Mansoura, Egypt · [LinkedIn](https://www.linkedin.com/in/mohamedghoneem) · [Kaggle](https://www.kaggle.com/mghoneem)

**Portfolio page: https://mohamedghoneem-data.github.io/data-analysis-portfolio/**

---

I build analytics the way a small team would: clean the data with written rules, model it in SQL, analyse it in Python, and put a dashboard on top so every number can be traced back to a query.

## Projects

| Project | What it is | Tools |
| --- | --- | --- |
| [Customer Churn](projects/customer-churn/) | End-to-end analysis I worked through on the public IBM Telco dataset: cleaning with written rules, a working SQL star schema and queries, a working Python model with its real outputs, and a Power BI build guide (DAX measures and a layout mockup) rather than a finished report - no .pbix, no published dashboard | SQL, Python, Power BI build guide |
| [Pizza Sales](projects/pizza-sales/) | Power BI dashboard on about 21,350 orders and about $817K of sales, by trend, category and pizza size | Power BI |
| E-commerce SQL analysis | Business questions answered in SQL on an e-commerce dataset | SQL |
| HR attrition dashboard | Attrition by department, role, tenure and overtime, built for non-technical readers | Excel |
| Customer behaviour EDA | Cleaning, missing values, distributions and segment comparisons | Python |

## Certifications

- HackerRank SQL (Advanced) — verified
- HackerRank SQL (Intermediate) — verified
- OpenAI Academy AI Foundations
- Claude Academy AI Fluency: Framework and Foundations

## Repository layout

```
index.html, style.css, img/     the portfolio page (GitHub Pages)
projects/customer-churn/        data, SQL star schema, Python model, Power BI guide
projects/pizza-sales/           project notes
```

## Running the churn project

```bash
pip install -r projects/customer-churn/requirements.txt
python projects/customer-churn/01_data/01_clean_data.py
python projects/customer-churn/02_sql/build_database.py
python projects/customer-churn/03_python/churn_analysis.py
```

The raw data is the IBM Telco Customer Churn sample dataset (public). Every number in the results files was produced by running these scripts; `projects/customer-churn/03_python/PYTHON_EXPECTED_OUTPUT.md` records the expected output.
