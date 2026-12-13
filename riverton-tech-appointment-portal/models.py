from flask_sqlalchemy import SQLAlchemy
from werkzeug.security import check_password_hash, generate_password_hash


# This object connects my Python classes to the database after the app starts.
db = SQLAlchemy()


# The User table stores the information needed for an account. I only save a
# password hash because the original password should never be stored.
class User(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    full_name = db.Column(db.String(120), nullable=False)
    email = db.Column(db.String(255), unique=True, nullable=False)
    password_hash = db.Column(db.String(255), nullable=False)

    appointments = db.relationship(
        "Appointment", back_populates="user", cascade="all, delete-orphan"
    )

    def set_password(self, password):
        self.password_hash = generate_password_hash(password)

    def check_password(self, password):
        return check_password_hash(self.password_hash, password)


# Each row in this table is one appointment time a student can choose.
class TimeSlot(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    start_time = db.Column(db.DateTime, unique=True, nullable=False)

    appointment = db.relationship(
        "Appointment", back_populates="slot", uselist=False
    )


# This table connects one user to one time slot. Making slot_id unique is what
# stops the same appointment time from being assigned to two students.
class Appointment(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    user_id = db.Column(db.Integer, db.ForeignKey("user.id"), nullable=False)
    slot_id = db.Column(
        db.Integer,
        db.ForeignKey("time_slot.id"),
        unique=True,
        nullable=False,
    )

    user = db.relationship("User", back_populates="appointments")
    slot = db.relationship("TimeSlot", back_populates="appointment")
