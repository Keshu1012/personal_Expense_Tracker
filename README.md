# Project 09 | Personal expense tracker and budget dashboard
ABES • Second-year B.Tech • Data analytics

## Start here
Extract the entire ZIP. Double-click Dashboard.html. No web server or installation is needed. Click the August dot, then Study. Switch to September and select Study again to see the refund. Demo.avi is a silent, captioned 25-second walkthrough of this browser dashboard. Play it in VLC or another MJPEG player.

## Problem and data
An annual spending total can hide months when a student spends more than planned. Which months exceeded the limit and which purchases explain the difference? This example uses synthetic 2025 student expenses in whole Indian rupees. Positive entries are purchases and negative entries are refunds credited on the posting date. No real payment details are included.

## Run the pipeline
1. In a terminal inside the extracted folder run **python clean.py** with Python 3.10 or newer. No pip packages are needed. It reads raw.csv and budgets.csv, checks IDs and dates, maps descriptions to categories, then writes expenses.csv, monthly.csv, load.sql and Dashboard.html. The sample generator runs only if both inputs are absent. Keep template.html beside the script.
2. Open oracle.sql in Oracle SQL Developer in a fresh practice schema with table, procedure and view creation privileges. Run Script (F5) with load.sql in the same directory. Alternatively use @oracle.sql in SQL*Plus. Run only once per fresh schema. Review the procedure output and compare the monthly_summary view with monthly.csv. To repeat a single check run EXEC check_budget('2025-08'); in script mode. Expect OVER by INR 3257. The script commits the demo inserts.
3. Open Budget.pbip in Power BI Desktop with project and enhanced report format support enabled. Keep both Budget folders alongside it. Refresh to populate the embedded Power Query sample tables. Use the Month slicer and the pie drill-down control to explore Category then Item. Save As Budget.pbix for submission. The report uses a snapshot of the same cleaned data loaded into Oracle. It does not require a live Oracle connection.
4. For changed inputs, run python clean.py and then python powerbi.py. The second script regenerates report definitions and can overwrite visual edits. Keep a backup. Use a fresh Oracle schema for the new load.
5. Run python verify.py to check the supplied sample. Expected values are specific to this sample.
6. To publish your own copy, create an empty GitHub repository. In the extracted folder run git init, git add ., git commit -m "Personal expense tracker", git branch -M main, git remote add origin YOUR_REPOSITORY_URL and git push -u origin main. Keep credentials and real expenses out of the repository.

## Model and KPI definitions

```mermaid
erDiagram
    BUDGETS ||--o{ EXPENSES : covers
    BUDGETS {
        varchar month_key PK
        number limit_inr
    }
    EXPENSES {
        number expense_id PK
        date paid_on
        varchar month_key FK
        varchar item
        varchar category
        number amount
    }
```

One budget per month avoids multiplying the limit by the number of transactions. Net spend is the signed sum. Balance equals budget minus net spend. A month is over budget only when its balance is negative. Count over-budget months individually. The pie shows positive purchases so refunds never become negative slices. The line shows net spending. The browser category selector changes only the ledger. Power BI uses native visual interactions.

## Manual Power BI setup if your Desktop version rejects the project
Import expenses.csv as Expenses and budgets.csv as Budgets. Keep Month in each table as text, Amount and Budget as whole numbers. Relate Budgets[Month] (one) to Expenses[Month] (many), single filter direction. Add each measure separately from measures.txt. Build four cards for Budget INR, Net spend, Remaining and Over months. Use Budgets[Month] for the slicer and line chart axis with Net spend and Budget INR as values. Sort ascending by Month. Use Category then Item as pie legend hierarchy with Purchases as values. Add Day, Category, Item and Net spend to a table. Save as PBIX.

## Submission checks
See Findings.md. The Oracle scripts and Power BI source require testing in their desktop applications. The video demonstrates the HTML version. Include the saved PBIX and your GitHub URL in your final submission.

## Live frontend + backend application

Run `python server.py` with Python 3.10+ and open http://127.0.0.1:8000/live.html. No packages are required. The browser calls a local JSON API backed by SQLite. The database is seeded once from synthetic expenses.csv; additions and deletions persist across restarts. The original static dashboard and analytics remain available separately.

Add whole-rupee expenses or negative refunds, filter by month or text, export the filtered ledger, and delete entries with confirmation. The server exposes only the live UI and API; database files cannot be downloaded. This is a local single-user demo, bound to loopback, without account authentication.

API: GET /api/expenses, POST /api/expenses with day/item/category/amount JSON, DELETE /api/expenses/{id}. Delete tracker.sqlite3 while the server is stopped to restore the sample.
