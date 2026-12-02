"""
Operation Night Shift - dashboard shell
=======================================

You should NOT need to edit this file.

To add a chart: put a .sql file in queries/<page>/ with a small header, e.g.

    -- title: Orders per month
    -- chart: line          (kpi | bar | line | table)
    -- x: month
    -- y: orders
    -- question: Q2.6
    -- takeaway: Orders roughly doubled between 2023 and 2026.
    SELECT DATE_FORMAT(order_date, '%Y-%m') AS month, COUNT(*) AS orders
    FROM orders GROUP BY month ORDER BY month;

Save the file, press "Refresh data" in the sidebar, and the chart appears.
Start it by double-clicking START_DASHBOARD (Windows) or START_DASHBOARD_mac.command (Mac).
"""

import numbers
import os
from decimal import Decimal
from pathlib import Path

import pandas as pd
import streamlit as st
from dotenv import load_dotenv

import mysql.connector

HERE = Path(__file__).parent
QUERIES = HERE / "queries"
load_dotenv(HERE / "database_login.txt", encoding="utf-8-sig", override=True)
load_dotenv(HERE / ".env")  # optional, for people who prefer a .env file

st.set_page_config(page_title="Operation Night Shift", layout="wide")


# ---------------------------------------------------------------- database
def db_settings() -> dict:
    cfg = {
        "host": os.getenv("DB_HOST", ""),
        "port": int(os.getenv("DB_PORT", "3306") or 3306),
        "user": os.getenv("DB_USER", ""),
        "password": os.getenv("DB_PASSWORD", ""),
        "database": os.getenv("DB_NAME", "diagnostics_db"),
        "connection_timeout": 15,
    }
    ca = os.getenv("DB_SSL_CA", "").strip()
    if ca:  # optional: path to the server's CA certificate (ca.pem)
        cfg["ssl_ca"] = str(Path(ca) if Path(ca).is_absolute() else HERE / ca)
        cfg["ssl_verify_cert"] = True
    return cfg


def to_numbers(df: pd.DataFrame) -> pd.DataFrame:
    """MySQL returns SUM/AVG as Decimal; charts need plain numbers."""
    for col in df.columns:
        if df[col].dtype == object:
            sample = df[col].dropna()
            if len(sample) and all(isinstance(v, (int, float, Decimal)) for v in sample):
                df[col] = pd.to_numeric(df[col])
    return df


@st.cache_data(ttl=600, show_spinner="Running your SQL...")
def run_sql(sql: str) -> pd.DataFrame:
    conn = mysql.connector.connect(**db_settings())
    try:
        cur = conn.cursor()
        cur.execute(sql)
        rows = cur.fetchall()
        cols = list(cur.column_names)
        cur.close()
    finally:
        conn.close()
    return to_numbers(pd.DataFrame(rows, columns=cols))


# ---------------------------------------------------------------- .sql files
def read_query(path: Path) -> dict:
    """Split a .sql file into its header (-- key: value) and its SQL."""
    meta, sql_lines = {}, []
    for line in path.read_text(encoding="utf-8").splitlines():
        stripped = line.strip()
        if stripped.startswith("--"):
            body = stripped[2:].strip()
            key, sep, value = body.partition(":")
            if sep and key.strip().lower() in {
                "title", "chart", "x", "y", "color", "question",
                "takeaway", "suffix", "horizontal", "stack", "needs",
            }:
                meta[key.strip().lower()] = value.strip()
            continue  # other comments are ignored
        sql_lines.append(line)
    sql = "\n".join(sql_lines).strip().rstrip(";").strip()
    meta.setdefault("title", path.stem.replace("_", " ").lstrip("0123456789 ").capitalize())
    meta.setdefault("chart", "table")
    meta["chart"] = meta["chart"].lower()
    meta["sql"] = sql
    meta["file"] = path.relative_to(HERE).as_posix()
    return meta


def pages() -> dict:
    """Each folder in queries/ is one page. '1_operations' -> 'Operations'."""
    out = {}
    for folder in sorted(p for p in QUERIES.iterdir() if p.is_dir()):
        name = folder.name.split("_", 1)[-1].replace("_and_", " & ").replace("_", " ").title()
        out[name] = [read_query(f) for f in sorted(folder.glob("*.sql"))]
    return out


# ---------------------------------------------------------------- drawing
def fmt(value) -> str:
    if isinstance(value, numbers.Number) and not isinstance(value, bool):
        v = float(value)
        return f"{v:,.0f}" if v.is_integer() else f"{v:,.1f}"
    return str(value)


def pick_columns(q: dict, df: pd.DataFrame):
    x = q.get("x") or df.columns[0]
    y = [c.strip() for c in q["y"].split(",")] if q.get("y") else [c for c in df.columns if c != x]
    missing = [c for c in [x, *y, q.get("color")] if c and c not in df.columns]
    if missing:
        raise ValueError(
            f"Column(s) {missing} not in your result. Your query returned: {list(df.columns)}. "
            "Fix the header (x/y/color) or rename columns with AS."
        )
    return x, (y[0] if len(y) == 1 else y)


