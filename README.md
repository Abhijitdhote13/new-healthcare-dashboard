# Operation Night Shift: dashboard kit

**What this is:** a ready-made dashboard for your capstone project.
You don't write any Python. You write SQL, the same way you do in MySQL Workbench,
and each query becomes a chart on the dashboard.

## What's in this folder

| File or folder | What it is | Do you touch it? |
| --- | --- | --- |
| `START_DASHBOARD` (`.bat`) | Double-click to start the dashboard (Windows) | Yes, every time |
| `START_DASHBOARD_mac.command` | The same, for a Mac | Mac only |
| `database_login.txt` | Your database login | Once, at setup |
| `queries` | One `.sql` file per chart. Three folders = three pages: Home, Patient Journey, Devices & Money | Yes: this is where you work |
| `casebook.sql` | All your answers, one per question | Yes |
| everything else | Makes the dashboard run | No, leave it alone |

---

## Step 1 · Set up your laptop (once, about 30 minutes)

You install one program, **Python**. Python is the free engine that runs the dashboard.
You will never type Python yourself.

### On Windows

1. **Install Python.** Open the **Microsoft Store** app, search for **Python Install Manager**,
   and click **Get**. Wait until it says it's installed.
2. **Unzip the kit.** Right-click `nightshift-dashboard.zip` → **Extract All** → **Extract**.
   You now have a folder called `nightshift-dashboard`. Keep it somewhere easy, such as Documents.
3. **Add your login.** In that folder, double-click `database_login.txt`. Notepad opens.
   Replace each `TYPE_..._HERE` with your details (the same ones your MySQL Workbench connection to Aiven uses: in Workbench, **Database → Manage Connections**).
   Press **Ctrl+S** to save, then close Notepad.
4. **Start the dashboard.** Double-click `START_DASHBOARD`.
   If Windows asks whether to run it, click **Run** (or **More info → Run anyway**).
   A black window opens. **The first time only**, it installs what it needs: this takes 2-5 minutes.
   Then your web browser opens the dashboard by itself.
5. **Check it works.** The Home page should show **100,000** total orders. If it does, you're ready.

### On a Mac

1. **Install Python.** Go to python.org → **Downloads** → **Download Python for macOS**.
   Open the downloaded file and click **Continue / Agree / Install** until it finishes.
2. **Unzip the kit.** Double-click `nightshift-dashboard.zip`.
3. **Add your login.** Right-click `database_login.txt` → **Open With → TextEdit**.
   Fill in your details, press **Cmd+S**, and close it.
4. **Start the dashboard.** Double-click `START_DASHBOARD_mac.command`. The first time, the Mac may refuse
   because the file was downloaded. If so, open **System Settings → Privacy & Security**, scroll down,
   click **Open Anyway**, and double-click the file again. (On older Macs: right-click → **Open** → **Open**.)
5. **Check it works.** The Home page should show **100,000** total orders.

### Every day after that

Double-click `START_DASHBOARD` (Mac: `START_DASHBOARD_mac.command`). **Keep the black (Mac: Terminal) window open** while you work.
Closing it stops the dashboard.

---

## Step 2 · Fill a chart (repeat for each chart)

The dashboard has 3 pages and 18 slots. 4 are already filled as examples. The other 14 say **"Not built yet"**: 7 for each student.
Each slot is one `.sql` file in the `queries` folder.

1. In **MySQL Workbench**: **File → Open SQL Script** → your kit folder → `queries` → the page folder →
   the slot file, for example `1_patient_journey/03_funnel.sql`.
2. **Read the top lines** (they start with `--`). The `needs:` line tells you which columns your
   query must return. Name your columns exactly like that, using `AS`.
3. **Write your query underneath** the top lines. Run it in Workbench and check the result looks right.
4. **Save** the file (**Ctrl+S**, or **Cmd+S** on a Mac).
5. In the dashboard, click **Refresh data**. Your chart appears.
6. On the `-- takeaway:` line, write one sentence about what the chart shows. Save and refresh again.

Write the query in `casebook.sql` first (under its question number), then copy it into the slot.

### The top lines of a slot

| Line | What it means |
| --- | --- |
| `title` | The name on the chart |
| `chart` | The type of chart: `kpi` (one big number), `bar`, `line` or `table` |
| `x`, `y`, `color` | Which of your columns go on the chart. Already filled in for you |
| `needs` | The columns your query must return |
| `question` | The case-file question this chart answers |
| `takeaway` | Your one-sentence finding. You write this |

Only change the `takeaway` line. Leave the other top lines as they are.

**Handy tips**
- Bars appear in the order of your `ORDER BY`.
- Use `2026-10-26` as "today" (the last day in the data), never `CURDATE()`.
- `reads` is a reserved word in MySQL 8. Call a column `read_count` instead.

---

## Step 3 · Present

Double-click `START_DASHBOARD`, open the Home page, and walk the board through your pages.
Under every chart, **SQL and data** shows the query behind it, so you can prove any number.

---

## Getting help from AI (ChatGPT or Claude, in your web browser)

Good things to ask:
- "Explain this MySQL error and how to fix it: ..." (paste the error message)
- "My query returns these columns: ... The slot needs: ... What should I change?"
- "Check this SQL for double counting after the join: ..."

Rules:
- Write the SQL yourself first. Then let AI explain or check it.
- If AI suggests different SQL, run it in Workbench and compare the numbers with yours.
- Never paste `database_login.txt` or patient names into an AI tool.

---

## When something goes wrong

| What you see | What to do |
| --- | --- |
| "Python is not installed yet" | Do Step 1.1 again, restart the laptop, then double-click `START_DASHBOARD` |
| Notepad opens with "Please add your database login" | Fill in your login, save, close Notepad, double-click `START_DASHBOARD` again |
| "The install did not finish" | Check your internet. Office Wi-Fi sometimes blocks downloads: try a phone hotspot. Then double-click again |
| "Can't connect to the database" in the browser | Your login has a typo. Compare it with MySQL Workbench, fix `database_login.txt`, close the black window, double-click `START_DASHBOARD` again |
| A chart shows a red box | Read the message: usually a SQL typo, or a column name that doesn't match `needs`. Fix the file, save, click **Refresh data** |
| The browser didn't open | Open your browser yourself and go to **http://localhost:8501** |
| A chart shows old numbers | Click **Refresh data** |
| Mac: the file "cannot be opened" or "could not be verified" | System Settings → **Privacy & Security** → **Open Anyway**, then double-click again |

Still stuck? Take a photo of the black window and the browser, and send both to your instructor.

## Words you might meet

- **Python**: the free program that runs the dashboard. You only install it.
- **The dashboard**: a web page that runs on your own laptop, at `localhost:8501`. Nobody else can see it.
- **The black window**: where the dashboard runs. Keep it open; close it to stop.
- **Slot**: a `.sql` file in `queries` that becomes one chart.
