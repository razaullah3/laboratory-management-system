# Laboratory Management System (Django)

A web app for a small medical laboratory: patients, test orders, billing, results, printable reports, doctor referrals, expenses and accounts. A final-year project idea, rebuilt in Python and Django.

## Features
- Login with two roles: **admin** (everything) and **reception** (patients, orders, results, reports)
- Patient registration and search
- Test price list with units and normal ranges
- Bill with discount, part payment and due collection; old bills keep their old prices
- Result entry and printable / PDF-ready report
- Referring doctors with commission percentage
- Expenses and an accounts summary for any date range
- Mobile friendly (Bootstrap 5), automated tests

## Screenshots
| Dashboard | New order |
|---|---|
| ![Dashboard](screenshots/dashboard.png) | ![New order](screenshots/new-order.png) |
| ![Report](screenshots/report.png) | ![Accounts](screenshots/accounts.png) |

All names and numbers shown are made-up demo data.

## Run it
```bash
python -m venv venv
venv\Scripts\activate          # Linux/Mac: source venv/bin/activate
pip install -r requirements.txt
python manage.py migrate
python manage.py seed_demo     # demo data; logins are written to demo_login.txt
python manage.py runserver
```
Run the tests with `python manage.py test lab`.

## Stack
Python · Django · SQLite · Bootstrap 5 · HTML, CSS, JavaScript

## Note
For learning and demonstration. Before real use with patient data: set `DJANGO_DEBUG=0` and `DJANGO_SECRET_KEY`, use HTTPS and take backups.
