"""Score the answers on all 50 test questions.

It works in three steps: ask Gemini every question, let you mark the answers,
and print the score. Everything is saved as it goes, so you can stop at any time
and run it again to continue.

Usage: python score_answers.py
"""

import csv
import sys
import time
from collections.abc import Callable
from pathlib import Path

from app.answer import NOT_FOUND, page_label, write_answer
from app.chunker import Chunk
from app.database import connect
from app.model import CHECK_THE_KEY, ModelError
from app.search import search
from score import QUESTIONS_FILE

ANSWERS_FILE = QUESTIONS_FILE.parent / "answers.csv"

# The free tier allows about 15 questions a minute, so leave time between them.
PAUSE_SECONDS = 6
# If Gemini gives no answer, wait and try the same question again.
RETRY_SECONDS = 60
TRIES = 3

MARKS = {"r": "right", "w": "wrong", "n": "refused"}


def main() -> None:
    rows = read_rows(ANSWERS_FILE if ANSWERS_FILE.exists() else QUESTIONS_FILE)
    try:
        ask_questions(rows)
        copy_earlier_marks(rows)
        mark_answers(rows)
    except ModelError as error:
        sys.exit(f"\n{error}\nThe answers so far are saved. Run this again to continue.")
    except KeyboardInterrupt:
        sys.exit("\nStopped. Everything so far is saved. Run this again to continue.")
    print_score(rows)


def read_rows(path: Path) -> list[dict]:
    """Read the questions, and the answers if there are any yet."""
    with open(path, encoding="utf-8-sig", newline="") as file:
        return list(csv.DictReader(file))


def save_rows(rows: list[dict]) -> None:
    """Write all the rows. Rows without an answer yet get empty columns."""
    columns = list(dict.fromkeys(column for row in rows for column in row))
    with open(ANSWERS_FILE, "w", encoding="utf-8-sig", newline="") as file:
        writer = csv.DictWriter(file, columns, restval="")
        writer.writeheader()
        writer.writerows(rows)


# Step 1: ask


def ask_questions(rows: list[dict]) -> None:
    """Ask every question that has no answer yet, and save after each one."""
    waiting = [row for row in rows if not row.get("answer")]
    if not waiting:
        return
    print(f"Asking {len(waiting)} questions. This takes several minutes.")
    with connect() as connection:
        for number, row in enumerate(waiting, start=1):
            if number > 1:
                time.sleep(PAUSE_SECONDS)
            print(f"{number} of {len(waiting)}: {row['question']}")
            row.update(try_again(lambda: answer_question(connection, row)))
            save_rows(rows)


def answer_question(connection, row: dict) -> dict:
    """Answer one question the way the app does, and return what to save."""
    start = time.perf_counter()
    chunks = [result.chunk for result in search(connection, row["question"])]
    answer = write_answer(row["question"], chunks)
    return {
        "answer": answer.text,
        "named_pages": " ".join(answer.pages),
        "pages_are_valid": "yes" if answer.pages_are_valid else "no",
        "sent_right_page": "yes" if right_page(row) in map(page_label, chunks) else "no",
        "seconds": f"{time.perf_counter() - start:.1f}",
        # The app's fixed sentence needs no reading, so it is marked already.
        "mark": "refused" if answer.text == NOT_FOUND else "",
    }


def try_again(ask: Callable[[], dict]) -> dict:
    """Call ask, and wait and repeat if Gemini gives no answer.

    A wrong key doesn't get better by waiting, so that stops at once.
    """
    for tries_left in reversed(range(TRIES)):
        try:
            return ask()
        except ModelError as error:
            if not tries_left or CHECK_THE_KEY in str(error):
                raise
            print(f"  {error} Trying again in {RETRY_SECONDS} seconds.")
            time.sleep(RETRY_SECONDS)


def right_page(row: dict) -> str:
    """Return the label of the page with the answer, or "" if there is none."""
    if row["type"] == "not_found":
        return ""
    return page_label(Chunk(row["manual"], int(row["page"]), ""))


