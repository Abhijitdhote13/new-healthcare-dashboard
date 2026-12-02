"""
Runs every .sql file in queries/ and prints what came back.
Use it when the dashboard shows an error and you want to see why.

    python check_queries.py              # all pages
    python check_queries.py 2_devices    # one page
"""
import logging
import sys
from pathlib import Path

logging.disable(logging.WARNING)  # hide Streamlit's "bare mode" warnings

import mysql.connector
from dotenv import load_dotenv

HERE = Path(__file__).parent
load_dotenv(HERE / "database_login.txt", encoding="utf-8-sig")
load_dotenv(HERE / ".env")

# reuse the app's file reader and settings without starting Streamlit
import importlib.util

spec = importlib.util.spec_from_file_location("shell", HERE / "app.py")
source = (HERE / "app.py").read_text(encoding="utf-8").replace("\nmain()\n", "\n")
shell = importlib.util.module_from_spec(spec)
exec(compile(source, "app.py", "exec"), shell.__dict__)

only = sys.argv[1] if len(sys.argv) > 1 else None
conn = mysql.connector.connect(**shell.db_settings())
ok = todo = bad = 0
for folder in sorted(p for p in (HERE / "queries").iterdir() if p.is_dir()):
    if only and folder.name != only:
        continue
    print(f"\n== {folder.name}")
    for f in sorted(folder.glob("*.sql")):
        q = shell.read_query(f)
        if not q["sql"]:
            print(f"  TODO   {f.name}")
            todo += 1
            continue
        try:
            cur = conn.cursor()
            cur.execute(q["sql"])
            rows = cur.fetchall()
            cols = list(cur.column_names)
            cur.close()
            need = [c.strip() for c in [q.get("x", ""), *q.get("y", "").split(","), q.get("color", "")] if c.strip()]
            missing = [c for c in need if c not in cols]
            status = "OK    " if not missing else "CHECK "
            print(f"  {status} {f.name}: {len(rows)} rows, columns {cols}"
                  + (f"  <- header expects {missing}" if missing else ""))
            if rows:
                print(f"         first row: {rows[0]}")
            ok += not missing
            bad += bool(missing)
        except Exception as err:
            print(f"  ERROR  {f.name}: {err}")
            bad += 1
conn.close()
print(f"\n{ok} working, {todo} to do, {bad} need fixing")
