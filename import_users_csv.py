#!/usr/bin/env python3
"""Import user records from a CSV file into a SQLite database."""

import argparse
import csv
import sqlite3
import sys


REQUIRED_COLUMNS = {"user_id", "name", "email", "mobile_number", "age"}


def import_users(csv_path: str, database: str) -> int:
    with open(csv_path, newline="", encoding="utf-8-sig") as source:
        reader = csv.DictReader(source)
        if reader.fieldnames is None or not REQUIRED_COLUMNS.issubset(reader.fieldnames):
            columns = ", ".join(sorted(REQUIRED_COLUMNS))
            raise ValueError(f"CSV must have these column headers: {columns}.")
        users = []
        for line_number, row in enumerate(reader, start=2):
            values = {column: (row.get(column) or "").strip() for column in REQUIRED_COLUMNS}
            if any(not value for value in values.values()):
                raise ValueError(f"CSV line {line_number} has a blank required value.")
            try:
                user_id = int(values["user_id"])
                age = int(values["age"])
            except ValueError as error:
                raise ValueError(f"CSV line {line_number} has a non-integer user_id or age.") from error
            if user_id < 1:
                raise ValueError(f"CSV line {line_number} must have a positive user_id.")
            if not 1 <= age <= 120:
                raise ValueError(f"CSV line {line_number} age must be between 1 and 120.")
            users.append(
                (
                    user_id,
                    values["name"],
                    values["email"],
                    values["mobile_number"],
                    age,
                )
            )

    with sqlite3.connect(database) as connection:
        connection.execute(
            """
            CREATE TABLE IF NOT EXISTS users (
                id INTEGER PRIMARY KEY,
                user_id INTEGER NOT NULL,
                name TEXT NOT NULL,
                email TEXT NOT NULL COLLATE NOCASE UNIQUE,
                mobile_number TEXT NOT NULL,
                age INTEGER NOT NULL CHECK (age BETWEEN 1 AND 120)
            )
            """
        )
        columns = {
            row[1] for row in connection.execute("PRAGMA table_info(users)")
        }
        for column, definition in (
            ("user_id", "INTEGER"),
            ("mobile_number", "TEXT"),
            ("age", "INTEGER"),
        ):
            if column not in columns:
                connection.execute(f"ALTER TABLE users ADD COLUMN {column} {definition}")
        connection.execute(
            "CREATE UNIQUE INDEX IF NOT EXISTS users_user_id_unique ON users(user_id)"
        )
        connection.execute(
            "CREATE UNIQUE INDEX IF NOT EXISTS users_mobile_number_unique ON users(mobile_number)"
        )
        try:
            connection.executemany(
                """
                INSERT INTO users (user_id, name, email, mobile_number, age)
                VALUES (?, ?, ?, ?, ?)
                """,
                users,
            )
        except sqlite3.IntegrityError as error:
            raise ValueError(
                "Import failed: a user ID, email, or mobile number already exists in the database or CSV; no rows were added."
            ) from error
    return len(users)


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("csv_file", help="CSV file with user_id, name, email, mobile_number, and age columns")
    parser.add_argument("--db", default="users.db", help="SQLite database file")
    args = parser.parse_args()
    try:
        count = import_users(args.csv_file, args.db)
    except (OSError, sqlite3.Error, ValueError) as error:
        print(f"Error: {error}", file=sys.stderr)
        return 1
    print(f"Imported {count} users into {args.db}.")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
