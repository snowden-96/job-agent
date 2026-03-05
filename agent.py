import schedule
import time
import json
from job_scraper import fetch_jobs
from notifier import send_email

# Load seen links at startup
try:
    with open('seen_links.json', 'r') as f:
        seen_links = set(json.load(f))
except FileNotFoundError:
    seen_links = set()

def run_agent():
    print("Scanning for jobs...")
    jobs = fetch_jobs()
    new_jobs = [job for job in jobs if job['link'] not in seen_links]
    for job in new_jobs:
        seen_links.add(job['link'])
    
    # Save updated seen_links to file
    with open('seen_links.json', 'w') as f:
        json.dump(list(seen_links), f)
    
    if new_jobs:
        send_email(new_jobs)
    else:
        print("No new jobs found.")

schedule.every(2).hours.do(run_agent)

run_agent()  # Run immediately on startup

while True:
    schedule.run_pending()
    time.sleep(60)  # Check every minute