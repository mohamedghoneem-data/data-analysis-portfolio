#!/usr/bin/env python3
"""
build_database.py  -  Step 2 of the Customer Churn project.

WHAT IT DOES
  1. creates churn.db from 01_schema.sql            (star schema)
  2. loads ../01_data/telco_churn_clean.csv into the staging table
  3. builds the dimensions and the fact table with 02_build_star.sql
  4. checks the row counts and totals against the CSV
  5. runs every query in 03_analysis_queries.sql and writes SQL_RESULTS.md

RUN
  python3 build_database.py

EXPECTED
  You should see "CHECKS PASSED" and a list of 15 queries.
"""
import os
import re
import sqlite3
import pandas as pd

HERE = os.path.dirname(os.path.abspath(__file__))
CSV = os.path.join(HERE, "..", "01_data", "telco_churn_clean.csv")
DB = os.path.join(HERE, "churn.db")
SCHEMA = os.path.join(HERE, "01_schema.sql")
BUILD = os.path.join(HERE, "02_build_star.sql")
QUERIES = os.path.join(HERE, "03_analysis_queries.sql")
RESULTS = os.path.join(HERE, "SQL_RESULTS.md")


def run_script(con, path):
    with open(path, encoding="utf-8") as f:
        con.executescript(f.read())


def parse_queries(path):
    """Split the .sql file on lines like:  -- @Q01 | Title | note"""
    with open(path, encoding="utf-8") as f:
        text = f.read()
    blocks = re.split(r"^-- @(Q\d+)\s*\|\s*(.+?)\s*\|\s*(.+)$", text, flags=re.M)
    # blocks[0] is the file header, then triplets: id, title, note, body
    out = []
    for i in range(1, len(blocks), 4):
        out.append({
            "id": blocks[i],
            "title": blocks[i + 1],
            "note": blocks[i + 2],
            "sql": blocks[i + 3].strip().rstrip(";").strip(),
        })
    return out


def md_table(cols, rows):
    def cell(v):
        if v is None:
            return ""
        if isinstance(v, float):
            return f"{v:,.2f}".rstrip("0").rstrip(".")
        return str(v).replace("|", "\\|")
    widths = [len(c) for c in cols]
    body = [[cell(v) for v in r] for r in rows]
    for r in body:
        widths = [max(w, len(v)) for w, v in zip(widths, r)]
    line = "| " + " | ".join(c.ljust(w) for c, w in zip(cols, widths)) + " |"
    sep = "|" + "|".join("-" * (w + 2) for w in widths) + "|"
    out = [line, sep]
    out += ["| " + " | ".join(v.ljust(w) for v, w in zip(r, widths)) + " |" for r in body]
    return "\n".join(out)


# ---------------------------------------------------------------------------
# 1-3. build the database
# ---------------------------------------------------------------------------
if os.path.exists(DB):
    os.remove(DB)
con = sqlite3.connect(DB)
con.execute("PRAGMA foreign_keys = ON")
run_script(con, SCHEMA)

df = pd.read_csv(CSV)
df.to_sql("stg_customer", con, if_exists="append", index=False)
run_script(con, BUILD)
con.commit()

# ---------------------------------------------------------------------------
# 4. checks: the star must match the CSV exactly
# ---------------------------------------------------------------------------
checks = []
checks.append(("staging rows", len(df), con.execute("SELECT COUNT(*) FROM stg_customer").fetchone()[0]))
checks.append(("fact rows", len(df), con.execute("SELECT COUNT(*) FROM fact_customer").fetchone()[0]))
checks.append(("churned customers", int(df["churn_flag"].sum()),
               con.execute("SELECT SUM(churned) FROM fact_customer").fetchone()[0]))
checks.append(("monthly charges total",
               round(float(df["monthly_charges"].sum()), 2),
               round(con.execute("SELECT SUM(monthly_charges) FROM fact_customer").fetchone()[0], 2)))
checks.append(("total charges total",
               round(float(df["total_charges"].sum()), 2),
               round(con.execute("SELECT SUM(total_charges) FROM fact_customer").fetchone()[0], 2)))
checks.append(("orphan fact rows",
               0,
               con.execute("""SELECT COUNT(*) FROM fact_customer f
                              LEFT JOIN dim_customer d ON d.customer_key = f.customer_key
                              WHERE d.customer_key IS NULL""").fetchone()[0]))

print("=" * 70)
print("CHECKS (expected vs actual)")
print("=" * 70)
ok = True
for name, expected, actual in checks:
    good = expected == actual
    ok = ok and good
    print(f"{'OK ' if good else 'FAIL'}  {name:<24} expected={expected}  actual={actual}")
print("=" * 70)
print("CHECKS PASSED" if ok else "CHECKS FAILED - stop and look at the rows above")

print("\nDimension sizes:")
for t in ["dim_customer", "dim_contract", "dim_payment", "dim_internet", "dim_phone", "dim_tenure_band"]:
    n = con.execute(f"SELECT COUNT(*) FROM {t}").fetchone()[0]
    print(f"  {t:<16} {n}")

# ---------------------------------------------------------------------------
# 5. run the 15 queries and write the results file
# ---------------------------------------------------------------------------
queries = parse_queries(QUERIES)
lines = ["# SQL results - Customer Churn project",
         "",
         "Every query below was run against `churn.db` built by `build_database.py`.",
         "Your own run should print the same numbers.",
         ""]
for q in queries:
    cur = con.execute(q["sql"])
    cols = [d[0] for d in cur.description]
    rows = cur.fetchall()
    lines.append(f"## {q['id']} - {q['title']}")
    lines.append("")
    lines.append(f"**What it asks:** {q['note']}")
    lines.append("")
    lines.append("```sql")
    lines.append(q["sql"].strip())
    lines.append("```")
    lines.append("")
    lines.append(md_table(cols, rows))
    lines.append("")
    print(f"ran {q['id']}: {len(rows)} rows  - {q['title']}")

with open(RESULTS, "w", encoding="utf-8") as f:
    f.write("\n".join(lines))

con.close()
print(f"\nDatabase: {DB}")
print(f"Results : {RESULTS}")
