# Power BI KPI Export Module

This module pushes KPI data from the FastAPI backend to a **Power BI Push Dataset**.

## Prerequisites

1. **Azure App Registration** with Power BI API permissions (`Dataset.ReadWrite.All`)
2. **Power BI Push Dataset** created in your workspace with the following table schema:

| Column | Type |
|--------|------|
| ProcessName | Text |
| Timestamp | DateTime |
| NumTasks | Int64 |
| SLACompliancePct | Double |
| CycleTimeMin | Double |
| BottleneckTask | Text |

## Setup

```bash
# Install dependencies
pip install requests loguru python-dotenv

# Configure .env (in project root)
POWERBI_CLIENT_ID=...
POWERBI_CLIENT_SECRET=...
POWERBI_TENANT_ID=...
POWERBI_DATASET_ID=...
```

## Run

```bash
python kpi_export.py
```

## Automation

This script is triggered automatically by the **n8n workflow** every 6 hours,
or manually on demand. You can also schedule it as a cron job:

```bash
# Run every 6 hours
0 */6 * * * cd /path/to/project && python powerbi/kpi_export.py
```

## Power BI Dashboard KPIs

- **SLA Compliance %** — Gauge visual
- **Cycle Time (min)** — Line chart over time
- **Task Count per Process** — Bar chart
- **Bottleneck Task** — Card visual
