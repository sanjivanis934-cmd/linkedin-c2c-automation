
import csv

FIELDS = [
    "recruiter_name",
    "recruiter_email",
    "role",
    "post_url",
    "profile_url",
    "job_description",
    "location_status",
    "relevance_status",
    "email_sent_status",
    "timestamp"
]

with open("recruiters.csv", "r", encoding="utf-8", newline="") as file:
    rows = list(csv.DictReader(file))

for row in rows:
    old_url = row.get("post_url", "")

    if "linkedin.com/in/" in old_url or "linkedin.com/company/" in old_url:
        row["profile_url"] = old_url
        row["post_url"] = "Not Found"
    else:
        row["profile_url"] = row.get("profile_url", "")

with open("recruiters.csv", "w", encoding="utf-8", newline="") as file:
    writer = csv.DictWriter(file, fieldnames=FIELDS)
    writer.writeheader()
    writer.writerows(rows)

print("Recruiters CSV updated successfully!")
