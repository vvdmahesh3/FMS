import pandas as pd
import re

# ==============================
# CONFIG
# ==============================
MAX_ROWS = 1000   # safety limit

COLUMN_ALIASES = {
    "pin_number": [
        "pin", "pin no", "pin number",
        "roll no", "roll number", "rollno", "roll.no",
        "reg no", "registration number",
        "enrollment no", "enrolment no",
        "university id", "university roll", "ht no"
    ],
    "full_name": ["name", "student name", "full name"],
    "branch": ["branch", "department", "dept"],
    "section": ["section", "sec", "class"],
    "year": ["year", "academic year", "yr"]
}

MANDATORY_FIELDS = ["pin_number", "full_name"]
OPTIONAL_FIELDS = ["branch", "section", "year"]

# ==============================
# HELPERS
# ==============================
def normalize(text):
    text = str(text).lower().strip()
    text = re.sub(r"[^\w\s]", " ", text)
    text = re.sub(r"\s+", " ", text)
    return text.strip()

def find_header_row(df):
    """
    Detect header row by checking for multiple alias hits.
    """
    for i in range(min(15, len(df))):
        row = " ".join(normalize(x) for x in df.iloc[i].values)
        score = sum(
            any(alias in row for alias in aliases)
            for aliases in COLUMN_ALIASES.values()
        )
        if score >= 2:
            return i
    return None

def resolve_columns(df):
    resolved = {}
    normalized_cols = {normalize(c): c for c in df.columns}

    for field, aliases in COLUMN_ALIASES.items():
        for alias in aliases:
            key = normalize(alias)
            if key in normalized_cols:
                resolved[field] = normalized_cols[key]
                break

    return resolved

# ==============================
# MAIN PARSER
# ==============================
def parse_student_file(file):

    filename = file.filename.lower()

    # ---------- READ RAW ----------
    if filename.endswith(".csv"):
        raw_df = pd.read_csv(file, header=None, dtype=str)
    elif filename.endswith(".xlsx"):
        raw_df = pd.read_excel(file, header=None, dtype=str)
    else:
        raise ValueError("Only CSV or XLSX files are supported")

    if len(raw_df) > MAX_ROWS:
        raise ValueError(f"File too large. Max {MAX_ROWS} rows allowed.")

    header_row = find_header_row(raw_df)
    if header_row is None:
        raise ValueError("Could not detect header row. Please check file format.")

    file.seek(0)
    df = (
        pd.read_csv(file, header=header_row, dtype=str)
        if filename.endswith(".csv")
        else pd.read_excel(file, header=header_row, dtype=str)
    )

    df.columns = [normalize(c) for c in df.columns]
    column_map = resolve_columns(df)

    # ---------- VALIDATE COLUMNS ----------
    missing_mandatory = [f for f in MANDATORY_FIELDS if f not in column_map]
    if missing_mandatory:
        raise ValueError(
            "Mandatory columns missing: " + ", ".join(missing_mandatory)
        )

    missing_optional = [f for f in OPTIONAL_FIELDS if f not in column_map]

    students = []
    errors = []
    seen_pins = set()

    # ---------- ROW PARSING ----------
    for index, row in df.iterrows():
        pin = str(row.get(column_map["pin_number"], "")).strip()
        name = str(row.get(column_map["full_name"], "")).strip()

        if not pin or not name:
            errors.append(f"Row {index + 1}: Missing PIN or Name")
            continue

        if pin in seen_pins:
            errors.append(f"Row {index + 1}: Duplicate PIN in file ({pin})")
            continue

        seen_pins.add(pin)

        student = {
            "pin_number": pin,
            "full_name": name,
        }

        for field in OPTIONAL_FIELDS:
            student[field] = (
                str(row[column_map[field]]).strip()
                if field in column_map and pd.notna(row[column_map[field]])
                else None
            )

        students.append(student)

    if not students:
        raise ValueError("No valid student rows found in file")

    return {
        "students": students,
        "missing_fields": missing_optional,
        "errors": errors
    }
