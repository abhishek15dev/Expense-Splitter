# Split Mate: Expense Splitter (IITR Hostel Edition)

A web app for splitting shared expenses in hostel life: rooms, mess tables, trips and club events.

**Live app:** https://expense-splitter-6or2.onrender.com
(free hosting, so the first visit after a quiet spell can take about a minute)

**Demo video:** to be added

## Features
- Sign up and log in
- Create a group, or join one with an invite code
- Split an expense equally, by exact amounts or by percentage
- Add, edit and delete expenses, with history and live balances
- Settle-up plan with as few payments as possible
- Record full or part payments, and undo a record
- Download a group's expenses and payments as a CSV file
- Works on phone screens

## How it works
- **Backend:** FastAPI and SQLAlchemy (Python). **Frontend:** plain HTML, CSS and JavaScript.
- **Database:** SQLite on my laptop, PostgreSQL (Neon) online. **Hosting:** Render.
- **Money** is stored as whole paise, so there are no decimal rounding errors. Leftover paise are handed out one at a time.
- **Balances** are not stored. They are calculated from expenses and payments on each request, so they cannot go out of step.
- **Settle up:** people whose balances add to zero can settle among themselves. The app looks for as many such sets as possible, which gives the fewest payments. This is exact for up to 12 unsettled people; above that it uses a greedy method (biggest debtor pays biggest creditor), which may need extra payments.
- **Security:** passwords are hashed with bcrypt, the login is a signed cookie, and only members can see a group.

## Run it on your computer (Windows PowerShell, Python 3.11)
```powershell
git clone https://github.com/abhishek15dev/Expense-Splitter.git
cd Expense-Splitter
py -3.11 -m venv venv
venv\Scripts\activate
pip install -r requirements.txt
python -m uvicorn app.main:app --reload --port 8001
```
Open http://localhost:8001. A local database file, `expenses.db`, is created automatically.

Run the tests with `python -m pytest -q`.

When deploying, set `DATABASE_URL` (PostgreSQL connection string) and `SECRET_KEY` (a long random value).

## Code layout
| Path | What is in it |
|---|---|
| `app/logic.py` | Splitting, balances and settle-up calculations |
| `app/models.py`, `app/db.py` | Database tables and connection |
| `app/auth.py` | Sign up, log in, log out |
| `app/groups.py` | Groups, invite codes, membership checks |
| `app/expenses.py` | Expenses and balances |
| `app/settle.py` | Settle-up plan and payment records |
| `app/export.py` | CSV download |
| `static/` | The web page, its styling and scripts |
| `tests/` | Automated tests |

## Project notes

### Tools used
Python, FastAPI, SQLAlchemy, SQLite, PostgreSQL, bcrypt, pytest, Git and GitHub, Render, Neon. I used AI tools while building this.

### What broke
- Another project of mine was using the same local address, so the browser showed that project's page. Fixed by running this app on port 8001.
- After an update, the browser kept using old scripts, leaving lists empty. The app now tells the browser to check for new files.
- A group created on my laptop was missing on the live site, because the two use separate databases.

### What I learned
- Working with branches and pull requests, one feature at a time.
- Deploying a web app, and keeping secrets in environment variables instead of the code.
- Why money should be stored as whole numbers.

## Limitations
- No password reset.
- Any group member can edit or delete any expense or payment record.
- Groups and members cannot be removed.
- Payments are only recorded; no money moves through the app.
