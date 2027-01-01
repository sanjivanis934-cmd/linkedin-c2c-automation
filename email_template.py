
def create_email(recruiter_name, role):

    subject = f"C2C Opportunity – {role}"

    body = f"""Hi {recruiter_name},

I came across your requirement for {role} on LinkedIn.

I would like to connect regarding this C2C opportunity.
Could you please share the detailed job description and
the required candidate profile?

Looking forward to your response.

Best regards,
[Your Name]
[Your Contact Number]
"""

    return subject, body


if __name__ == "__main__":
    subject, body = create_email("Prince Dhiman", "Data Analyst")

    print("SUBJECT:", subject)
    print("\nEMAIL BODY:\n")
    print(body)
