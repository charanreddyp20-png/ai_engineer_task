import asyncio
import aiohttp
import xml.etree.ElementTree as ET
import csv
import os


ARXIV_URL = (
    "https://export.arxiv.org/api/query"
    "?search_query=cat:cs.AI"
    "&start=900"
    "&max_results=200"
)


async def find_github_repo(session, paper_url):

    # Get arXiv ID
    arxiv_id = paper_url.rstrip("/").split("/")[-1]

    # Remove version number
    if "v" in arxiv_id:
        arxiv_id = arxiv_id.split("v")[0]

    github_api = "https://api.github.com/search/repositories"

    params = {
        "q": arxiv_id,
        "per_page": 5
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

            for repo in repositories:

                full_name = repo["full_name"]
                description = repo.get("description") or ""

                text = (
                    full_name + " " + description
                ).lower()

                # Only accept if arXiv ID is explicitly present
                if arxiv_id.lower() in text:

                    return (
                        repo["html_url"],
                        repo["stargazers_count"]
                    )

            return "", ""

    except Exception as e:

        print("GitHub error:", e)

        return "", ""


async def get_research_papers():

    async with aiohttp.ClientSession() as session:

        async with session.get(ARXIV_URL) as response:

            print("Status:", response.status)

            xml_data = await response.text()

            root = ET.fromstring(xml_data)

            namespace = {
                "atom": "http://www.w3.org/2005/Atom"
            }

            papers = root.findall(
                "atom:entry",
                namespace
            )

            print(
                "Number of papers:",
                len(papers)
            )

            csv_file = "data/research_papers.csv"

            # Check whether CSV already exists
            file_exists = os.path.exists(csv_file)

            # Append instead of overwrite
            with open(
                csv_file,
                "a",
                newline="",
                encoding="utf-8"
            ) as file:

                writer = csv.writer(file)

                # Write header only if file doesn't exist
                if not file_exists:

                    writer.writerow([
                        "title",
                        "authors",
                        "paper_url",
                        "github_url",
                        "github_stars",
                        "published_date"
                    ])

                for i, paper in enumerate(
                    papers,
                    start=1
                ):

                    title = paper.find(
                        "atom:title",
                        namespace
                    )

                    published = paper.find(
                        "atom:published",
                        namespace
                    )

                    paper_url = paper.find(
                        "atom:id",
                        namespace
                    )

                    # Get authors
                    author_elements = paper.findall(
                        "atom:author",
                        namespace
                    )

                    authors = []

                    for author in author_elements:

                        name = author.find(
                            "atom:name",
                            namespace
                        )

                        if name is not None:
                            authors.append(
                                name.text
                            )

                    authors_text = ", ".join(
                        authors
                    )

                    # Find GitHub repository
                    github_url, github_stars = (
                        await find_github_repo(
                            session,
                            paper_url.text
                        )
                    )

                    # Save paper
                    writer.writerow([
                        title.text.strip(),
                        authors_text,
                        paper_url.text,
                        github_url,
                        github_stars,
                        published.text
                    ])

                    print(
                        "Saved paper",
                        i
                    )

                    if github_url:

                        print(
                            "GitHub:",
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

                    print("-" * 50)


asyncio.run(
    get_research_papers()
)