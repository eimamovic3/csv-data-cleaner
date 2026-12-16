"""
CSV Data Cleaner
----------------
Takes a messy CSV export (customer list, contacts, orders...) and produces
a clean file plus a report of everything that was fixed.

What it fixes:
  - detects the delimiter (, ; tab |) and file encoding automatically
  - normalises column names ("  First Name " -> "first_name")
  - trims spaces and fixes capitalisation of names and cities
  - converts dates in many formats to one format (YYYY-MM-DD)
  - lower-cases e-mails and flags invalid ones
  - normalises phone numbers to international format (+387...)
  - removes empty rows and duplicates (also case-insensitive e-mail duplicates)

Usage:
    python clean_csv.py <input.csv> [output_name]

Example:
    python clean_csv.py sample_data/customers_messy.csv customers_clean
    -> customers_clean.csv, customers_clean.xlsx (with "Problems" sheet)
"""

import csv
import re
import sys
from pathlib import Path

import pandas as pd

DEFAULT_COUNTRY_CODE = "387"  # Bosnia and Herzegovina; change for other countries
EMAIL_RE = re.compile(r"^[\w.+-]+@[\w-]+(\.[\w-]+)+$")


def read_messy_csv(path: Path) -> pd.DataFrame:
    """Read a CSV without knowing its delimiter or encoding in advance."""
    for encoding in ("utf-8-sig", "cp1250", "latin-1"):
        try:
            sample = path.read_text(encoding=encoding)[:5000]
            break
        except UnicodeDecodeError:
            continue
    delimiter = csv.Sniffer().sniff(sample, delimiters=",;\t|").delimiter
    print(f"Detected encoding={encoding!r}, delimiter={delimiter!r}")
    return pd.read_csv(path, sep=delimiter, encoding=encoding, dtype=str)


def clean_column_names(df: pd.DataFrame) -> pd.DataFrame:
    """'  First Name ' -> 'first_name', 'E-mail' -> 'e_mail'."""
    df.columns = [
        re.sub(r"[^0-9a-z]+", "_", col.strip().lower()).strip("_")
        for col in df.columns
    ]
    return df


def find_column(df: pd.DataFrame, *keywords: str):
    """Return the first column whose name contains one of the keywords."""
    for col in df.columns:
        if any(k in col for k in keywords):
            return col
    return None


def clean_phone(value) -> str:
    """'061 234-567', '00387 61 234 567', '+387(61)234567' -> '+38761234567'."""
    if pd.isna(value):
        return ""
    digits = re.sub(r"\D", "", str(value))
    if not digits:
        return ""
    if digits.startswith("00"):
        digits = digits[2:]
    elif digits.startswith("0"):
        digits = DEFAULT_COUNTRY_CODE + digits[1:]
    return "+" + digits


def clean(df: pd.DataFrame):
    """Clean the table and return (clean_df, problems_df, stats)."""
    stats = {"rows_in": len(df)}

    # 1. Trim spaces everywhere and turn empty strings into missing values
    df = df.apply(lambda s: s.str.strip().str.replace(r"\s+", " ", regex=True))
    df = df.replace("", pd.NA).dropna(how="all")
    stats["empty_rows_removed"] = stats["rows_in"] - len(df)

    # 2. Names and cities: "  aMRA  " -> "Amra"
    for col in df.columns:
        if any(k in col for k in ("name", "city", "ime", "grad")):
            df[col] = df[col].str.title()

    problems = []

    # 3. E-mails
    email_col = find_column(df, "mail")
    if email_col:
        df[email_col] = df[email_col].str.lower()
        bad = df[email_col].notna() & ~df[email_col].fillna("").str.match(EMAIL_RE)
        for idx in df.index[bad]:
            problems.append((idx, email_col, df.at[idx, email_col], "invalid e-mail"))

    # 4. Phone numbers
    phone_col = find_column(df, "phone", "tel", "mob")
    if phone_col:
        df[phone_col] = df[phone_col].map(clean_phone)
        bad = df[phone_col].str.len().between(1, 10)
        for idx in df.index[bad]:
            problems.append((idx, phone_col, df.at[idx, phone_col], "phone number too short"))

    # 5. Dates in any format -> YYYY-MM-DD
    date_col = find_column(df, "date", "datum", "created")
    if date_col:
        # ISO dates (2026-12-01) are year-month-day; everything else is read
        # day-first, as is usual in Europe (01.12.2026 = 1 December)
        iso = df[date_col].fillna("").str.match(r"^\d{4}-\d{2}-\d{2}$")
        parsed = pd.to_datetime(df[date_col].where(~iso), errors="coerce",
                                dayfirst=True, format="mixed")
        parsed[iso] = pd.to_datetime(df.loc[iso, date_col], format="%Y-%m-%d")
        for idx in df.index[parsed.isna() & df[date_col].notna()]:
            problems.append((idx, date_col, df.at[idx, date_col], "unreadable date"))
        df[date_col] = parsed.dt.strftime("%Y-%m-%d")

    # 6. Duplicates: exact copies, then same e-mail written differently
    before = len(df)
    df = df.drop_duplicates()
    if email_col:
        has_email = df[email_col].notna()
        df = pd.concat([
            df[has_email].drop_duplicates(subset=email_col, keep="first"),
            df[~has_email],
        ]).sort_index()
    stats["duplicates_removed"] = before - len(df)

    problems_df = pd.DataFrame(problems, columns=["row", "column", "value", "problem"])
    problems_df["row"] = problems_df["row"] + 2  # row number as seen in Excel
    stats["rows_out"] = len(df)
    stats["problems_flagged"] = len(problems_df)
    return df, problems_df, stats


def main() -> None:
    if len(sys.argv) not in (2, 3):
        print(__doc__)
        sys.exit(1)

    src = Path(sys.argv[1])
    out = Path(sys.argv[2] if len(sys.argv) == 3 else src.stem + "_clean")

    df = clean_column_names(read_messy_csv(src))
    df, problems, stats = clean(df)

    df.to_csv(out.with_suffix(".csv"), index=False, encoding="utf-8-sig")
    with pd.ExcelWriter(out.with_suffix(".xlsx"), engine="openpyxl") as writer:
        df.to_excel(writer, sheet_name="Clean Data", index=False)
        problems.to_excel(writer, sheet_name="Problems", index=False)
        pd.DataFrame(stats.items(), columns=["metric", "value"]).to_excel(
            writer, sheet_name="Summary", index=False)

    print("\nSummary")
    for key, value in stats.items():
        print(f"  {key:<20} {value}")
    print(f"\nSaved {out.with_suffix('.csv')} and {out.with_suffix('.xlsx')}")


if __name__ == "__main__":
    main()
