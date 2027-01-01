

import csv
import os
import smtplib
import ssl

from email.message import EmailMessage
from dotenv import load_dotenv
from email_template import create_email
from datetime import datetime

FILE_NAME = "recruiters.csv"

load_dotenv()

EMAIL_ADDRESS = os.getenv("EMAIL_ADDRESS")
EMAIL_PASSWORD = os.getenv("EMAIL_PASSWORD")


def update_status(recruiter_email):

    with open(FILE_NAME, "r", newline="", encoding="utf-8") as file:
        recruiters = list(csv.DictReader(file))

    fieldnames = list(recruiters[0].keys()) if recruiters else []

    if "email_sent_at" not in fieldnames:
        fieldnames.append("email_sent_at")

    for recruiter in recruiters:
        recruiter.setdefault("email_sent_at", "")

        if recruiter["recruiter_email"] == recruiter_email:
            recruiter["email_sent_status"] = "Sent"
            recruiter["email_sent_at"] = datetime.now().strftime(
                "%Y-%m-%d %H:%M:%S"
            )

    with open(FILE_NAME, "w", newline="", encoding="utf-8") as file:
        writer = csv.DictWriter(file, fieldnames=fieldnames)
        writer.writeheader()
        writer.writerows(recruiters)


def send_email(receiver, subject, body):

    message = EmailMessage()
    message["From"] = EMAIL_ADDRESS
    message["To"] = receiver
    message["Subject"] = subject
    message.set_content(body)

    context = ssl.create_default_context()

    with smtplib.SMTP_SSL(
        "smtp.gmail.com", 465, context=context
    ) as server:
        server.login(EMAIL_ADDRESS, EMAIL_PASSWORD)
        server.send_message(message)


def generate_email_drafts():

    if not EMAIL_ADDRESS or not EMAIL_PASSWORD:
        print("Gmail credentials missing. Check your .env file.")
        return

    with open(FILE_NAME, "r", newline="", encoding="utf-8") as file:
        recruiters = list(csv.DictReader(file))

    if not recruiters:
        print("No approved recruiters found.")
        return

    for index, recruiter in enumerate(recruiters, start=1):

        if recruiter["email_sent_status"] == "Sent":
            continue

        name = recruiter["recruiter_name"]
        receiver = recruiter["recruiter_email"]
        role = recruiter["role"]

        subject, body = create_email(name, role)

        print(f"\n--- EMAIL {index} ---")
        print("To:", receiver)
        print("Subject:", subject)
        print("\n", body)

        choice = input("Send this email? (y/n): ").lower().strip()

        if choice != "y":
            print("Email skipped. Status remains Not Sent.")
            continue

        try:
            send_email(receiver, subject, body)
            update_status(receiver)
            print("Email sent successfully!")

        except Exception as error:
            print("Email sending failed:", error)


if __name__ == "__main__":
    generate_email_drafts()
