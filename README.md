# Customer-Churn-Segmentation-Analytics

Segmentation-driven analysis of customer churn for a European retail bank
(France · Germany · Spain, N=10,000). The repository holds the published
report artifacts (`European_Bank_Churn_Analytics.html`, `.xlsx`, and the
research paper) plus a small, tested Python package that reimplements the
analysis logic behind those artifacts.

## `churn_analytics` package

The analysis logic embedded in the dashboard/spreadsheet has been extracted
into reusable, unit-tested modules:

| Module | Responsibility |
| --- | --- |
| `churn_analytics.loader` | Load the cleaned customer dataset from CSV/Excel and validate its schema. |
| `churn_analytics.segmentation` | Bucket customers by age, credit band, balance and tenure. |
| `churn_analytics.metrics` | Compute churn/retention rates, per-segment breakdowns, high-value churn, balance-at-risk, risk levels and churned-vs-retained profiles. |
| `churn_analytics.report` | Assemble the executive KPI summary and geographic risk table. |

A 500-row sample of the cleaned dataset (exported from the workbook's
`Cleaned Data` sheet) lives at `data/cleaned_customers.csv` and is used by the
tests.

### Quick start

```python
from churn_analytics import loader, metrics, report

df = loader.load_dataset("data/cleaned_customers.csv")
print(metrics.overall_churn_rate(df))          # -> 0.204
print(report.build_kpi_summary(df))
print(report.geographic_risk_table(df))
```

## Development & testing

```bash
pip install -r requirements-dev.txt
pytest            # runs the suite with coverage (see pyproject.toml)
```

The suite covers the full `churn_analytics` package (currently 100% line
coverage) using both a tiny hand-verifiable fixture and the bundled dataset.
