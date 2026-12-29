import requests
import os
import smtplib

from email.mime.text import MIMEText
from dotenv import load_dotenv

load_dotenv()


def main():
    print("Searching remote jobs...")

    response = requests.get(
        "https://remotive.com/api/remote-jobs",
        params={"limit": 50},
        timeout=30
    )

    response.raise_for_status()
    jobs = response.json().get("jobs", [])

    if not jobs:
        print("No jobs found.")
        return

    sender = os.getenv("GMAIL_ADDRESS")
    password = os.getenv("GMAIL_APP_PASSWORD")

    if not sender or not password:
        raise ValueError("Gmail secrets missing!")

    body = "AI Remote Job Agent found jobs:\n\n"

    for job in jobs:
        body += f"""
Title: {job.get('title')}
Company: {job.get('company_name')}
Category: {job.get('category')}
Location: {job.get('candidate_required_location')}
Salary: {job.get('salary') or 'Not mentioned'}
Apply: {job.get('url')}

------------------------------
"""

    message = MIMEText(body)
    message["Subject"] = f"Remote Job Alert - {len(jobs)} Jobs"
    message["From"] = sender
    message["To"] = sender

    with smtplib.SMTP_SSL("smtp.gmail.com", 465) as smtp:
        smtp.login(sender, password)
        smtp.send_message(message)

    print(f"Successfully emailed {len(jobs)} jobs!")


if __name__ == "__main__":
    main()