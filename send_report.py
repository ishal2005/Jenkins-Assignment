
import json
import os
from pathlib import Path
import requests

report = json.loads(
    Path("ci-test-report.json").read_text(encoding="utf-8")
)

token = os.environ["REPORT_TOKEN"]

REPORT_URL = os.environ.get(
    "REPORT_URL", "http://host.docker.internal:5001/report"
)

response = requests.post(
    REPORT_URL,
    json=report,
    headers={"X-Report-Token": token},
    timeout=15
)

response.raise_for_status()
print(f"Report successfully delivered to {REPORT_URL}")
