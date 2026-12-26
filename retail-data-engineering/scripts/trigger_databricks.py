import os
import time
import requests

HOST = os.environ["DATABRICKS_HOST"].rstrip("/")
TOKEN = os.environ["DATABRICKS_TOKEN"]
JOB_ID = int(os.environ["DATABRICKS_JOB_ID"])
POLL_SECONDS = int(os.getenv("DATABRICKS_POLL_SECONDS", "20"))
MAX_WAIT_SECONDS = int(os.getenv("DATABRICKS_MAX_WAIT_SECONDS", "7200"))

HEADERS = {
    "Authorization": f"Bearer {TOKEN}",
    "Content-Type": "application/json",
}

def run_job():
    response = requests.post(
        f"{HOST}/api/2.2/jobs/run-now",
        headers=HEADERS,
        json={"job_id": JOB_ID},
        timeout=30,
    )
    response.raise_for_status()
    run_id = response.json()["run_id"]
    print(f"Databricks run ID: {run_id}")

    deadline = time.monotonic() + MAX_WAIT_SECONDS
    while time.monotonic() < deadline:
        status_response = requests.get(
            f"{HOST}/api/2.2/jobs/runs/get",
            headers=HEADERS,
            params={"run_id": run_id},
            timeout=30,
        )
        status_response.raise_for_status()
        state = status_response.json().get("state", {})
        life_cycle = state.get("life_cycle_state")
        result = state.get("result_state")
        print(f"Databricks status: {life_cycle} / {result}")

        if life_cycle == "TERMINATED":
            if result == "SUCCESS":
                print("Databricks job succeeded")
                return
            raise RuntimeError(f"Databricks job failed: {result}")

        if life_cycle in ("INTERNAL_ERROR", "SKIPPED"):
            raise RuntimeError(f"Databricks ended unexpectedly: {life_cycle}")

        time.sleep(POLL_SECONDS)

    raise TimeoutError(f"Databricks job {run_id} exceeded {MAX_WAIT_SECONDS} seconds")

if __name__ == "__main__":
    run_job()
