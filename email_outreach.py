


import csv
import os
import smtplib
import ssl
import re

from email.message import EmailMessage
from dotenv import load_dotenv
from email_template import create_email
from datetime import datetime
from email.utils import make_msgid

FILE_NAME = "recruiters.csv"
RESUME_FILE = "resume.pdf"

load_dotenv()

EMAIL_ADDRESS = os.getenv("EMAIL_ADDRESS")
EMAIL_PASSWORD = os.getenv("EMAIL_PASSWORD")


# Extract useful technical keywords from the job post
def extract_jd_keywords(post_text):

    skills = [
        "Python", "Java", "JavaScript", "React",
        "Node.js", "HTML", "CSS", "SQL", "MySQL",
        "AWS", "Azure", "Docker", "Kubernetes",
        "Data Analyst", "Machine Learning",
        "Power BI", "Excel", "Spring Boot",
        "Full Stack", "API", "Cloud"
    ]

    text = post_text.lower()

    found = [
        skill for skill in skills
        if re.search(r"\b" + re.escape(skill.lower()) + r"\b", text)
    ]

    return found


def update_status(recruiter_email, message_id):

    with open(FILE_NAME, "r", newline="", encoding="utf-8") as file:
        recruiters = list(csv.DictReader(file))

    fieldnames = list(recruiters[0].keys()) if recruiters else []

    if "email_sent_at" not in fieldnames:
        fieldnames.append("email_sent_at")

    if "original_message_id" not in fieldnames:
        fieldnames.append("original_message_id")    

    for recruiter in recruiters:
        recruiter.setdefault("email_sent_at", "")

        if recruiter["recruiter_email"] == recruiter_email:
            recruiter["email_sent_status"] = "Sent"
            recruiter["email_sent_at"] = datetime.now().strftime(
                "%Y-%m-%d %H:%M:%S"
            )
            recruiter["original_message_id"] = message_id

    with open(FILE_NAME, "w", newline="", encoding="utf-8") as file:
        writer = csv.DictWriter(file, fieldnames=fieldnames)
        writer.writeheader()
        writer.writerows(recruiters)


# Send email with resume attachment
def send_email(receiver, subject, body):

    message = EmailMessage()
    message["From"] = EMAIL_ADDRESS
    message["To"] = receiver
    message["Subject"] = subject
    message["Message-ID"] = make_msgid()
    message.set_content(body)

    with open(RESUME_FILE, "rb") as file:
        resume_data = file.read()

    message.add_attachment(
        resume_data,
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


def generate_email_drafts():

    if not EMAIL_ADDRESS or not EMAIL_PASSWORD:
        print("Gmail credentials missing. Check your .env file.")
        return

    if not os.path.isfile(RESUME_FILE):
        print("Resume PDF not found:", RESUME_FILE)
        print("Please place resume.pdf in the project folder.")
        return

    with open(FILE_NAME, "r", newline="", encoding="utf-8") as file:
        recruiters = list(csv.DictReader(file))

    if not recruiters:
        print("No approved recruiters found.")
        return

    for index, recruiter in enumerate(recruiters, start=1):

        if recruiter.get("email_sent_status", "").strip() == "Sent":
            continue

        name = recruiter["recruiter_name"]
        receiver = recruiter["recruiter_email"]
        role = recruiter["role"]

        post_text = recruiter.get("job_description", "")
        keywords = extract_jd_keywords(post_text)

        subject, body = create_email(name, role)

        if keywords:
            body += "\nRelevant skills mentioned in the requirement: "
            body += ", ".join(keywords) + ".\n"

        print(f"\n--- EMAIL {index} ---")
        print("To:", receiver)
        print("Subject:", subject)
        print("JD Keywords:", keywords)
        print("Attachment:", RESUME_FILE)
        print("\n", body)

        choice = input("Send this email with resume? (y/n): ").lower().strip()

        if choice != "y":
            print("Email skipped. Status remains Not Sent.")
            continue

        try:
            message_id = send_email(receiver, subject, body)
            update_status(receiver, message_id)
            print("Email sent successfully with resume!")

        except Exception as error:
            print("Email sending failed:", error)


if __name__ == "__main__":
    generate_email_drafts()
