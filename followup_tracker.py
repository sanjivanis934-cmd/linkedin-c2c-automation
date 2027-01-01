

import csv
import os
import smtplib
import ssl

from datetime import datetime, timedelta
from email.message import EmailMessage
from email.utils import make_msgid
from dotenv import load_dotenv

FILE_NAME = "recruiters.csv"
RESUME_FILE = "resume.pdf"
FOLLOWUP_DAYS = 7

load_dotenv()

EMAIL_ADDRESS = os.getenv("EMAIL_ADDRESS")
EMAIL_PASSWORD = os.getenv("EMAIL_PASSWORD")


def save_recruiters(recruiters, fieldnames):

    with open(FILE_NAME, "w", newline="", encoding="utf-8") as file:
        writer = csv.DictWriter(file, fieldnames=fieldnames)
        writer.writeheader()
        writer.writerows(recruiters)


def send_followup(recruiter):

    original_id = recruiter.get("original_message_id", "").strip()

    if not original_id:
        raise ValueError("Original Message-ID is missing.")

    receiver = recruiter["recruiter_email"]
    name = recruiter["recruiter_name"]
    role = recruiter["role"]

    message = EmailMessage()
    message["From"] = EMAIL_ADDRESS
    message["To"] = receiver
    message["Subject"] = f"Re: C2C Opportunity – {role}"
    message["In-Reply-To"] = original_id
    message["References"] = original_id
    message["Message-ID"] = make_msgid()

    body = f"""Hi {name},

I wanted to follow up on my previous email regarding the {role} C2C opportunity.

I would appreciate any updates you can share.

Please let me know if you need any additional information.

Best regards,
[Your Name]
[Your Contact Number]
"""

    message.set_content(body)

    with open(RESUME_FILE, "rb") as file:
        message.add_attachment(
            file.read(),
            maintype="application",
            subtype="pdf",
            filename=os.path.basename(RESUME_FILE)
        )

    context = ssl.create_default_context()

    with smtplib.SMTP_SSL(
        "smtp.gmail.com", 465, context=context
    ) as server:
        server.login(EMAIL_ADDRESS, EMAIL_PASSWORD)
        server.send_message(message)

    return message["Message-ID"]


def check_followups():

    if not EMAIL_ADDRESS or not EMAIL_PASSWORD:
        print("Gmail credentials missing. Check your .env file.")
        return

    if not os.path.isfile(RESUME_FILE):
        print("Resume PDF not found.")
        return

    with open(FILE_NAME, "r", newline="", encoding="utf-8") as file:
        reader = csv.DictReader(file)
        fieldnames = reader.fieldnames or []
        recruiters = list(reader)

    new_fields = [
        "email_sent_at",
        "original_message_id",
        "followup_status",
        "followup_sent_at",
        "followup_message_id"
    ]

    for field in new_fields:
        if field not in fieldnames:
            fieldnames.append(field)

    print("\n========== FOLLOW-UP REPORT ==========")

    found = False

    for recruiter in recruiters:

        if recruiter.get("email_sent_status") != "Sent":
            continue

        if recruiter.get("followup_status") == "Sent":
            continue

        sent_at = recruiter.get("email_sent_at", "").strip()

        if not sent_at:
            continue

        try:
            sent_date = datetime.strptime(
                sent_at, "%Y-%m-%d %H:%M:%S"
            )
        except ValueError:
            print("Invalid sent date for:", recruiter["recruiter_name"])
            continue

        due_date = sent_date + timedelta(days=FOLLOWUP_DAYS)

        print("\nRecruiter:", recruiter["recruiter_name"])
        print("Email:", recruiter["recruiter_email"])
        print("Follow-up date:", due_date.strftime("%Y-%m-%d"))

        if datetime.now() < due_date:
            print("Status: Waiting")
            found = True
            continue

        print("Status: Follow-up Due")

        choice = input("Send follow-up in original thread? (y/n): ")

        if choice.strip().lower() != "y":
            print("Follow-up skipped.")
            found = True
            continue

        try:
            followup_id = send_followup(recruiter)

            recruiter["followup_status"] = "Sent"
            recruiter["followup_sent_at"] = datetime.now().strftime(
                "%Y-%m-%d %H:%M:%S"
            )
            recruiter["followup_message_id"] = followup_id

            save_recruiters(recruiters, fieldnames)

            print("Follow-up sent successfully!")

        except Exception as error:
            print("Follow-up failed:", error)

        found = True

    if not found:
        print("No follow-ups due or available.")

    print("\n======================================")


if __name__ == "__main__":
    check_followups()
