
import csv
import os
from datetime import datetime

POSTS_FILE = "posts_review.csv"
RECRUITERS_FILE = "recruiters.csv"


def read_csv(filename):
    if not os.path.exists(filename):
        return []

    with open(filename, "r", newline="", encoding="utf-8") as file:
        return list(csv.DictReader(file))


def generate_dashboard():

    posts = read_csv(POSTS_FILE)
    recruiters = read_csv(RECRUITERS_FILE)

    total_posts = len(posts)
    usa_posts = sum(
        1 for p in posts if p.get("location_status") == "USA"
    )
    relevant_posts = sum(
        1 for p in posts if p.get("relevance_status") == "Relevant"
    )
    approved = len(recruiters)
    emails_sent = sum(
        1 for r in recruiters if r.get("email_sent_status") == "Sent"
    )
    replies = sum(
        1 for r in recruiters if r.get("reply_status") == "Replied"
    )
    followups = sum(
        1 for r in recruiters if r.get("followup_status") == "Sent"
    )

    html = f"""
    <!DOCTYPE html>
    <html>
    <head>
        <title>C2C Analytics Dashboard</title>
        <meta charset="UTF-8">
        <meta name="viewport" content="width=device-width, initial-scale=1">
        <style>
            * {{
                box-sizing: border-box;
                margin: 0;
                padding: 0;
            }}

            body {{
                font-family: Arial, sans-serif;
                background: #0f172a;
                color: #f1f5f9;
                padding: 30px;
            }}

            header {{
                margin-bottom: 35px;
            }}

            h1 {{
                color: #a78bfa;
                margin-bottom: 10px;
            }}

            .subtitle {{
                color: #94a3b8;
            }}

            .cards {{
                display: grid;
                grid-template-columns: repeat(auto-fit, minmax(200px, 1fr));
                gap: 20px;
                margin-bottom: 35px;
            }}

            .card {{
                background: #1e293b;
                padding: 25px;
                border-radius: 12px;
                border: 1px solid #334155;
            }}

            .card h3 {{
                color: #94a3b8;
                font-size: 14px;
                margin-bottom: 15px;
            }}

            .number {{
                font-size: 32px;
                font-weight: bold;
                color: #c4b5fd;
            }}

            .section {{
                background: #1e293b;
                padding: 25px;
                border-radius: 12px;
                overflow-x: auto;
            }}

            h2 {{
                margin-bottom: 20px;
                color: #c4b5fd;
            }}

            table {{
                width: 100%;
                border-collapse: collapse;
                min-width: 600px;
            }}

            th, td {{
                padding: 14px;
                text-align: left;
                border-bottom: 1px solid #334155;
            }}

            th {{
                color: #a78bfa;
            }}

            td {{
                color: #cbd5e1;
            }}

            .footer {{
                margin-top: 25px;
                color: #64748b;
                font-size: 13px;
            }}
        </style>
    </head>

    <body>

        <header>
            <h1>C2C Recruitment Dashboard</h1>
            <p class="subtitle">
                LinkedIn Recruitment Automation Analytics
            </p>
            <p class="subtitle">
                Generated: {datetime.now().strftime("%d %B %Y, %I:%M %p")}
            </p>
        </header>

        <div class="cards">
            <div class="card">
                <h3>Total LinkedIn Posts</h3>
                <div class="number">{total_posts}</div>
            </div>

            <div class="card">
                <h3>USA Posts</h3>
                <div class="number">{usa_posts}</div>
            </div>

            <div class="card">
                <h3>Relevant C2C Posts</h3>
                <div class="number">{relevant_posts}</div>
            </div>

            <div class="card">
                <h3>Approved Recruiters</h3>
                <div class="number">{approved}</div>
            </div>

            <div class="card">
                <h3>Emails Sent</h3>
                <div class="number">{emails_sent}</div>
            </div>

            <div class="card">
                <h3>Recruiter Replies</h3>
                <div class="number">{replies}</div>
            </div>

            <div class="card">
                <h3>Follow-ups Sent</h3>
                <div class="number">{followups}</div>
            </div>
        </div>

        <div class="section">
            <h2>Recruiter Details</h2>

            <table>
                <tr>
                    <th>Name</th>
                    <th>Email</th>
                    <th>Role</th>
                    <th>Email Status</th>
                    <th>Reply Status</th>
                    <th>Follow-up</th>
                </tr>

                {"".join(
                    f"<tr><td>{r.get('recruiter_name', '')}</td>"
                    f"<td>{r.get('recruiter_email', '')}</td>"
                    f"<td>{r.get('role', '')}</td>"
                    f"<td>{r.get('email_sent_status', 'Not Sent')}</td>"
                    f"<td>{r.get('reply_status', 'Not Checked')}</td>"
                    f"<td>{r.get('followup_status', 'Not Sent')}</td></tr>"
                    for r in recruiters
                )}
            </table>
        </div>

        <p class="footer">
            C2C Recruitment Automation Project
        </p>

    </body>
    </html>
    """

    with open("dashboard.html", "w", encoding="utf-8") as file:
        file.write(html)

    print("Dashboard generated successfully!")
    print("Open dashboard.html in your browser.")


if __name__ == "__main__":
    generate_dashboard()
