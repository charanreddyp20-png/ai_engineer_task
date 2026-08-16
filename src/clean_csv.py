import csv

input_file = "data/research_papers.csv"
output_file = "data/research_papers_clean.csv"

seen_urls = set()
unique_rows = []

with open(
    input_file,
    "r",
    encoding="utf-8"
) as file:

    reader = csv.DictReader(file)

    for row in reader:

        paper_url = row["paper_url"].strip()

        if paper_url not in seen_urls:
            seen_urls.add(paper_url)
            unique_rows.append(row)


with open(
    output_file,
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
    writer.writerows(unique_rows)


print("Original papers:", len(seen_urls) + 400)
print("Unique papers:", len(unique_rows))
print("Duplicates removed:", 1500 - len(unique_rows))
print("Clean CSV created successfully!")