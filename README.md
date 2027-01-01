
# C2C Recruitment and Outreach Automation System

## Project Overview
The C2C Recruitment and Outreach Automation System collects recent LinkedIn recruitment posts, identifies USA-based C2C opportunities, extracts recruiter information, and supports manual approval and email outreach.

## Features
- LinkedIn post collection using Python and Playwright.
- USA location filtering.
- C2C job relevance filtering.
- Recruiter name and email extraction.
- Duplicate checking and manual recruiter approval.
- Separate LinkedIn profile and post URL fields.
- Personalized email draft generation.
- Gmail SMTP email sending with user confirmation.
- Follow-up tracking after 7 days.
- Analytics and CSV reporting.

## Technologies Used
- Python
- Playwright
- Pandas
- Regular Expressions
- CSV
- Gmail SMTP
- Python-dotenv

## Project Workflow
1. Collect recent LinkedIn recruitment posts.
2. Filter posts by location and C2C relevance.
3. Extract recruiter names, profile links, and available emails.
4. Review and approve recruiters manually.
5. Generate personalized email drafts.
6. Send emails only after user confirmation.
7. Track follow-ups after 7 days.
8. Generate analytics reports.

## Project Structure
- linkedin_search.py
- location_filter.py
- job_filter.py
- recruiter_extractor.py
- email_extractor.py
- approve_recruiters.py
- email_template.py
- email_outreach.py
- followup_tracker.py
- analytics.py
- recruiters.csv
- posts_review.csv
- .env

## Setup Instructions

1. Clone or download the project.
2. Create a virtual environment:
   python -m venv venv
3. Activate it:
   .\venv\Scripts\Activate.ps1
4. Install dependencies:
   pip install playwright pandas python-dotenv beautifulsoup4
5. Install browser:
   playwright install chromium
6. Create a .env file with Gmail credentials:
   EMAIL_ADDRESS=yourgmail@gmail.com
   EMAIL_PASSWORD=your_app_password
7. Run the application modules using Python.

## Important Notes
- Recruiter approval is manual.
- Emails require explicit user confirmation.
- Gmail credentials must remain private.
- LinkedIn post extraction may not always find a direct post URL.
- Location and C2C classification use keyword-based filtering and require human review.
- Use LinkedIn and email services in accordance with their terms and applicable privacy and anti-spam laws.

## Future Enhancements
- Improved post URL extraction.
- Reply tracking.
- Automated dashboard.
- Advanced duplicate detection.
- Exportable analytics reports.