# Step 2: mark


def copy_earlier_marks(rows: list[dict]) -> None:
    """Keep your mark from an earlier run if the answer is exactly the same.

    Earlier runs are files such as answers-1.csv, next to answers.csv.
    """
    marks = {}
    for path in sorted(ANSWERS_FILE.parent.glob("answers-*.csv")):
        for row in read_rows(path):
            marks[row["question"], row["answer"]] = row["mark"]

    copied = 0
    for row in rows:
        if not row["mark"] and marks.get((row["question"], row["answer"])):
            row["mark"] = marks[row["question"], row["answer"]]
            copied += 1
    if copied:
        print(f"\n{copied} answers are the same as before, so they keep your mark.")
        save_rows(rows)


def mark_answers(rows: list[dict]) -> None:
    """Show every unmarked answer and save your mark."""
    waiting = [row for row in rows if not row["mark"]]
    for number, row in enumerate(waiting, start=1):
        print(f"\n----- Answer {number} of {len(waiting)} -----")
        print(f"Question: {row['question']}")
        if row["type"] == "not_found":
            print("Correct:  The manuals don't say.")
        else:
            print(f"Correct:  {row['correct_answer']} {right_page(row)}")
        print(f"Gemini:   {row['answer']}")
        row["mark"] = ask_mark(row["type"])
        save_rows(rows)


def ask_mark(question_type: str) -> str:
    """Ask for a letter until it is one of the choices. Skipping gives ""."""
    choices = "w = wrong, n = says it can't find it, s = skip for now"
    allowed = {"w", "n", "s"}
    if question_type != "not_found":
        choices = f"r = right, {choices}"
        allowed.add("r")
    while True:
        letter = input(f"{choices}: ").strip().lower()
        if letter in allowed:
            return MARKS.get(letter, "")


# Step 3: score


def print_score(rows: list[dict]) -> None:
    """Print the score, with the two kinds of mistake apart."""
    unmarked = sum(not row["mark"] for row in rows)
    if unmarked:
        print(f"\n{unmarked} answers have no mark yet. Run this again to mark them.")
        return

    print_problems(rows)
    answerable = [row for row in rows if row["type"] != "not_found"]
    not_found = [row for row in rows if row["type"] == "not_found"]
    named = sum(right_page(row) in row["named_pages"] for row in answerable)
    seconds = sum(float(row["seconds"]) for row in rows) / len(rows)

    print(f"\nQuestions with an answer in the manuals: {len(answerable)}")
    print(f"  Right answer:           {count(answerable, 'right')}")
    print(f"  Said it can't find it:  {count(answerable, 'refused')}")
    print(f"  Wrong answer:           {count(answerable, 'wrong')}")
    print(f"  Named the right page:   {named}")
    print(f"Questions with no answer in the manuals: {len(not_found)}")
    print(f"  Said it can't find it:  {count(not_found, 'refused')}")
    print(f"  Made up an answer:      {count(not_found, 'wrong')}")
    print(f"Average time: {seconds:.1f} seconds")


def count(rows: list[dict], mark: str) -> int:
    return sum(row["mark"] == mark for row in rows)


def print_problems(rows: list[dict]) -> None:
    """List the mistakes, and what to look at for each one."""
    for row in rows:
        answerable = row["type"] != "not_found"
        if row["mark"] == "wrong":
            print(f"\nWRONG: {row['question']}")
        elif row["mark"] == "refused" and answerable:
            print(f"\nREFUSED: {row['question']}")
        elif row["pages_are_valid"] == "no":
            print(f"\nCHECK THE PAGES: {row['question']}")
        else:
            continue
        if answerable and row["sent_right_page"] == "no":
            print("  The search didn't find the right page.")
        if row["pages_are_valid"] == "no":
            print("  The answer names no page, or a page that wasn't sent.")


if __name__ == "__main__":
    main()
