import smtplib
from email.mime.multipart import MIMEMultipart
from email.mime.text import MIMEText
import os

def send_email(jobs):
    if not jobs:
        return
    
    sender = os.getenv("EMAIL_SENDER")
    password = os.getenv("EMAIL_PASSWORD")
    receiver = os.getenv("EMAIL_RECEIVER")

    msg = MIMEMultipart('alternative')
    msg['Subject'] = f'job agent: {len(jobs)} new job(s) found'
    msg['From'] = sender
    msg['To'] = receiver

    html = '<h2>New Jobs Found</h2><ul>'
    for job in jobs:
        html += (f'<li><a href="{job["link"]}">{job["title"]}</a>'
                 f' - {job["source"]} ({job["published"]})</li>')
    html += '</ul>'

    msg.attach(MIMEText(html, 'html'))
    with smtplib.SMTP_SSL('smtp.gmail.com', 465) as server:
        server.login(sender, password)
        server.sendmail(sender, receiver, msg.as_string())
        print(f"Email sent with {len(jobs)} job(s).")

