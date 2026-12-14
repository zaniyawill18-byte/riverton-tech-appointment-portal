# Riverton Tech Student Services Portal

This is a student appointment booking application that I built for my academic capstone. It gives students a simple way to create an account, sign in, and manage academic advising appointments.

My original team was unable to finish the project, so I completed the application independently. This gave me practice working through a full project, connecting a user interface to a database, and troubleshooting features from beginning to end.

## Live demo

[Open the interactive Riverton Tech demo](https://zaniyawill18-byte.github.io/zaniya-williams-dev/riverton-demo/)

The portfolio demo uses sample information and resets when the page is refreshed.

## Features

- Create an account and sign in
- View available appointment times
- Book an advising appointment
- Reschedule or cancel an appointment
- Prevent two students from booking the same time
- Prevent students from changing another student's appointment

## Tools used

- Python
- Flask
- SQLAlchemy
- HTML and CSS
- SQLite
- Pytest

## Project files

```text
app.py              application setup and routes
models.py           database tables
seed.py             sample appointment times
templates/          page layouts
static/             styles and logo
tests/test_app.py   basic feature tests
```

## How the code works

1. `app.py` starts Flask and connects the database.
2. A route runs when the browser asks for a page, such as `/login` or `/dashboard`.
3. The route reads information from a form or the database.
4. The route either saves a change or sends information to a template.
5. The template builds the HTML page that the student sees.

The three classes in `models.py` describe the information stored by the app:

- `User` stores an account.
- `TimeSlot` stores a date and time that can be booked.
- `Appointment` connects one user to one time slot.

The appointment table has a unique `slot_id`. This means one time slot can only belong to one appointment.

## Run the project on Windows

1. Download or clone this repository.
2. Open the project folder in Visual Studio Code.
3. Open the terminal and create a virtual environment:

```powershell
py -m venv .venv
```

4. Install the required packages with the virtual environment's Python:

```powershell
.\.venv\Scripts\python.exe -m pip install -r requirements.txt
```

5. Copy `.env.example` to a new file named `.env` and replace the example secret key.
6. Create the database and add sample appointment times:

```powershell
.\.venv\Scripts\python.exe seed.py
```

7. Start the application:

```powershell
.\.venv\Scripts\python.exe app.py
```

8. Open `http://127.0.0.1:5000` in a browser.

## Run the tests

The tests cover the main actions a student can complete, including signing in, booking, rescheduling, canceling, and preventing a duplicate booking.

```powershell
.\.venv\Scripts\python.exe -m pytest -q
```

## What I learned

This project helped me understand how routes connect a browser to Python code, how related information is stored in a database, and why user input and appointment ownership need to be checked before data is changed. I am continuing to strengthen these skills as I build more projects.
