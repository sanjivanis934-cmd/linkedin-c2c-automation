
import csv

FILE_NAME = "recruiters.csv"
POSTS_FILE = "posts_review.csv"


def read_csv(filename):
    try:
        with open(filename, "r", newline="", encoding="utf-8") as file:
            return list(csv.DictReader(file))
    except FileNotFoundError:
        print(filename, "not found.")
        return []


def generate_report():

    posts = read_csv(POSTS_FILE)
    recruiters = read_csv(FILE_NAME)

    print("\n========== C2C AUTOMATION ANALYTICS ==========")

    print("Total posts collected:", len(posts))

    usa_posts = [
        p for p in posts if p.get("location_status") == "USA"
    ]

    relevant_posts = [
        p for p in posts if p.get("relevance_status") == "Relevant"
    ]

    eligible_posts = [
        p for p in posts
        if p.get("location_status") == "USA"
        and p.get("relevance_status") == "Relevant"
    ]

    sent = [
        r for r in recruiters if r.get("email_sent_status") == "Sent"
    ]

    not_sent = [
        r for r in recruiters if r.get("email_sent_status") != "Sent"
    ]

    print("USA posts:", len(usa_posts))
    print("Relevant C2C posts:", len(relevant_posts))
    print("Eligible USA C2C posts:", len(eligible_posts))
    print("Approved recruiters:", len(recruiters))
    print("Emails sent:", len(sent))
    print("Emails not sent:", len(not_sent))

    print("===============================================")


if __name__ == "__main__":
    generate_report()
