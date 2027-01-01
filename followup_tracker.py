
import csv
from datetime import datetime, timedelta

FILE_NAME = "recruiters.csv"
FOLLOWUP_DAYS = 7


def check_followups():

    with open(FILE_NAME, "r", newline="", encoding="utf-8") as file:
        recruiters = list(csv.DictReader(file))

    print("\n========== FOLLOW-UP REPORT ==========")

    found = False

    for recruiter in recruiters:

        if recruiter.get("email_sent_status") != "Sent":
            continue

        sent_at = recruiter.get("email_sent_at", "")

        if not sent_at:
            continue

        sent_date = datetime.strptime(
            sent_at, "%Y-%m-%d %H:%M:%S"
        )

        due_date = sent_date + timedelta(days=FOLLOWUP_DAYS)

        print("\nRecruiter:", recruiter["recruiter_name"])
        print("Email:", recruiter["recruiter_email"])
        print("Follow-up date:", due_date.strftime("%Y-%m-%d"))

        if datetime.now() >= due_date:
            print("Status: Follow-up Due")
        else:
            print("Status: Waiting")

        found = True

    if not found:
        print("No sent emails available for follow-up.")

    print("\n======================================")


if __name__ == "__main__":
    check_followups()
