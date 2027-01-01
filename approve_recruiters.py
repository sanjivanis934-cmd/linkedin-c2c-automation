
import csv
import re
from datetime import datetime

POSTS_FILE = "posts_review.csv"
RECRUITERS_FILE = "recruiters.csv"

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


def approve_recruiters():

    try:
        with open(POSTS_FILE, "r", newline="", encoding="utf-8") as file:
            posts = list(csv.DictReader(file))
    except FileNotFoundError:
        print("posts_review.csv not found!")
        return

    approved_posts = [
        post for post in posts
        if post.get("location_status") == "USA"
        and post.get("relevance_status") == "Relevant"
    ]

    print("\nEligible posts for manual review:", len(approved_posts))

    existing = set()

    try:
        with open(RECRUITERS_FILE, "r", newline="", encoding="utf-8") as file:
            for row in csv.DictReader(file):
                existing.add(row.get("post_url", ""))
                existing.add(row.get("recruiter_email", ""))
    except FileNotFoundError:
        pass

    for index, post in enumerate(approved_posts, start=1):

        print(f"\n--- Candidate {index} ---")
        print("Recruiter:", post.get("recruiter_name"))
        print("Profile:", post.get("profile_url"))
        print("Post URL:", post.get("post_url"))
        print("Post:", post.get("post_text", "")[:500])

        decision = input("\nApprove this recruiter? (y/n/q): ").lower().strip()

        if decision == "q":
            break

        if decision != "y":
            continue

        emails = re.findall(
            r"[A-Za-z0-9._%+-]+@[A-Za-z0-9.-]+\.[A-Za-z]{2,}",
            post.get("post_text", "")
        )

        if not emails:
            print("No email found. Skipping.")
            continue

        print("Available emails:", emails)
        email = input("Enter the correct recruiter email: ").strip()

        if email not in emails:
            print("Email not found in this post. Skipping.")
            continue

        post_url = post.get("post_url", "")
        profile_url = post.get("profile_url", "")

        if (
            (post_url and post_url in existing)
            or (email in existing)
        ):
            print("Duplicate recruiter/post. Skipping.")
            continue

        role = input("Enter job role: ").strip()

        record = {
            "recruiter_name": post.get("recruiter_name", "Not Found"),
            "recruiter_email": email,
            "role": role,
            "post_url": post_url,
            "profile_url": profile_url,
            "job_description": post.get("post_text", ""),
            "location_status": post.get("location_status", ""),
            "relevance_status": post.get("relevance_status", ""),
            "email_sent_status": "Not Sent",
            "timestamp": datetime.now().strftime("%Y-%m-%d %H:%M:%S")
        }

        file_exists = False
        try:
            with open(RECRUITERS_FILE, "r", encoding="utf-8") as file:
                file_exists = bool(file.read().strip())
        except FileNotFoundError:
            pass

        with open(RECRUITERS_FILE, "a", newline="", encoding="utf-8") as file:
            writer = csv.DictWriter(file, fieldnames=FIELDS)

            if not file_exists:
                writer.writeheader()

            writer.writerow(record)

        existing.add(post_url)
        existing.add(email)

        print("Recruiter approved and saved!")

    print("\nRecruiter approval process completed.")


if __name__ == "__main__":
    approve_recruiters()
