import csv
import os


FILES = {
    "Research Papers": "data/research_papers_clean.csv",
    "GitHub Enriched Papers": "data/research_papers_github.csv",
    "AI Jobs": "data/jobs.csv",
    "AI News": "data/news.csv"
}


def read_csv(file_path):

    if not os.path.exists(file_path):

        print(
            "File not found:",
            file_path
        )

        return []

    with open(
        file_path,
        "r",
        newline="",
        encoding="utf-8"
    ) as file:

        reader = csv.DictReader(file)

        return list(reader)


def count_unique(rows, column):

    values = set()

    for row in rows:

        value = row.get(
            column,
            ""
        ).strip()

        if value:

            values.add(value)

    return len(values)


def main():

    print()
    print("=" * 60)
    print("FINAL AI ENGINEER PROJECT REPORT")
    print("=" * 60)

    report = []

    # ------------------------------------------
    # Research Papers
    # ------------------------------------------

    papers = read_csv(
        FILES["Research Papers"]
    )

    paper_urls = count_unique(
        papers,
        "paper_url"
    )

    github_repositories = 0

    for row in papers:

        github_url = row.get(
            "github_url",
            ""
        ).strip()

        if github_url:

            github_repositories += 1

    report.append({
        "dataset": "Research Papers",
        "total_records": len(papers),
        "unique_urls": paper_urls,
        "github_repositories": github_repositories
    })

    print()
    print(
        "Research Papers:",
        len(papers)
    )

    print(
        "Unique Paper URLs:",
        paper_urls
    )

    print(
        "GitHub Repositories:",
        github_repositories
    )

    # ------------------------------------------
    # GitHub Enriched Papers
    # ------------------------------------------

    github_papers = read_csv(
        FILES["GitHub Enriched Papers"]
    )

    github_urls = count_unique(
        github_papers,
        "paper_url"
    )

    report.append({
        "dataset": "GitHub Enriched Papers",
        "total_records": len(github_papers),
        "unique_urls": github_urls,
        "github_repositories": count_unique(
            github_papers,
            "github_url"
        )
    })

    print()
    print(
        "GitHub Enriched Papers:",
        len(github_papers)
    )

    print(
        "Unique Paper URLs:",
        github_urls
    )

    # ------------------------------------------
    # Jobs
    # ------------------------------------------

    jobs = read_csv(
        FILES["AI Jobs"]
    )

    job_urls = count_unique(
        jobs,
        "url"
    )

    remote_jobs = 0

    for row in jobs:

        value = row.get(
            "is_remote",
            ""
        ).strip().lower()

        if value in [
            "true",
            "yes",
            "1"
        ]:

            remote_jobs += 1

    report.append({
        "dataset": "AI Jobs",
        "total_records": len(jobs),
        "unique_urls": job_urls,
        "github_repositories": ""
    })

    print()
    print(
        "AI Jobs:",
        len(jobs)
    )

    print(
        "Unique Job URLs:",
        job_urls
    )

    print(
        "Remote Jobs:",
        remote_jobs
    )

    # ------------------------------------------
    # News
    # ------------------------------------------

    news = read_csv(
        FILES["AI News"]
    )

    news_urls = count_unique(
        news,
        "url"
    )

    news_sources = count_unique(
        news,
        "source"
    )

    articles_with_content = 0

    for row in news:

        content = row.get(
            "content",
            ""
        ).strip()

        if content:

            articles_with_content += 1

    report.append({
        "dataset": "AI News",
        "total_records": len(news),
        "unique_urls": news_urls,
        "github_repositories": ""
    })

    print()
    print(
        "AI News:",
        len(news)
    )

    print(
        "Unique News URLs:",
        news_urls
    )

    print(
        "News Sources:",
        news_sources
    )

    print(
        "Articles With Content:",
        articles_with_content
    )

    # ------------------------------------------
    # Save final report
    # ------------------------------------------

    output_file = "data/final_report.csv"

    with open(
        output_file,
        "w",
        newline="",
        encoding="utf-8"
    ) as file:

        fieldnames = [
            "dataset",
            "total_records",
            "unique_urls",
            "github_repositories"
        ]

        writer = csv.DictWriter(
            file,
            fieldnames=fieldnames
        )

        writer.writeheader()

        writer.writerows(
            report
        )

    print()
    print("=" * 60)
    print(
        "FINAL REPORT CREATED SUCCESSFULLY!"
    )
    print(
        "Saved to:",
        output_file
    )
    print("=" * 60)


main()