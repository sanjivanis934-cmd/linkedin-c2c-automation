

import csv
import os
import html
from datetime import datetime

POSTS_FILE = "posts_review.csv"
RECRUITERS_FILE = "recruiters.csv"


def read_csv(filename):
    if not os.path.exists(filename):
        return []

    with open(filename, "r", newline="", encoding="utf-8") as file:
        return list(csv.DictReader(file))


def safe(value):
    return html.escape(str(value or ""))


def status_badge(value):
    text = safe(value)
    normalized = str(value or "").strip().lower()

    if normalized in ("sent", "replied", "approved"):
        cls = "success"
    elif normalized in ("failed", "error"):
        cls = "danger"
    else:
        cls = "pending"

    return f'<span class="status {cls}">{text}</span>'



def generate_dashboard():

    posts = read_csv(POSTS_FILE)
    recruiters = read_csv(RECRUITERS_FILE)

    total_posts = len(posts)

    usa_posts = sum(
        1 for p in posts
        if p.get("location_status", "").lower() == "usa"
    )

    relevant_posts = sum(
        1 for p in posts
        if p.get("relevance_status", "").lower() == "relevant"
    )

    approved = len(recruiters)

    emails_sent = sum(
        1 for r in recruiters
        if r.get("email_sent_status", "").lower() == "sent"
    )

    replies = sum(
        1 for r in recruiters
        if r.get("reply_status", "").lower() == "replied"
    )

    followups = sum(
        1 for r in recruiters
        if r.get("followup_status", "").lower() == "sent"
    )

    reply_rate = round((replies / emails_sent) * 100, 1) if emails_sent else 0
    email_rate = round((emails_sent / approved) * 100, 1) if approved else 0

    recruiter_rows = ""

    for r in recruiters:
        email_status = r.get("email_sent_status", "Not Sent")
        reply_status = r.get("reply_status", "Not Checked")
        followup_status = r.get("followup_status", "Not Sent")

        recruiter_rows += f"""
        <tr>
            <td>{safe(r.get('recruiter_name'))}</td>
            <td>{safe(r.get('recruiter_email'))}</td>
            <td>{safe(r.get('role'))}</td>
            <td>{status_badge(email_status)}</td>
            <td>{status_badge(reply_status)}</td>
            <td>{status_badge(followup_status)}</td>
        </tr>
        """

    if not recruiter_rows:
        recruiter_rows = """
        <tr>
            <td colspan="6" class="empty">
                No recruiter records available yet.
            </td>
        </tr>
        """

    def bar(value, total):
        percentage = min((value / total) * 100, 100) if total else 0
        return f"""
        <div class="progress">
            <div class="progress-fill" style="width:{percentage}%"></div>
        </div>
        """

    html_page = f"""
<!DOCTYPE html>
<html lang="en">
<head>
<meta charset="UTF-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>C2C | Analytics Dashboard</title>

<style>
* {{
    margin: 0;
    padding: 0;
    box-sizing: border-box;
}}

body {{
    font-family: 'Segoe UI', Arial, sans-serif;
    background: #0b1020;
    color: #e5e7eb;
}}

.layout {{
    display: flex;
    min-height: 100vh;
}}

.sidebar {{
    width: 245px;
    background: #10182b;
    padding: 30px 20px;
    border-right: 1px solid #26334d;
    position: fixed;
    height: 100vh;
}}

.logo {{
    font-size: 25px;
    font-weight: 800;
    color: #a78bfa;
    margin-bottom: 8px;
}}

.logo span {{
    color: white;
}}

.tagline {{
    color: #8492aa;
    font-size: 12px;
    margin-bottom: 40px;
}}

.nav-title {{
    color: #64748b;
    font-size: 11px;
    letter-spacing: 1.5px;
    margin: 25px 10px 12px;
}}

.nav-item {{
    padding: 13px 14px;
    border-radius: 9px;
    margin-bottom: 8px;
    color: #aab6ca;
    font-size: 14px;
}}

.nav-item.active {{
    background: #29264b;
    color: #c4b5fd;
    border-left: 3px solid #a78bfa;
}}

.sidebar-bottom {{
    position: absolute;
    bottom: 25px;
    color: #64748b;
    font-size: 12px;
}}

.main {{
    margin-left: 245px;
    width: calc(100% - 245px);
    padding: 35px;
}}

.topbar {{
    display: flex;
    justify-content: space-between;
    align-items: center;
    gap: 15px;
    flex-wrap: wrap;
    margin-bottom: 30px;
}}

h1 {{
    font-size: 28px;
    margin-bottom: 8px;
}}

.subtitle {{
    color: #8492aa;
    font-size: 14px;
}}

.date {{
    background: #151f34;
    border: 1px solid #293751;
    padding: 12px 16px;
    border-radius: 10px;
    color: #aab6ca;
    font-size: 13px;
}}

.welcome {{
    padding: 28px;
    border-radius: 16px;
    background: linear-gradient(110deg, #332c65, #25244a, #182b48);
    border: 1px solid #494078;
    margin-bottom: 30px;
}}

.welcome h2 {{
    font-size: 22px;
    margin-bottom: 9px;
}}

.welcome p {{
    color: #d0c9ed;
    font-size: 14px;
}}

.section-heading {{
    font-size: 18px;
    margin: 30px 0 18px;
}}

.cards {{
    display: grid;
    grid-template-columns: repeat(4, minmax(0, 1fr));
    gap: 18px;
}}

.card {{
    position: relative;
    overflow: hidden;
    background: linear-gradient(145deg, #192640, #121b2e);
    border: 1px solid #2d3c59;
    border-radius: 17px;
    padding: 24px;
    transition: all 0.3s ease;
}}

.card:hover {{
    transform: translateY(-5px);
    border-color: #9b87f5;
    box-shadow: 0 12px 30px rgba(139, 92, 246, 0.13);
}}

.card::after {{
    content: "";
    position: absolute;
    width: 90px;
    height: 90px;
    right: -35px;
    top: -35px;
    border-radius: 50%;
    background: rgba(167, 139, 250, 0.09);
}}

.card-label {{
    color: #9aa9c1;
    font-size: 13px;
    margin-bottom: 17px;
}}

.card-value {{
    font-size: 30px;
    font-weight: 750;
    color: #c4b5fd;
}}

.card-note {{
    color: #7787a2;
    font-size: 12px;
    margin-top: 10px;
}}

.panels {{
    display: grid;
    grid-template-columns: 1fr 1fr;
    gap: 20px;
    margin-top: 25px;
}}

.panel {{
    background: #151f34;
    border: 1px solid #293751;
    border-radius: 14px;
    padding: 24px;
}}

.panel h3 {{
    font-size: 16px;
    margin-bottom: 25px;
}}

.metric {{
    margin-bottom: 23px;
}}

.metric-top {{
    display: flex;
    justify-content: space-between;
    margin-bottom: 10px;
    font-size: 13px;
    color: #b9c5d8;
}}

.progress {{
    height: 8px;
    background: #293751;
    border-radius: 20px;
    overflow: hidden;
}}

.progress-fill {{
    height: 100%;
    background: linear-gradient(90deg, #8b5cf6, #38bdf8);
    border-radius: 20px;
}}

.table-panel {{
    background: #151f34;
    border: 1px solid #293751;
    border-radius: 14px;
    padding: 24px;
    margin-top: 25px;
}}

.table-header {{
    display: flex;
    justify-content: space-between;
    gap: 15px;
    flex-wrap: wrap;
    align-items: center;
    margin-bottom: 20px;
}}

.search {{
    background: #0b1020;
    border: 1px solid #34435e;
    border-radius: 8px;
    padding: 11px 14px;
    color: white;
    outline: none;
    width: 240px;
}}

.search:focus {{
    border-color: #a78bfa;
}}

.table-wrap {{
    overflow-x: auto;
}}

table {{
    width: 100%;
    min-width: 750px;
    border-collapse: collapse;
}}

tbody tr:hover {{
    background: rgba(139, 92, 246, 0.07);
}}

th, td {{
    padding: 15px 12px;
    text-align: left;
    border-bottom: 1px solid #293751;
    font-size: 13px;
}}

th {{
    color: #a78bfa;
    font-weight: 600;
}}

td {{
    color: #c5cede;
}}

.status {{
    display: inline-block;
    padding: 6px 10px;
    border-radius: 20px;
    font-size: 11px;
    font-weight: 600;
    white-space: nowrap;
}}

.status.success {{
    background: rgba(34,197,94,.13);
    color: #4ade80;
}}

.status.pending {{
    background: rgba(245,158,11,.13);
    color: #fbbf24;
}}

.status.danger {{
    background: rgba(239,68,68,.13);
    color: #f87171;
}}

.empty {{
    text-align: center;
    padding: 30px;
    color: #8492aa;
}}

.footer {{
    text-align: center;
    color: #64748b;
    font-size: 12px;
    padding: 30px 0 10px;
}}

@media(max-width:1100px) {{
    .cards {{
        grid-template-columns: repeat(2, 1fr);
    }}
}}

@media(max-width:750px) {{
    .sidebar {{
        display: none;
    }}

    .main {{
        margin-left: 0;
        width: 100%;
        padding: 20px;
    }}

    .panels {{
        grid-template-columns: 1fr;
    }}

    h1 {{
        font-size: 23px;
    }}
}}

@media(max-width:450px) {{
    .cards {{
        grid-template-columns: 1fr;
    }}

    .search {{
        width: 100%;
    }}
}}
</style>
</head>

<body>
<div class="layout">

<aside class="sidebar">
    <div class="logo">C2C<span>.</span></div>
    <div class="tagline">RECRUITMENT AUTOMATION</div>

    <div class="nav-title">WORKSPACE</div>
    <div class="nav-item active">▦ &nbsp; Dashboard</div>
    <div class="nav-item">◎ &nbsp; Job Posts</div>
    <div class="nav-item">♙ &nbsp; Recruiters</div>
    <div class="nav-item">✉ &nbsp; Email Outreach</div>
    <div class="nav-item">↻ &nbsp; Follow-ups</div>

    <div class="nav-title">INSIGHTS</div>
    <div class="nav-item">▤ &nbsp; Analytics</div>

    <div class="sidebar-bottom">
        C2C Automation System<br>
        Analytics Workspace
    </div>
</aside>

<main class="main">

<header class="topbar">
    <div>
        <h1>Recruitment Dashboard</h1>
        <p class="subtitle">Monitor your recruitment and outreach performance.</p>
    </div>
    <div class="date">
        {datetime.now().strftime("%d %b %Y | %I:%M %p")}
    </div>
</header>

<section class="welcome">
    <h2>Welcome to your C2C workspace ✨</h2>
    <p>
        Your LinkedIn recruitment and Gmail outreach activity,
        organized in one place.
    </p>
</section>

<h2 class="section-heading">Performance Overview</h2>

<section class="cards">

    <div class="card">
        <div class="card-label">Total LinkedIn Posts</div>
        <div class="card-value">{total_posts}</div>
        <div class="card-note">Collected posts</div>
    </div>

    <div class="card">
        <div class="card-label">USA Posts</div>
        <div class="card-value">{usa_posts}</div>
        <div class="card-note">Location-filtered posts</div>
    </div>

    <div class="card">
        <div class="card-label">Relevant C2C Posts</div>
        <div class="card-value">{relevant_posts}</div>
        <div class="card-note">Relevant opportunities</div>
    </div>

    <div class="card">
        <div class="card-label">Approved Recruiters</div>
        <div class="card-value">{approved}</div>
        <div class="card-note">Recruiter records</div>
    </div>

    <div class="card">
        <div class="card-label">Emails Sent</div>
        <div class="card-value">{emails_sent}</div>
        <div class="card-note">Outreach completed</div>
    </div>

    <div class="card">
        <div class="card-label">Recruiter Replies</div>
        <div class="card-value">{replies}</div>
        <div class="card-note">Detected replies</div>
    </div>

    <div class="card">
        <div class="card-label">Follow-ups Sent</div>
        <div class="card-value">{followups}</div>
        <div class="card-note">Follow-up activity</div>
    </div>

    <div class="card">
        <div class="card-label">Reply Rate</div>
        <div class="card-value">{reply_rate}%</div>
        <div class="card-note">Replies / emails sent</div>
    </div>

</section>

<h2 class="section-heading">Outreach Analytics</h2>

<section class="panels">

    <div class="panel">
        <h3>Recruitment Pipeline</h3>

        <div class="metric">
            <div class="metric-top">
                <span>USA Posts</span><b>{usa_posts}</b>
            </div>
            {bar(usa_posts, total_posts)}
        </div>

        <div class="metric">
            <div class="metric-top">
                <span>Relevant Posts</span><b>{relevant_posts}</b>
            </div>
            {bar(relevant_posts, total_posts)}
        </div>

        <div class="metric">
            <div class="metric-top">
                <span>Approved Recruiters</span><b>{approved}</b>
            </div>
            {bar(approved, total_posts)}
        </div>
    </div>

    <div class="panel">
        <h3>Email Outreach Performance</h3>

        <div class="metric">
            <div class="metric-top">
                <span>Emails Sent</span><b>{emails_sent}</b>
            </div>
            {bar(emails_sent, approved)}
        </div>

        <div class="metric">
            <div class="metric-top">
                <span>Recruiter Replies</span><b>{replies}</b>
            </div>
            {bar(replies, emails_sent)}
        </div>

        <div class="metric">
            <div class="metric-top">
                <span>Follow-ups Sent</span><b>{followups}</b>
            </div>
            {bar(followups, emails_sent)}
        </div>
    </div>

</section>

<section class="table-panel">

    <div class="table-header">
        <div>
            <h2>Recruiter Directory</h2>
            <p class="subtitle">Track recruiter communication status.</p>
        </div>

        <input
            type="text"
            id="searchInput"
            class="search"
            placeholder="Search recruiters..."
            onkeyup="searchTable()"
        >
    </div>

    <div class="table-wrap">
        <table id="recruiterTable">
            <thead>
                <tr>
                    <th>Recruiter</th>
                    <th>Email</th>
                    <th>Role</th>
                    <th>Email Status</th>
                    <th>Reply Status</th>
                    <th>Follow-up</th>
                </tr>
            </thead>

            <tbody>
                {recruiter_rows}
            </tbody>
        </table>
    </div>

</section>

<footer class="footer">
    C2C Recruitment Automation System · Analytics Dashboard
    <br><br>
    Generated on {datetime.now().strftime("%d %B %Y")}
</footer>

</main>
</div>

<script>
function searchTable() {{
    const input = document.getElementById("searchInput");
    const filter = input.value.toLowerCase();
    const rows = document.querySelectorAll("#recruiterTable tbody tr");

    rows.forEach(row => {{
        row.style.display =
            row.innerText.toLowerCase().includes(filter) ? "" : "none";
    }});
}}
</script>

</body>
</html>
"""

    with open("dashboard.html", "w", encoding="utf-8") as file:
        file.write(html_page)

    print("Professional dashboard generated successfully!")
    print("Open dashboard.html in your browser.")


if __name__ == "__main__":
    generate_dashboard()
