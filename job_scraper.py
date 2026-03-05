import feedparser
import os
from dotenv import load_dotenv

load_dotenv()
KEYWORDS = os.getenv("KEYWORDS", "").split(", ")

SOURCES = [
    # ── General remote job boards ──────────────────────────────────────────
    'https://remoteok.com/remote-jobs.rss',
    'https://weworkremotely.com/categories/remote-programming-jobs.rss',
    'https://weworkremotely.com/categories/remote-devops-sysadmin-jobs.rss',
    'https://weworkremotely.com/categories/remote-full-stack-programming-jobs.rss',
    'https://weworkremotely.com/remote-jobs.rss',
    'https://jobicy.com/?feed=job_feed',
    'https://jobicy.com/?feed=job_feed&job_category=engineering',
    'https://jobicy.com/?feed=job_feed&job_category=data-science',
    'https://remotive.com/rss/remote-jobs',
    'https://remotive.com/rss/remote-jobs/software-dev',
    'https://remotive.com/rss/remote-jobs/devops',
    'https://remotive.com/rss/remote-jobs/data',
    # ── Wellfound (AngelList) ──────────────────────────────────────────────
    'https://wellfound.com/jobs.rss',
    # ── NoDesk / Himalayas ────────────────────────────────────────────────
    'https://nodesk.co/remote-jobs/rss.xml',
    'https://himalayas.app/jobs/rss',
    # ── Niche / regional boards ───────────────────────────────────────────
    'https://euremotejobs.com/feed/',
    'https://remoteleaf.com/feed',
]

DEFAULT_KEYWORDS = [
    # Languages
    "python", "javascript", "typescript", "golang", "go", "rust", "java",
    "kotlin", "swift", "ruby", "php", "scala", "elixir", "c++", "c#",
    # Roles
    "software engineer", "software developer", "backend", "backend engineer",
    "frontend", "frontend engineer", "full stack", "fullstack",
    "devops", "platform engineer", "site reliability", "sre",
    "data engineer", "data scientist", "ml engineer", "machine learning",
    "ai engineer", "llm", "nlp", "computer vision",
    "mobile developer", "ios developer", "android developer",
    "security engineer", "cloud engineer",
    # Frameworks / tools
    "react", "next.js", "vue", "angular", "svelte",
    "django", "fastapi", "flask", "rails", "laravel",
    "node.js", "express", "graphql", "rest api",
    "kubernetes", "docker", "terraform", "ansible",
    "aws", "gcp", "azure",
    "postgresql", "mysql", "mongodb", "redis", "elasticsearch",
    # Work style signals
    "remote", "async", "distributed team", "fully remote",
]

# Merge .env-supplied keywords with defaults; deduplicate
_env_keywords = [k.strip().lower() for k in KEYWORDS if k.strip()]
ACTIVE_KEYWORDS = list({*DEFAULT_KEYWORDS, *_env_keywords})


def fetch_jobs():
    found = []
    seen_in_run: set[str] = set()

    for url in SOURCES:
        try:
            feed = feedparser.parse(url)
        except Exception as e:
            print(f"[WARN] Could not fetch {url}: {e}")
            continue

        for entry in feed.entries:
            link = entry.get('link', '')
            if not link or link in seen_in_run:
                continue  # skip cross-source duplicates

            title   = entry.get('title',   '').lower()
            summary = entry.get('summary', '').lower()

            if any(k in title or k in summary for k in ACTIVE_KEYWORDS):
                seen_in_run.add(link)
                found.append({
                    'title':     entry.get('title'),
                    'link':      link,
                    'source':    feed.feed.get('title', url),
                    'published': entry.get('published', 'N/A'),
                })

    print(f"[INFO] Fetched {len(found)} matching job(s) across {len(SOURCES)} sources.")
    return found  # ← was inside the for-loop before (bug fix)