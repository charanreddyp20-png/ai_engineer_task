import asyncio
import aiohttp
import csv
import xml.etree.ElementTree as ET
import json
from datetime import datetime, timezone, timedelta
from email.utils import parsedate_to_datetime


OUTPUT_FILE = "data/jobs.csv"


# Machine-readable job feeds
JOB_FEEDS = {
    "Artificial Intelligence Jobs":
        "https://artificialintelligencejobs.co.uk/feed.xml",

    "Himalayas":
        "https://himalayas.app/jobs/rss",

    "Remote First Jobs AI":
        "https://remotefirstjobs.com/rss/jobs/artificial-intelligence.rss",

    "Remote First Jobs Machine Learning":
        "https://remotefirstjobs.com/rss/jobs/machine-learning.rss",

    "Remote First Jobs Data Science":
        "https://remotefirstjobs.com/rss/jobs/data-science.rss"
}


AI_KEYWORDS = [
    "ai",
    "artificial intelligence",
    "machine learning",
    "ml ",
    "deep learning",
    "data scientist",
    "data science",
    "llm",
    "large language model",
    "nlp",
    "natural language processing",
    "computer vision",
    "robotics",
    "research scientist",
    "research engineer"
]


def is_ai_job(title, description):

    text = (
        (title or "") + " " +
        (description or "")
    ).lower()

    for keyword in AI_KEYWORDS:

        if keyword == "ai":

            # Match AI as a separate word.
            words = text.replace(
                "-", " "
            ).split()

            if "ai" in words:
                return True

        elif keyword in text:

            return True

    return False


def parse_date(date_text):

    if not date_text:
        return None

    date_text = date_text.strip()

    # RSS date:
    # Wed, 15 Aug 2026 10:30:00 GMT
    try:

        date_value = parsedate_to_datetime(
            date_text
        )

        if date_value.tzinfo is None:

            date_value = date_value.replace(
                tzinfo=timezone.utc
            )

        return date_value.astimezone(
            timezone.utc
        )

    except Exception:
        pass

    # ISO date
    try:

        date_value = datetime.fromisoformat(
            date_text.replace(
                "Z",
                "+00:00"
            )
        )

        if date_value.tzinfo is None:

            date_value = date_value.replace(
                tzinfo=timezone.utc
            )

        return date_value.astimezone(
            timezone.utc
        )

    except Exception:
        return None


def within_24_hours(date_value):

    if date_value is None:
        return False

    now = datetime.now(timezone.utc)

    age = now - date_value

    return (
        timedelta(0)
        <= age
        <= timedelta(hours=24)
    )


def get_xml_text(element, tag):

    child = element.find(tag)

    if child is None:
        return ""

    return (
        child.text or ""
    ).strip()


def parse_rss(
    xml_data,
    source_name
):

    jobs = []

    try:

        root = ET.fromstring(
            xml_data
        )

    except Exception as e:

        print(
            "XML parsing error:",
            e
        )

        return jobs

    # RSS format
    items = root.findall(
        ".//item"
    )

    # Atom format fallback
    if not items:

        items = root.findall(
            ".//{http://www.w3.org/2005/Atom}entry"
        )

    for item in items:

        # RSS
        title = get_xml_text(
            item,
            "title"
        )

        description = get_xml_text(
            item,
            "description"
        )

        link = get_xml_text(
            item,
            "link"
        )

        pub_date = get_xml_text(
            item,
            "pubDate"
        )

        # Atom fallback
        if not title:

            title = get_xml_text(
                item,
                "{http://www.w3.org/2005/Atom}title"
            )

        if not description:

            description = get_xml_text(
                item,
                "{http://www.w3.org/2005/Atom}summary"
            )

        if not link:

            link_element = item.find(
                "{http://www.w3.org/2005/Atom}link"
            )

            if link_element is not None:

                link = (
                    link_element.get(
                        "href"
                    ) or ""
                )

        if not pub_date:

            pub_date = get_xml_text(
                item,
                "{http://www.w3.org/2005/Atom}published"
            )

        if not title or not link:

            continue

        # Only AI-related jobs
        if not is_ai_job(
            title,
            description
        ):

            continue

        published = parse_date(
            pub_date
        )

        # We MUST be able to verify the date
        if published is None:

            continue

        # Keep only jobs from last 24 hours
        if not within_24_hours(
            published
        ):

            continue

        jobs.append({
            "company": "",
            "role": title,
            "date": published.isoformat(),
            "is_remote": "Yes",
            "role_family": "Engineering",
            "source": source_name,
            "url": link
        })

    return jobs


async def fetch_feed(
    session,
    source_name,
    feed_url
):

    print()
    print(
        "Checking:",
        source_name
    )

    try:

        headers = {
            "User-Agent":
                "AI-Engineer-Task/1.0"
        }

        async with session.get(
            feed_url,
            headers=headers,
            timeout=aiohttp.ClientTimeout(
                total=30
            )
        ) as response:

            print(
                "Status:",
                response.status
            )

            if response.status != 200:

                print(
                    "Feed unavailable"
                )

                return []

            content = await response.text()

            jobs = parse_rss(
                content,
                source_name
            )

            print(
                "Fresh AI jobs found:",
                len(jobs)
            )

            return jobs

    except Exception as e:

        print(
            "Error:",
            e
        )

        return []


async def main():

    all_jobs = []

    async with aiohttp.ClientSession() as session:

        tasks = []

        for source_name, feed_url in JOB_FEEDS.items():

            tasks.append(
                fetch_feed(
                    session,
                    source_name,
                    feed_url
                )
            )

        results = await asyncio.gather(
            *tasks
        )

        for jobs in results:

            all_jobs.extend(
                jobs
            )

    # Remove duplicate URLs
    unique_jobs = {}

    for job in all_jobs:

        url = job["url"]

        if url not in unique_jobs:

            unique_jobs[url] = job

    all_jobs = list(
        unique_jobs.values()
    )

    print()
    print(
        "Total fresh unique AI jobs:",
        len(all_jobs)
    )

    # Save CSV
    with open(
        OUTPUT_FILE,
        "w",
        newline="",
        encoding="utf-8"
    ) as file:

        fieldnames = [
            "company",
            "role",
            "date",
            "is_remote",
            "role_family",
            "source",
            "url"
        ]

        writer = csv.DictWriter(
            file,
            fieldnames=fieldnames
        )

        writer.writeheader()

        writer.writerows(
            all_jobs
        )

    print(
        "Jobs CSV created successfully!"
    )

    print(
        "Saved to:",
        OUTPUT_FILE
    )


asyncio.run(main()) 