
import csv
import re
from datetime import datetime

FIELDS = [
    "recruiter_name",
    "recruiter_email",
    "role",
    "post_url",
    "job_description",
    "location_status",
    "relevance_status",
    "email_sent_status",
    "timestamp"
]

email = "princedhiman389@gmail.com"

with open("posts_review.csv", "r", encoding="utf-8", newline="") as file:
    posts = list(csv.DictReader(file))

match = next(
    (
        post for post in posts
        if email in re.findall(
            r"[A-Za-z0-9._%+-]+@[A-Za-z0-9.-]+\.[A-Za-z]{2,}",
            post.get("post_text", "")
        )
        and post.get("recruiter_name") == "Prince Dhiman"
    ),
    None
)

if not match:
    print("Approved post not found in posts_review.csv")
else:
    record = {
        "recruiter_name": "Prince Dhiman",
        "recruiter_email": email,
        "role": "Data Analyst",
        "post_url": match.get("profile_url", ""),
        "job_description": match.get("post_text", ""),
        "location_status": match.get("location_status", ""),
        "relevance_status": match.get("relevance_status", ""),
        "email_sent_status": "Not Sent",
        "timestamp": datetime.now().strftime("%Y-%m-%d %H:%M:%S")
    }

    with open("recruiters.csv", "w", encoding="utf-8", newline="") as file:
        writer = csv.DictWriter(file, fieldnames=FIELDS)
        writer.writeheader()
        writer.writerow(record)

    print("CSV repaired. Prince Dhiman's approved record saved!")
