import asyncio
import aiohttp
import csv
import xml.etree.ElementTree as ET
from datetime import datetime, timezone, timedelta
from email.utils import parsedate_to_datetime
from bs4 import BeautifulSoup
import warnings

from bs4 import MarkupResemblesLocatorWarning

warnings.filterwarnings(
    "ignore",
    category=MarkupResemblesLocatorWarning
)


OUTPUT_FILE = "data/news.csv"


NEWS_SOURCES = {
    "Google AI Blog":
        "https://blog.google/technology/ai/rss/",

    "MIT Technology Review AI":
        "https://www.technologyreview.com/topic/artificial-intelligence/feed/",

    "VentureBeat AI":
        "https://venturebeat.com/category/ai/feed/",

    "TechCrunch AI":
        "https://techcrunch.com/category/artificial-intelligence/feed/",

    "The Verge AI":
        "https://www.theverge.com/rss/ai-artificial-intelligence/index.xml"
}


# --------------------------------------------------
# DATE PARSING
# --------------------------------------------------

def parse_date(date_text):

    if not date_text:
        return None

    date_text = date_text.strip()

    # RSS date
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


# --------------------------------------------------
# 24-HOUR CHECK
# --------------------------------------------------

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


# --------------------------------------------------
# CLEAN HTML
# --------------------------------------------------

def clean_text(text):

    if not text:
        return ""

    soup = BeautifulSoup(
        text,
        "html.parser"
    )

    return soup.get_text(
        " ",
        strip=True
    )


# --------------------------------------------------
# GET XML TEXT
# --------------------------------------------------

def get_xml_text(element, tag):

    child = element.find(tag)

    if child is None:
        return ""

    return clean_text(
        child.text
    )


# --------------------------------------------------
# GET ATOM LINK
# --------------------------------------------------

def get_atom_link(item):

    link_element = item.find(
        "{http://www.w3.org/2005/Atom}link"
    )

    if link_element is None:
        return ""

    return (
        link_element.get("href")
        or ""
    )


# --------------------------------------------------
# PARSE NEWS FEED
# --------------------------------------------------

