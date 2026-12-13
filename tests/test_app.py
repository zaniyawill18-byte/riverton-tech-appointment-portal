from datetime import datetime, timedelta

import pytest

from app import create_app
from models import Appointment, TimeSlot, User, db


# This creates a small test version of my app with its own temporary database.
# Each test starts with three appointment times it can use.
@pytest.fixture
def app():
    test_app = create_app(
        {
            "TESTING": True,
            "SQLALCHEMY_DATABASE_URI": "sqlite://",
            "WTF_CSRF_ENABLED": False,
        }
    )

    with test_app.app_context():
        start_time = datetime(2030, 1, 7, 10, 0)
        for hour in range(3):
            db.session.add(TimeSlot(start_time=start_time + timedelta(hours=hour)))
        db.session.commit()

    yield test_app

    with test_app.app_context():
        db.drop_all()


@pytest.fixture
def client(app):
    return app.test_client()


# Several tests need a signed-in student, so I put those repeated steps here.
def register_and_login(client, email="student@example.com"):
    client.post(
        "/register",
        data={
            "full_name": "Student Name",
            "email": email,
            "password": "password123",
        },
    )
    return client.post(
        "/login",
        data={"email": email, "password": "password123"},
        follow_redirects=True,
    )


# This test walks through account creation and checks that the password was hashed.
def test_user_can_register_and_log_in(app, client):
    response = register_and_login(client)

    assert response.status_code == 200
    assert b"Welcome, Student" in response.data

    with app.app_context():
        user = db.session.scalar(db.select(User))
        assert user.email == "student@example.com"
        assert user.password_hash != "password123"


# This test checks the main goal of the app, which is saving an appointment.
def test_user_can_book_an_appointment(app, client):
    register_and_login(client)

    with app.app_context():
        slot = db.session.scalar(db.select(TimeSlot).order_by(TimeSlot.id))
        slot_id = slot.id

    response = client.post(
        "/appointments",
        data={"slot_id": slot_id},
        follow_redirects=True,
    )

    assert b"appointment has been booked" in response.data

    with app.app_context():
        appointment = db.session.scalar(db.select(Appointment))
        assert appointment.slot_id == slot_id


# This test uses two students to make sure one time cannot be booked twice.
def test_same_time_cannot_be_booked_twice(app, client):
    register_and_login(client)

    with app.app_context():
        slot_id = db.session.scalar(db.select(TimeSlot).order_by(TimeSlot.id)).id

    client.post("/appointments", data={"slot_id": slot_id})
    client.post("/logout")
    register_and_login(client, email="second@example.com")

    response = client.post(
        "/appointments",
        data={"slot_id": slot_id},
        follow_redirects=True,
    )

    assert b"just booked" in response.data


# I grouped rescheduling and canceling here because they are the two ways a
# student can change an appointment they already created.
def test_user_can_reschedule_and_cancel(app, client):
    register_and_login(client)

    with app.app_context():
        slots = db.session.scalars(db.select(TimeSlot).order_by(TimeSlot.id)).all()
        first_slot_id = slots[0].id
        second_slot_id = slots[1].id

    client.post("/appointments", data={"slot_id": first_slot_id})

    with app.app_context():
        appointment_id = db.session.scalar(db.select(Appointment)).id

    client.post(
        f"/appointments/{appointment_id}/edit",
        data={"slot_id": second_slot_id},
    )

    with app.app_context():
        appointment = db.session.get(Appointment, appointment_id)
        assert appointment.slot_id == second_slot_id

    client.post(f"/appointments/{appointment_id}/cancel")

    with app.app_context():
        assert db.session.get(Appointment, appointment_id) is None
