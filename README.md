# Python data assignments

These examples use Python's standard library. The chart is an SVG, so no charting package is needed.

## 1. Fetch books, store them in SQLite, and display them

The script uses the Open Library Search API. It stores results in `books.db` (or the file passed to `--db`), updating a book by its Open Library work key if it was already fetched.

```bash
python3 books_api_to_sqlite.py --query "machine learning" --limit 10 --db books.db
```

The displayed output is read back from SQLite, not directly from the API response. Publication year is shown as `Unknown` if the API does not provide it.

## 2. Fetch student scores, calculate averages, and create a bar chart

This example uses the public [Sling Academy student-scores JSON dataset](https://www.slingacademy.com/article/student-scores-sample-data-csv-json-xlsx-xml/), served from its [JSON endpoint](https://api.slingacademy.com/v1/sample-data/files/student-scores.json). Each record contains a student ID, name fields, and seven subject-score columns. It calculates each subject's average across students, sums each student's subject marks, then calculates the average total marks out of 700.

```bash
python3 student_scores_chart.py
```

The script prints the subject averages and overall average total, then creates `subject_averages.svg` and `total_score_distribution.svg` in the current directory. Use `--output-dir charts` to choose another output directory.

## 3. Import users from CSV into SQLite

The sample CSV contains 300 synthetic users with `user_id`, `name`, `email`, `mobile_number`, and `age` columns. The emails use the reserved `example.com` domain, and mobile values are non-routable placeholders, not real contact details. User IDs, emails, and mobile numbers must be unique; invalid rows or duplicates fail the import without partially inserting its records. Existing databases created by the earlier version are upgraded to add the new columns.

```bash
python3 import_users_csv.py sample_users.csv --db users.db
```

Use your own CSV path in place of `sample_users.csv`; it must include all five required headers.
