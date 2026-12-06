#!/usr/bin/env python3
"""Fetch books from Open Library, store them in SQLite, and display them."""

import argparse
import json
import sqlite3
import sys
from urllib.error import URLError
from urllib.parse import urlencode
from urllib.request import Request, urlopen


API_URL = "https://openlibrary.org/search.json"


def fetch_books(query: str, limit: int) -> list[dict]:
    url = f"{API_URL}?{urlencode({'q': query, 'limit': limit, 'fields': 'key,title,author_name,first_publish_year'})}"
    request = Request(url, headers={"User-Agent": "BookAssignmentExample/1.0"})
    try:
        with urlopen(request, timeout=20) as response:
            payload = json.load(response)
    except (URLError, TimeoutError, json.JSONDecodeError) as error:
        raise RuntimeError(f"Could not retrieve valid book data: {error}") from error

    documents = payload.get("docs")
    if not isinstance(documents, list):
        raise ValueError("The books API response must contain a 'docs' list.")

    books = []
    for item in documents:
        if not isinstance(item, dict) or not item.get("key") or not item.get("title"):
            continue
        authors = item.get("author_name") or []
        books.append(
            {
                "id": item["key"],
                "title": item["title"],
                "author": ", ".join(authors) if isinstance(authors, list) else str(authors),
                "publication_year": item.get("first_publish_year"),
            }
        )
    return books


def save_and_display(books: list[dict], database: str) -> None:
    with sqlite3.connect(database) as connection:
        connection.execute(
            """
            CREATE TABLE IF NOT EXISTS books (
                id TEXT PRIMARY KEY,
                title TEXT NOT NULL,
                author TEXT NOT NULL,
                publication_year INTEGER
            )
            """
        )
        connection.executemany(
            """
            INSERT INTO books (id, title, author, publication_year)
            VALUES (:id, :title, :author, :publication_year)
            ON CONFLICT(id) DO UPDATE SET
                title = excluded.title,
                author = excluded.author,
                publication_year = excluded.publication_year
            """,
            books,
        )
        rows = connection.execute(
            "SELECT title, author, publication_year FROM books ORDER BY title"
        ).fetchall()

    if not rows:
        print("No books found.")
        return
    print(f"{'TITLE':50} {'AUTHOR':30} YEAR")
    print("-" * 92)
    for title, author, year in rows:
        print(f"{title[:50]:50} {author[:30]:30} {year if year is not None else 'Unknown'}")


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--query", default="cybersecurity", help="Book search phrase")
    parser.add_argument("--limit", type=int, default=10, help="Maximum number of books to fetch")
    parser.add_argument("--db", default="books.db", help="SQLite database file")
    args = parser.parse_args()
    if args.limit < 1:
        parser.error("--limit must be at least 1")

    try:
        save_and_display(fetch_books(args.query, args.limit), args.db)
    except (RuntimeError, ValueError, sqlite3.Error) as error:
        print(f"Error: {error}", file=sys.stderr)
        return 1
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