def parse_feed(
    xml_data,
    source_name
):

    articles = []

    try:

        root = ET.fromstring(
            xml_data
        )

    except Exception as e:

        print(
            "XML parsing error:",
            e
        )

        return articles, {
            "total": 0,
            "no_date": 0,
            "old": 0,
            "fresh": 0
        }

    # RSS format
    items = root.findall(
        ".//item"
    )

    # Atom format
    if not items:

        items = root.findall(
            ".//{http://www.w3.org/2005/Atom}entry"
        )

    stats = {
        "total": len(items),
        "no_date": 0,
        "old": 0,
        "fresh": 0
    }

    for item in items:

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

        published_text = get_xml_text(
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

        if not published_text:

            published_text = get_xml_text(
                item,
                "{http://www.w3.org/2005/Atom}published"
            )

        if not link:

            link = get_atom_link(
                item
            )

        # Ignore incomplete entries
        if not title or not link:

            continue

        published = parse_date(
            published_text
        )

        if published is None:

            stats["no_date"] += 1

            continue

        if not within_24_hours(
            published
        ):

            stats["old"] += 1

            continue

        stats["fresh"] += 1

        articles.append({
            "title": title,
            "source": source_name,
            "published_date": published.isoformat(),
            "url": link,
            "content": "",
            "rss_description": description
        })

    return articles, stats


# --------------------------------------------------
# EXTRACT FULL ARTICLE TEXT
# --------------------------------------------------

async def extract_article_text(
    session,
    url
):

    try:

        headers = {
            "User-Agent": (
                "Mozilla/5.0 "
                "(Windows NT 10.0; Win64; x64) "
                "AppleWebKit/537.36 "
                "(KHTML, like Gecko) "
                "Chrome/151.0 Safari/537.36"
            )
        }

        async with session.get(
            url,
            headers=headers,
            timeout=aiohttp.ClientTimeout(
                total=30
            )
        ) as response:

            if response.status != 200:

                return "", (
                    "Article HTTP status "
                    + str(response.status)
                )

            html = await response.text()

            soup = BeautifulSoup(
                html,
                "html.parser"
            )

            # Remove unnecessary elements
            for tag in soup([
                "script",
                "style",
                "nav",
                "header",
                "footer",
                "aside",
                "form",
                "noscript"
            ]):

                tag.decompose()

            # Try article first
            article = soup.find(
                "article"
            )

            # Try main if article doesn't exist
            if article is None:

                article = soup.find(
                    "main"
                )

            # Last fallback
            if article is None:

                article = soup.body

            if article is None:

                return "", (
                    "No article body found"
                )

            paragraphs = article.find_all(
                "p"
            )

            text_parts = []

            for paragraph in paragraphs:

                text = paragraph.get_text(
                    " ",
                    strip=True
                )

                # Ignore very short navigation text
                if len(text) >= 40:

                    text_parts.append(
                        text
                    )

            content = "\n".join(
                text_parts
            )

            if not content:

                return "", (
                    "No paragraph text found"
                )

            return content.strip(), "OK"

    except Exception as e:

        return "", (
            "Extraction error: "
            + str(e)
        )


# --------------------------------------------------
# PROCESS ONE ARTICLE
# --------------------------------------------------

async def process_article(
    session,
    article
):

    content, status = await extract_article_text(
        session,
        article["url"]
    )

    # Use full article text when available
    if content:

        article["content"] = content

    # Fallback to RSS description
    # only if full article page could not
    # be extracted.
    else:

        article["content"] = article[
            "rss_description"
        ]

    # Remove temporary field
    if "rss_description" in article:

        del article[
            "rss_description"
        ]

    return article, status


# --------------------------------------------------
# FETCH ONE SOURCE
# --------------------------------------------------

async def fetch_source(
    session,
    source_name,
    feed_url
):

    print()
    print(
        "=" * 60
    )

    print(
        "SOURCE:",
        source_name
    )

    print(
        "URL:",
        feed_url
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
                "HTTP Status:",
                response.status
            )

            if response.status != 200:

                print(
                    "DIAGNOSIS: "
                    "Feed unavailable."
                )

                return []

            xml_data = await response.text()

            articles, stats = parse_feed(
                xml_data,
                source_name
            )

            print(
                "Feed items:",
                stats["total"]
            )

            print(
                "Missing/invalid dates:",
                stats["no_date"]
            )

            print(
                "Older than 24 hours:",
                stats["old"]
            )

            print(
                "Fresh within 24 hours:",
                stats["fresh"]
            )

            if stats["fresh"] == 0:

                if stats["total"] == 0:

                    print(
                        "DIAGNOSIS: "
                        "No feed items found."
                    )

                elif (
                    stats["no_date"]
                    == stats["total"]
                ):

                    print(
                        "DIAGNOSIS: "
                        "No usable publication dates."
                    )

                elif stats["old"] > 0:

                    print(
                        "DIAGNOSIS: "
                        "Articles exist, but "
                        "none are within 24 hours."
                    )

            return articles

    except Exception as e:

        print(
            "DIAGNOSIS: Request error."
        )

        print(
            "ERROR:",
            e
        )

        return []


# --------------------------------------------------
# MAIN
# --------------------------------------------------

async def main():

    all_articles = []

    async with aiohttp.ClientSession() as session:

        # ------------------------------------------
        # STEP 1
        # Get fresh articles from all sources
        # ------------------------------------------

        tasks = []

        for source_name, feed_url in NEWS_SOURCES.items():

            tasks.append(
                fetch_source(
                    session,
                    source_name,
                    feed_url
                )
            )

        results = await asyncio.gather(
            *tasks
        )

        for articles in results:

            all_articles.extend(
                articles
            )

        # ------------------------------------------
        # STEP 2
        # Extract article text
        # ------------------------------------------

        print()
        print(
            "=" * 60
        )

        print(
            "NOW EXTRACTING ARTICLE TEXT"
        )

        print(
            "=" * 60
        )

        content_tasks = []

        for article in all_articles:

            content_tasks.append(
                process_article(
                    session,
                    article
                )
            )

        processed_results = await asyncio.gather(
            *content_tasks
        )

    # ------------------------------------------
    # STEP 3
    # Check extraction
    # ------------------------------------------

    final_articles = []

    extraction_failures = 0

    for article, status in processed_results:

        if article["content"]:

            final_articles.append(
                article
            )

        else:

            extraction_failures += 1

            print()
            print(
                "Extraction failed:"
            )

            print(
                article["title"]
            )

            print(
                "Reason:",
                status
            )

    # ------------------------------------------
    # STEP 4
    # Remove duplicate URLs
    # ------------------------------------------

    unique_articles = {}

    for article in final_articles:

        url = article["url"]

        if url not in unique_articles:

            unique_articles[url] = article

    final_articles = list(
        unique_articles.values()
    )

    # ------------------------------------------
    # STEP 5
    # Final statistics
    # ------------------------------------------

    print()
    print(
        "=" * 60
    )

    print(
        "FINAL NEWS STATISTICS"
    )

    print(
        "=" * 60
    )

    print(
        "Fresh articles before extraction:",
        len(all_articles)
    )

    print(
        "Extraction failures:",
        extraction_failures
    )

    print(
        "Total fresh unique AI news:",
        len(final_articles)
    )

    # ------------------------------------------
    # STEP 6
    # Show sample articles
    # ------------------------------------------

    for article in final_articles[:5]:

        print()
        print(
            "Article:",
            article["title"]
        )

        print(
            "Source:",
            article["source"]
        )

        print(
            "Published:",
            article["published_date"]
        )

        print(
            "Content characters:",
            len(article["content"])
        )

    # ------------------------------------------
    # STEP 7
    # Save CSV
    # ------------------------------------------

    with open(
        OUTPUT_FILE,
        "w",
        newline="",
        encoding="utf-8"
    ) as file:

        fieldnames = [
            "title",
            "source",
            "published_date",
            "url",
            "content"
        ]

        writer = csv.DictWriter(
            file,
            fieldnames=fieldnames,
            extrasaction="ignore"
        )

        writer.writeheader()

        writer.writerows(
            final_articles
        )

    print()
    print(
        "News CSV created successfully!"
    )

    print(
        "Saved to:",
        OUTPUT_FILE
    )


# --------------------------------------------------
# START
# --------------------------------------------------

asyncio.run(
    main()
) 