def draw_chart(q: dict, df: pd.DataFrame):
    kind = q["chart"]
    if df.empty:
        st.warning("Your query ran but returned no rows.")
        return
    if kind == "table":
        st.dataframe(df, hide_index=True)
        return
    x, y = pick_columns(q, df)
    args = dict(x=x, y=y, color=q.get("color") or None)
    if kind == "line":
        # text like '2026-03' or '2026-03-01' becomes a real date, so the axis reads as time
        is_text = not pd.api.types.is_numeric_dtype(df[x]) and not pd.api.types.is_datetime64_any_dtype(df[x])
        if is_text and df[x].astype(str).str.fullmatch(r"\d{4}-\d{2}(-\d{2})?").all():
            df = df.assign(**{x: pd.to_datetime(df[x].astype(str), format="mixed")})
        st.line_chart(df, **args)
    elif kind == "bar":
        extra = {"sort": False}  # keep the row order from your ORDER BY
        if q.get("horizontal", "").lower() in {"yes", "true", "1"}:
            extra["horizontal"] = True
        if q.get("stack", "").lower() in {"no", "false", "0"}:
            extra["stack"] = False  # bars side by side instead of stacked
        try:
            st.bar_chart(df, **extra, **args)
        except TypeError:  # older Streamlit versions
            st.bar_chart(df, **args)
    else:
        st.error(f"Unknown chart type '{kind}'. Use kpi, bar, line or table.")


def todo_card(q: dict):
    with st.container(border=True):
        st.markdown(f"**{q['title']}**")
        st.caption(f"Not built yet {('- ' + q['question']) if q.get('question') else ''}")
        st.markdown(f"Write the SQL in `{q['file']}` and press **Refresh data**.")
        if q.get("needs"):
            st.markdown(f"Your query must return: `{q['needs']}`")


def chart_card(q: dict):
    if not q["sql"]:
        todo_card(q)
        return
    with st.container(border=True):
        st.markdown(f"**{q['title']}**")
        if q.get("question"):
            st.caption(q["question"])
        try:
            df = run_sql(q["sql"])
            draw_chart(q, df)
        except Exception as err:  # show the problem, keep the rest of the page working
            st.error(f"{q['file']}\n\n{err}")
            df = None
        if q.get("takeaway"):
            st.info(q["takeaway"])
        else:
            st.caption("Takeaway: add a '-- takeaway:' line once you understand the result.")
        with st.expander("SQL and data"):
            st.code(q["sql"], language="sql")
            if df is not None:
                st.dataframe(df, hide_index=True)


def kpi_tile(q: dict):
    with st.container(border=True):
        if not q["sql"]:
            st.metric(q["title"], "-", help=f"Not built yet: {q['file']}")
            st.caption(f"To do {q.get('question', '')}")
            return
        try:
            df = run_sql(q["sql"])
            if df.empty:
                st.metric(q["title"], "no rows")
                return
            col = q.get("y") or df.columns[0]
            value = df[col].iloc[0]
            suffix = q.get("suffix", "")
            if suffix[:1].isalnum():  # "days" -> " days", but "%" stays "%"
                suffix = " " + suffix
            st.metric(q["title"], fmt(value) + suffix, help=q.get("takeaway") or None)
            if q.get("question"):
                st.caption(q["question"])
        except Exception as err:
            st.metric(q["title"], "error")
            st.caption(str(err)[:200])


# ---------------------------------------------------------------- page
@st.cache_data(ttl=60, show_spinner="Connecting to the database...")
def connection_problem():
    """Returns None if we can connect, otherwise a plain-language explanation."""
    try:
        mysql.connector.connect(**db_settings()).close()
        return None
    except Exception as err:
        text = str(err)
        if "Access denied" in text:
            hint = "The user name or password in database_login.txt is wrong."
        elif "Unknown database" in text:
            hint = "DB_NAME in database_login.txt should be diagnostics_db."
        else:
            hint = ("The computer can't reach the database. Check DB_HOST and DB_PORT in "
                    "database_login.txt, and that you are online.")
        return hint, text


def main():
    st.sidebar.title("Operation Night Shift")
    host, user = os.getenv("DB_HOST", ""), os.getenv("DB_USER", "")
    if not host or not user or host.upper().startswith("TYPE"):
        st.error(
            "Your database login is missing. Open **database_login.txt** in this folder, "
            "type your host, port, user and password after the = signs, save it, "
            "then close the black window and double-click START_DASHBOARD again."
        )
        st.stop()

    problem = connection_problem()
    if problem:
        hint, detail = problem
        st.error(f"**Can't connect to the database.** {hint}")
        st.caption("After fixing database_login.txt, close the black window and double-click "
                   "START_DASHBOARD again. If it still fails, show this message to your instructor:")
        st.code(detail)
        st.stop()

    all_pages = pages()
    if not all_pages:
        st.error("No folders found in queries/. Each folder becomes a page.")
        st.stop()

    def label(name):
        items = all_pages[name]
        built = sum(1 for q in items if q["sql"])
        return f"{name}  ({built}/{len(items)} built)"

    choice = st.sidebar.radio("Page", list(all_pages), format_func=label)
    if st.sidebar.button("Refresh data", type="primary"):
        st.cache_data.clear()
        st.rerun()

    total = sum(len(v) for v in all_pages.values())
    built = sum(1 for v in all_pages.values() for q in v if q["sql"])
    st.sidebar.progress(built / total if total else 0.0, text=f"{built} of {total} charts built")
    st.sidebar.caption(f"Data source: {os.getenv('DB_NAME', 'diagnostics_db')} on {os.getenv('DB_HOST')}")

    st.title(choice)
    items = all_pages[choice]
    kpis = [q for q in items if q["chart"] == "kpi"]
    charts = [q for q in items if q["chart"] != "kpi"]

    for start in range(0, len(kpis), 5):
        row = kpis[start:start + 5]
        for col, q in zip(st.columns(len(row)), row):
            with col:
                kpi_tile(q)

    for start in range(0, len(charts), 2):
        row = charts[start:start + 2]
        for col, q in zip(st.columns(2), row):
            with col:
                chart_card(q)


main()
