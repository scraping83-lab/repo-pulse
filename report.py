import json
import os
from datetime import datetime, timezone

import requests

TOKEN = os.environ["GH_TOKEN"]
OWNER, REPO = os.environ["GH_REPO"].split("/")
API = f"https://api.github.com/repos/{OWNER}/{REPO}"
HEADERS = {"Authorization": f"Bearer {TOKEN}", "Accept": "application/vnd.github+json"}
FMT = "%Y-%m-%dT%H:%M:%SZ"
os.makedirs("docs/data", exist_ok=True)


def get(path, **params):
    response = requests.get(API + path, headers=HEADERS, params=params)
    response.raise_for_status()
    return response.json()


def minutes_between(start, end):
    return (datetime.strptime(end, FMT) - datetime.strptime(start, FMT)).total_seconds() / 60


runs = get("/actions/runs", per_page=100)["workflow_runs"]
minutes = sum(
    max(1, minutes_between(r["run_started_at"], r["updated_at"]))
    for r in runs
    if r["status"] == "completed" and r.get("run_started_at")
)
report = {
    "generated_at": datetime.now(timezone.utc).strftime("%Y-%m-%d %H:%M UTC"),
    "runs": len(runs),
    "minutes": round(minutes, 1),
}
with open("docs/data/report.json", "w") as handle:
    json.dump(report, handle, indent=2)
print(f"{report['runs']} runs, {report['minutes']} minutes")
