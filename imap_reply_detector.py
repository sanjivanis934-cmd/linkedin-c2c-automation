
import csv
import os
import imaplib
import email

from dotenv import load_dotenv
from email.utils import parseaddr

FILE_NAME = "recruiters.csv"

load_dotenv()

EMAIL_ADDRESS = os.getenv("EMAIL_ADDRESS")
EMAIL_PASSWORD = os.getenv("EMAIL_PASSWORD")


def check_replies():

    if not EMAIL_ADDRESS or not EMAIL_PASSWORD:
        print("Gmail credentials missing.")
        return

    with open(FILE_NAME, "r", newline="", encoding="utf-8") as file:
        reader = csv.DictReader(file)
        fieldnames = reader.fieldnames or []
        recruiters = list(reader)

    if "reply_status" not in fieldnames:
        fieldnames.append("reply_status")

    if "reply_date" not in fieldnames:
        fieldnames.append("reply_date")

    try:
        mail = imaplib.IMAP4_SSL("imap.gmail.com", 993)
        mail.login(EMAIL_ADDRESS, EMAIL_PASSWORD)
        mail.select("INBOX")

        print("\n========== RECRUITER REPLY REPORT ==========")

        for recruiter in recruiters:

            if recruiter.get("email_sent_status") != "Sent":
                continue

            sender_email = recruiter["recruiter_email"].strip()

            status, messages = mail.search(
                None, "FROM", f'"{sender_email}"'
            )

            if status != "OK":
                continue

            reply_found = False

            for message_id in messages[0].split():

                status, data = mail.fetch(
                    message_id, "(RFC822)"
                )

                if status != "OK":
                    continue

                msg = email.message_from_bytes(data[0][1])

                from_email = parseaddr(
                    msg.get("From", "")
                )[1].lower()

                if from_email != sender_email.lower():
                    continue

                original_id = recruiter.get(
                    "original_message_id", ""
                ).strip()

                references = (
                    msg.get("In-Reply-To", "") + " " +
                    msg.get("References", "")
                )

                subject = msg.get("Subject", "").lower()
                expected_subject = (
                    "c2c opportunity – " + recruiter["role"]
                ).lower()

                is_thread_reply = (
                    original_id and original_id in references
                )

                is_matching_subject = (
                    subject.replace("re:", "").strip()
                    == expected_subject.replace("re:", "").strip()
                )

                if is_thread_reply or is_matching_subject:

                    recruiter["reply_status"] = "Replied"
                    recruiter["reply_date"] = msg.get("Date", "")

                    print("\nRecruiter:", recruiter["recruiter_name"])
                    print("Reply received:", msg.get("Date", "Unknown"))
                    reply_found = True
                    break

            if not reply_found:
                recruiter.setdefault("reply_status", "No Reply")
                recruiter.setdefault("reply_date", "")
                if recruiter["reply_status"] != "Replied":
                    recruiter["reply_status"] = "No Reply"

        mail.logout()

        with open(FILE_NAME, "w", newline="", encoding="utf-8") as file:
            writer = csv.DictWriter(file, fieldnames=fieldnames)
            writer.writeheader()
            writer.writerows(recruiters)

        print("\nReply status updated in recruiters.csv.")

    except Exception as error:
        print("Reply checking failed:", error)


if __name__ == "__main__":
    check_replies()
