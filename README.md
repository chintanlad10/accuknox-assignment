# Python Data Assignments

This project contains three Python examples for working with APIs, datasets, charts, CSV files, and SQLite.

## 1. Books API and SQLite

Fetches books from the Open Library Search API, saves them in SQLite, and displays the saved records.

```bash
python3 books_api_to_sqlite.py --query "machine learning" --limit 10
```

## 2. Student scores and charts

Fetches sample student scores from a public JSON dataset, calculates subject averages and total marks, and creates SVG charts.

```bash
python3 student_scores_chart.py
```

## 3. CSV import to SQLite

Imports 300 synthetic user records into SQLite. The sample data includes user ID, name, email, mobile number, and age. Contact details are placeholders, not real user information.

```bash
python3 import_users_csv.py sample_users.csv
```

The examples use Python's standard library and require no additional packages.

## Final submission

The PDF `Chintan lad AccuKnox AI Security Engineer Assignment.pdf` is the final assignment submitted and contains all answers.
