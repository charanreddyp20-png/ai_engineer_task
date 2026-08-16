import csv

file_path = "data/research_papers_github.csv"

with open(file_path, "r", encoding="utf-8") as file:
    reader = csv.DictReader(file)
    rows = list(reader)

print("Total papers:", len(rows))

github_count = 0

for row in rows:
    if row["github_url"].strip():
        github_count += 1

print("Papers with GitHub:", github_count)
print("Papers without GitHub:", len(rows) - github_count)

urls = [row["paper_url"].strip() for row in rows]

print("Unique paper URLs:", len(set(urls)))
print("Duplicate paper URLs:", len(urls) - len(set(urls)))

if len(rows) >= 1000 and len(urls) == len(set(urls)):
    print("SUCCESS: Research paper dataset verified!")
else:
    print("Dataset needs attention.")