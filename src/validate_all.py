import csv
import os
from datetime import datetime


# --------------------------------------------------
# FILES TO VALIDATE
# --------------------------------------------------

FILES = {
    "Research Papers": "data/research_papers.csv",
    "Research Papers Clean": "data/research_papers_clean.csv",
    "Research Papers GitHub": "data/research_papers_github.csv",
    "Jobs": "data/jobs.csv",
    "News": "data/news.csv"
}


# --------------------------------------------------
# EXPECTED COLUMNS
# --------------------------------------------------

EXPECTED_COLUMNS = {
    "Research Papers": [
        "title",
        "authors",
        "paper_url",
        "github_url",
        "github_stars",
        "published_date"
    ],

    "Research Papers Clean": [
        "title",
        "authors",
        "paper_url",
        "github_url",
        "github_stars",
        "published_date"
    ],

    "Research Papers GitHub": [
        "title",
        "authors",
        "paper_url",
        "github_url",
        "github_stars",
        "published_date"
    ],

    "Jobs": [
        "company",
        "role",
        "date",
        "is_remote",
        "role_family",
        "source",
        "url"
    ],

    "News": [
        "title",
        "source",
        "published_date",
        "url",
        "content"
    ]
}


# --------------------------------------------------
# VALIDATE ONE CSV
# --------------------------------------------------

def validate_csv(name, file_path):

    print()
    print("=" * 70)
    print("CHECKING:", name)
    print("=" * 70)

    # Check file exists
    if not os.path.exists(file_path):

        print("ERROR: File not found")
        print("Path:", file_path)

        return

    try:

        with open(
            file_path,
            "r",
            newline="",
            encoding="utf-8"
        ) as file:

            reader = csv.DictReader(file)

            columns = reader.fieldnames

            print()
            print("Columns found:")
            print(columns)

            # --------------------------------------
            # Check columns
            # --------------------------------------

            expected = EXPECTED_COLUMNS[name]

            missing_columns = [
                column
                for column in expected
                if column not in columns
            ]

            extra_columns = [
                column
                for column in columns
                if column not in expected
            ]

            if not missing_columns:

                print(
                    "Column check: PASS"
                )

            else:

                print(
                    "Column check: FAIL"
                )

                print(
                    "Missing columns:",
                    missing_columns
                )

            if extra_columns:

                print(
                    "Extra columns:",
                    extra_columns
                )

            # --------------------------------------
            # Read rows
            # --------------------------------------

            rows = list(reader)

            total_rows = len(rows)

            print()
            print(
                "Total rows:",
                total_rows
            )

            # --------------------------------------
            # Missing values
            # --------------------------------------

            missing_values = 0

            for row in rows:

                for column in expected:

                    value = row.get(
                        column,
                        ""
                    )

                    if value is None or not value.strip():

                        missing_values += 1

            print(
                "Missing values:",
                missing_values
            )

            if missing_values == 0:

                print(
                    "Missing-value check: PASS"
                )

            else:

                print(
                    "Missing-value check: WARNING"
                )

            # --------------------------------------
            # URL duplicate check
            # --------------------------------------

            url_column = None

            if "paper_url" in expected:

                url_column = "paper_url"

            elif "url" in expected:

                url_column = "url"

            if url_column:

                urls = []

                for row in rows:

                    url = row.get(
                        url_column,
                        ""
                    ).strip()

                    if url:

                        urls.append(url)

                unique_urls = set(urls)

                duplicate_count = (
                    len(urls)
                    - len(unique_urls)
                )

                print()
                print(
                    "Total URLs:",
                    len(urls)
                )

                print(
                    "Unique URLs:",
                    len(unique_urls)
                )

                print(
                    "Duplicate URLs:",
                    duplicate_count
                )

                if duplicate_count == 0:

                    print(
                        "Duplicate URL check: PASS"
                    )

                else:

                    print(
                        "Duplicate URL check: WARNING"
                    )

            # --------------------------------------
            # Date validation
            # --------------------------------------

            date_column = None

            if "published_date" in expected:

                date_column = "published_date"

            elif "date" in expected:

                date_column = "date"

            if date_column:

                valid_dates = 0
                invalid_dates = 0

                for row in rows:

                    date_text = row.get(
                        date_column,
                        ""
                    ).strip()

                    if not date_text:

                        continue

                    parsed = False

                    # ISO format
                    try:

                        datetime.fromisoformat(
                            date_text.replace(
                                "Z",
                                "+00:00"
                            )
                        )

                        parsed = True

                    except Exception:
                        pass

                    # RSS date format
                    if not parsed:

                        try:

                            from email.utils import (
                                parsedate_to_datetime
                            )

                            parsedate_to_datetime(
                                date_text
                            )

                            parsed = True

                        except Exception:
                            pass

                    if parsed:

                        valid_dates += 1

                    else:

                        invalid_dates += 1

                print()
                print(
                    "Valid dates:",
                    valid_dates
                )

                print(
                    "Invalid dates:",
                    invalid_dates
                )

                if invalid_dates == 0:

                    print(
                        "Date check: PASS"
                    )

                else:

                    print(
                        "Date check: WARNING"
                    )

            # --------------------------------------
            # News content check
            # --------------------------------------

            if name == "News":

                content_count = 0

                for row in rows:

                    content = row.get(
                        "content",
                        ""
                    ).strip()

                    if content:

                        content_count += 1

                print()
                print(
                    "Articles with content:",
                    content_count
                )

                if content_count > 0:

                    print(
                        "News content check: PASS"
                    )

                else:

                    print(
                        "News content check: FAIL"
                    )

            # --------------------------------------
            # Jobs URL check
            # --------------------------------------

            if name == "Jobs":

                job_urls = 0

                for row in rows:

                    url = row.get(
                        "url",
                        ""
                    ).strip()

                    if url:

                        job_urls += 1

                print()
                print(
                    "Jobs with URLs:",
                    job_urls
                )

                if job_urls > 0:

                    print(
                        "Jobs URL check: PASS"
                    )

                else:

                    print(
                        "Jobs URL check: FAIL"
                    )

    except Exception as e:

        print()
        print(
            "ERROR while reading file:"
        )

        print(e)


# --------------------------------------------------
# MAIN
# --------------------------------------------------

def main():

    print()
    print("=" * 70)
    print("AI ENGINEER DATASET VALIDATION")
    print("=" * 70)

    for name, file_path in FILES.items():

        validate_csv(
            name,
            file_path
        )

    print()
    print("=" * 70)
    print("VALIDATION COMPLETE")
    print("=" * 70)


# --------------------------------------------------
# START
# --------------------------------------------------

main()