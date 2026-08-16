import csv

file_path = "data/research_papers.csv"

titles = []
paper_urls = []

with open(
    file_path,
    "r",
    encoding="utf-8"
) as file:

    reader = csv.DictReader(file)

    for row in reader:

        titles.append(
            row["title"].strip().lower()
        )

        paper_urls.append(
            row["paper_url"].strip()
        )


# Find duplicate titles
duplicate_titles = (
    len(titles) - len(set(titles))
)

# Find duplicate URLs
duplicate_urls = (
    len(paper_urls) - len(set(paper_urls))
)

print("Total papers:", len(titles))
print("Unique titles:", len(set(titles)))
print("Duplicate titles:", duplicate_titles)

print()

print("Unique paper URLs:", len(set(paper_urls)))
print("Duplicate paper URLs:", duplicate_urls)