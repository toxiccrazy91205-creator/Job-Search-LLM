import requests
import json
from utils import datetime_generator

class ExportService:
    """
    Exports the final results of jobs evaluated by LLM Evaluator to Baserow.
    """

    def __init__(self, token, table_id, valid_jobs, mcr_jobs):
        self.token = token
        self.table_id = table_id
        self.valid_jobs = valid_jobs
        self.mcr_jobs = mcr_jobs
        self.api_url = f"https://api.baserow.io/api/database/rows/table/{table_id}/"
        self.headers = {
            "Authorization": f"Token {self.token}",
            "Content-Type": "application/json"
        }

    def _export_to_baserow(self, jobs, job_type):
        """
        Helper method to send job data to Baserow API using batch creation.
        """
        if not jobs:
            return

        items = []
        for job in jobs:
            payload = {
                "Title": job.title,
                "URL": job.url,
                "Score": job.score if job.score is not None else 0,
                "Reason": job.reason,
                "Source": job.searched_via,
                "Keep": job.keep if job.keep is not None else False,
                "MCR": job.manual_check_required,
                "Date": datetime_generator.generate_current_datetime(),
                "Type": job_type.upper()
            }
            items.append(payload)

        # Baserow supports batch creation. We'll send in chunks of 100 to be safe.
        chunk_size = 100
        for i in range(0, len(items), chunk_size):
            chunk = items[i:i + chunk_size]
            try:
                response = requests.post(
                    f"{self.api_url}batch/",
                    headers=self.headers,
                    params={"user_field_names": "true"},
                    json={"items": chunk}
                )
                if response.status_code not in [200, 201]:
                    print(f"[Baserow Error] Failed to batch export {len(chunk)} jobs: {response.text}")
                else:
                    response_data = response.json()
                    num_created = len(response_data.get("items", []))
                    print(f"Successfully exported {num_created} jobs to Baserow ({job_type}).")
                    # print(f"DEBUG: Response from Baserow: {response_data}") # Uncomment for deeper debug
            except Exception as e:
                print(f"[Baserow Error] Exception during batch export: {e}")

    def export_jobs(self):
        """
        Export job data to Baserow.
        """
        print(f"Exporting results to Baserow Table ID: {self.table_id}...")
        
        # Export valid jobs
        self._export_to_baserow(self.valid_jobs, "valid")
        
        # Export manual check required jobs
        self._export_to_baserow(self.mcr_jobs, "mcr")
        
        print("Baserow export process finished.")
