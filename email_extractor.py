
import re


def extract_emails(post_text):

    email_pattern = r"[a-zA-Z0-9._%+-]+@[a-zA-Z0-9.-]+\.[a-zA-Z]{2,}"

    emails = re.findall(email_pattern, post_text)

    # Remove duplicate emails
    unique_emails = list(set(emails))

    return unique_emails


# Test the function
if __name__ == "__main__":

    sample_post = """
    Hiring Java Developer for C2C.
    Contact: recruiter@example.com
    Send resume to jobs@company.com
    """

    result = extract_emails(sample_post)

    print("Emails found:", result)
