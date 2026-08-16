import csv

file_path = "data/research_papers_clean.csv"

with open(file_path, "r", encoding="utf-8") as file:
    reader = csv.DictReader(file)
    rows = list(reader)

print("Total papers:", len(rows))

urls = [row["paper_url"] for row in rows]

print("Unique URLs:", len(set(urls)))
print("Duplicate URLs:", len(urls) - len(set(urls)))

if len(rows) >= 1000 and len(urls) == len(set(urls)):
    print("SUCCESS: 1000+ unique papers verified!")
else:
    print("Need more unique papers.")