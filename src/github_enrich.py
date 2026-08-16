import csv
import asyncio
import aiohttp
import os


INPUT_FILE = "data/research_papers_clean.csv"
OUTPUT_FILE = "data/research_papers_github.csv"


async def find_github_repo(session, title):

    github_api = "https://api.github.com/search/repositories"

    params = {
        "q": title,
        "per_page": 10
    }

    headers = {
        "Accept": "application/vnd.github+json",
        "User-Agent": "AI-Engineer-Task"
    }

    try:

        async with session.get(
            github_api,
            params=params,
            headers=headers
        ) as response:

            if response.status != 200:
                return "", ""

            data = await response.json()

            repositories = data.get("items", [])

            if not repositories:
                return "", ""

            # Check repositories for a strong title match
            title_words = set(
                title.lower().split()
            )

            for repo in repositories:

                repo_name = repo.get(
                    "name", ""
                ).lower()

                description = (
                    repo.get("description") or ""
                ).lower()

                repo_text = (
                    repo_name + " " + description
                )

                matches = sum(
                    1
                    for word in title_words
                    if len(word) > 3
                    and word in repo_text
                )

                # Require several matching words
                if matches >= 3:

                    return (
                        repo["html_url"],
                        repo["stargazers_count"]
                    )

            return "", ""

    except Exception as e:

        print("GitHub error:", e)

        return "", ""


async def enrich_papers():

    # Read clean CSV
    with open(
        INPUT_FILE,
        "r",
        encoding="utf-8"
    ) as file:

        reader = csv.DictReader(file)

        papers = list(reader)

    print(
        "Papers loaded:",
        len(papers)
    )

    async with aiohttp.ClientSession() as session:

        for i, paper in enumerate(
            papers,
            start=1
        ):

            title = paper["title"]

            print()
            print(
                "Checking paper",
                i,
                "of",
                len(papers)
            )

            github_url, github_stars = (
                await find_github_repo(
                    session,
                    title
                )
            )

            paper["github_url"] = github_url
            paper["github_stars"] = github_stars

            if github_url:

                print(
                    "GitHub found:",
                    github_url
                )

                print(
                    "Stars:",
                    github_stars
                )

            else:

                print(
                    "GitHub: Not found"
                )

            # Small delay
            await asyncio.sleep(0.2)

    # Save enriched CSV
    with open(
        OUTPUT_FILE,
        "w",
        newline="",
        encoding="utf-8"
    ) as file:

        fieldnames = [
            "title",
            "authors",
            "paper_url",
            "github_url",
            "github_stars",
            "published_date"
        ]

        writer = csv.DictWriter(
            file,
            fieldnames=fieldnames
        )

        writer.writeheader()

        writer.writerows(papers)

    print()
    print(
        "GitHub enrichment completed!"
    )

    print(
        "Saved to:",
        OUTPUT_FILE
    )


asyncio.run(enrich_papers())