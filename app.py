
from flask import Flask, render_template
import requests
import os
import smtplib

from dotenv import load_dotenv
from email.mime.text import MIMEText
from email.mime.multipart import MIMEMultipart

load_dotenv()

app = Flask(__name__)


def send_job_email(jobs):

    sender = os.getenv("GMAIL_ADDRESS")
    password = os.getenv("GMAIL_APP_PASSWORD")

    if not sender or not password:
        return "Gmail settings missing hain. .env file check karein."

    message = MIMEMultipart()
    message["From"] = sender
    message["To"] = sender
    message["Subject"] = f"AI Job Agent: {len(jobs)} Remote Jobs Found"

    body = "Your Remote Job Agent found these jobs:\n\n"

    for job in jobs:
        body += f"""
Job: {job.get('title', 'N/A')}
Company: {job.get('company_name', 'N/A')}
Category: {job.get('category', 'N/A')}
Location: {job.get('candidate_required_location', 'N/A')}
Salary: {job.get('salary', 'Not mentioned')}
Apply: {job.get('url', 'N/A')}

----------------------------------------
"""

    message.attach(MIMEText(body, "plain"))

    try:
        with smtplib.SMTP_SSL("smtp.gmail.com", 465) as server:
            server.login(sender, password)
            server.send_message(message)

        return "Job alert successfully Gmail par bhej diya gaya!"

    except Exception as e:
        return f"Email send nahi hui: {e}"


@app.route("/")
def home():
    return render_template("index.html", jobs=[], error=None, notice=None)


@app.route("/search", methods=["POST"])
def search():

    try:
        response = requests.get(
            "https://remotive.com/api/remote-jobs",
            params={"limit": 50},
            timeout=20
        )

        response.raise_for_status()

        jobs = response.json().get("jobs", [])

        if jobs:
            notice = send_job_email(jobs)
        else:
            notice = "Koi job nahi mili."

        return render_template(
            "index.html",
            jobs=jobs,
            error=None,
            notice=notice
        )

    except requests.RequestException as e:

        return render_template(
            "index.html",
            jobs=[],
            error=str(e),
            notice=None
        )


if __name__ == "__main__":
    app.run(debug=True)
