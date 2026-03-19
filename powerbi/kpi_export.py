"""Power BI KPI Exporter: Pushes KPI data from the API to Power BI streaming dataset."""
import os
import requests
from datetime import datetime
from loguru import logger
from dotenv import load_dotenv

load_dotenv()

API_BASE_URL = os.getenv("API_BASE_URL", "http://localhost:8000")
POWERBI_CLIENT_ID = os.getenv("POWERBI_CLIENT_ID", "")
POWERBI_CLIENT_SECRET = os.getenv("POWERBI_CLIENT_SECRET", "")
POWERBI_TENANT_ID = os.getenv("POWERBI_TENANT_ID", "")
POWERBI_DATASET_ID = os.getenv("POWERBI_DATASET_ID", "")
POWERBI_TABLE_NAME = os.getenv("POWERBI_TABLE_NAME", "KPIs")


def get_powerbi_token() -> str:
    """Obtain OAuth2 token from Azure AD for Power BI API."""
    token_url = f"https://login.microsoftonline.com/{POWERBI_TENANT_ID}/oauth2/v2.0/token"
    payload = {
        "grant_type": "client_credentials",
        "client_id": POWERBI_CLIENT_ID,
        "client_secret": POWERBI_CLIENT_SECRET,
        "scope": "https://analysis.windows.net/powerbi/api/.default",
    }
    response = requests.post(token_url, data=payload)
    response.raise_for_status()
    token = response.json()["access_token"]
    logger.info("Power BI token obtained.")
    return token


def fetch_kpis_from_api() -> list:
    """Fetch latest KPI records from the FastAPI backend."""
    response = requests.get(f"{API_BASE_URL}/kpis")
    response.raise_for_status()
    kpis = response.json()
    logger.info(f"Fetched {len(kpis)} KPI records from API.")
    return kpis


def push_to_powerbi(kpis: list, token: str):
    """Push KPI rows to Power BI Push Dataset."""
    url = f"https://api.powerbi.com/v1.0/myorg/datasets/{POWERBI_DATASET_ID}/tables/{POWERBI_TABLE_NAME}/rows"
    headers = {"Authorization": f"Bearer {token}", "Content-Type": "application/json"}

    rows = []
    for kpi in kpis:
        rows.append({
            "ProcessName": kpi.get("process_name", ""),
            "Timestamp": kpi.get("timestamp", str(datetime.utcnow())),
            "NumTasks": kpi.get("num_tasks", 0),
            "SLACompliancePct": kpi.get("sla_compliance_pct", 0.0),
            "CycleTimeMin": kpi.get("estimated_cycle_time_min", 0.0),
            "BottleneckTask": kpi.get("bottleneck_task", ""),
        })

    payload = {"rows": rows}
    response = requests.post(url, json=payload, headers=headers)
    response.raise_for_status()
    logger.info(f"Pushed {len(rows)} rows to Power BI dataset '{POWERBI_DATASET_ID}'.")


if __name__ == "__main__":
    logger.info("Starting Power BI KPI export...")
    kpis = fetch_kpis_from_api()
    if kpis:
        token = get_powerbi_token()
        push_to_powerbi(kpis, token)
    else:
        logger.warning("No KPIs to export.")
