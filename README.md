<h1 align="center">🧪 City Lab</h1>
<p align="center"><b>Laboratory Management System</b><br>Patients, test orders, billing, results and accounts for a small lab.</p>
<p align="center">
<img src="https://img.shields.io/badge/Python-3-1f3b73?logo=python&logoColor=white">
<img src="https://img.shields.io/badge/Django-5-0d1730?logo=django&logoColor=white">
<img src="https://img.shields.io/badge/Bootstrap-5-7952B3?logo=bootstrap&logoColor=white">
<img src="https://img.shields.io/badge/SQLite-database-d4af37?logo=sqlite&logoColor=white">
<img src="https://img.shields.io/badge/tests-passing-2ea44f">
</p>

![Dashboard](screenshots/dashboard.png)

## ✨ Features
- Login with two roles: **admin** (everything) and **reception** (patients, orders, results, reports)
- Patient registration and search
- Test price list with units and normal ranges
- Bill with discount, part payment and due collection; old bills keep their old prices
- Result entry and printable / PDF-ready report
- Referring doctors with commission percentage
- Expenses and an accounts summary for any date range
- Mobile friendly (Bootstrap 5), automated tests

## 📸 Screens
| Dashboard | New order |
|---|---|
| ![Dashboard](screenshots/dashboard.png) | ![New order](screenshots/new-order.png) |
| ![Report](screenshots/report.png) | ![Accounts](screenshots/accounts.png) |

All names and numbers shown are made-up demo data.

## 🚀 Run it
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
