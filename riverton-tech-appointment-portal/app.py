import os

from dotenv import load_dotenv
from flask import Flask, abort, flash, redirect, render_template, request, session, url_for
from flask_wtf.csrf import CSRFProtect

from models import Appointment, TimeSlot, User, db


# I load the values from my .env file here so I do not have to place private
# information directly in the code.
load_dotenv()
csrf = CSRFProtect()


def create_app(test_config=None):
    # This is the main setup for my app. I keep it in a function so my tests
    # can create a separate version without changing my regular database.
    app = Flask(__name__)
    app.config["SECRET_KEY"] = os.getenv("SECRET_KEY", "dev-only-change-me")
    app.config["SQLALCHEMY_DATABASE_URI"] = os.getenv(
        "DATABASE_URL", "sqlite:///riverton_tech.db"
    )
    app.config["SQLALCHEMY_TRACK_MODIFICATIONS"] = False

    if test_config:
        app.config.update(test_config)

    db.init_app(app)
    csrf.init_app(app)

    def get_signed_in_user():
        # I save the user's ID when they log in. This helper uses that ID to
        # find the full user record when another page needs it.
        user_id = session.get("user_id")
        if user_id is None:
            return None
        return db.session.get(User, user_id)

    def get_available_slots(current_appointment=None):
        # I start with every time in the database, then keep the times that do
        # not have an appointment. The student's current time stays visible
        # while they are rescheduling.
        all_slots = TimeSlot.query.order_by(TimeSlot.start_time).all()
        available_slots = []

        for time_slot in all_slots:
            slot_is_open = time_slot.appointment is None
            slot_is_current = (
                current_appointment is not None
                and time_slot.id == current_appointment.slot_id
            )

            if slot_is_open or slot_is_current:
                available_slots.append(time_slot)

        return available_slots

    def get_users_appointment(appointment_id, user_id):
        # I check both IDs so a student can only change an appointment that
        # belongs to their own account.
        return Appointment.query.filter_by(
            id=appointment_id,
            user_id=user_id,
        ).first()

    # This first route decides which page a visitor should see when the app opens.
    @app.route("/")
    def home():
        if "user_id" in session:
            return redirect(url_for("dashboard"))
        return redirect(url_for("login"))

    # The registration route collects a name, email, and password. I check the
    # information before creating a new user so incomplete accounts are not saved.
    @app.route("/register", methods=["GET", "POST"])
    def register():
        if request.method == "POST":
            full_name = request.form.get("full_name", "").strip()
            email = request.form.get("email", "").strip().lower()
            password = request.form.get("password", "")

            existing_user = User.query.filter_by(email=email).first()

            if not full_name or not email or not password:
                flash("All fields are required.", "error")
            elif len(password) < 8:
                flash("Password must contain at least eight characters.", "error")
            elif existing_user:
                flash("An account already exists for that email address.", "error")
            else:
                user = User(full_name=full_name, email=email)
                user.set_password(password)
                db.session.add(user)
                db.session.commit()
                flash("Account created. You can now sign in.", "success")
                return redirect(url_for("login"))

        return render_template("register.html")

    # The login route compares the submitted password with the saved password hash.
    # If they match, I save the user's ID in the session.
    @app.route("/login", methods=["GET", "POST"])
    def login():
        if request.method == "POST":
            email = request.form.get("email", "").strip().lower()
            password = request.form.get("password", "")
            user = User.query.filter_by(email=email).first()

            if user and user.check_password(password):
                session.clear()
                session["user_id"] = user.id
                return redirect(url_for("dashboard"))

            flash("Email or password is incorrect.", "error")

        return render_template("login.html")

    # Logging out clears the session so protected pages require another login.
    @app.post("/logout")
    def logout():
        session.clear()
        flash("You have been signed out.", "success")
        return redirect(url_for("login"))

    # The dashboard brings together the signed-in student, their appointments,
    # and the times that are still available to book.
    @app.get("/dashboard")
    def dashboard():
        signed_in_user = get_signed_in_user()
        if signed_in_user is None:
            return redirect(url_for("login"))

        appointments = signed_in_user.appointments

        return render_template(
            "dashboard.html",
            user=signed_in_user,
            current_user=signed_in_user,
            appointments=appointments,
            slots=get_available_slots(),
        )

    # This route creates an appointment using the time selected on the dashboard.
    # The database also protects the time in case two students choose it at once.
    @app.post("/appointments")
    def book_appointment():
        signed_in_user = get_signed_in_user()
        if signed_in_user is None:
            return redirect(url_for("login"))

        slot_id = request.form.get("slot_id", type=int)
        selected_slot = db.session.get(TimeSlot, slot_id) if slot_id else None

        if selected_slot is None:
            flash("Choose an available appointment time.", "error")
        elif selected_slot.appointment is not None:
            flash("That time was just booked. Please choose another.", "error")
        else:
            new_appointment = Appointment(
                user_id=signed_in_user.id,
                slot_id=selected_slot.id,
            )
            db.session.add(new_appointment)
            db.session.commit()
            flash("Your appointment has been booked.", "success")

        return redirect(url_for("dashboard"))

    # A student can use this route to view other available times and save a new one.
    # I include the user's ID in the query so they can only edit their own appointment.
    @app.route("/appointments/<int:appointment_id>/edit", methods=["GET", "POST"])
    def edit_appointment(appointment_id):
        signed_in_user = get_signed_in_user()
        if signed_in_user is None:
            return redirect(url_for("login"))

        current_appointment = get_users_appointment(
            appointment_id,
            signed_in_user.id,
        )

        if current_appointment is None:
            abort(404)

        if request.method == "POST":
            slot_id = request.form.get("slot_id", type=int)
            selected_slot = db.session.get(TimeSlot, slot_id) if slot_id else None

            if selected_slot is None:
                flash("Choose an available appointment time.", "error")
            elif (
                selected_slot.appointment is not None
                and selected_slot.id != current_appointment.slot_id
            ):
                flash("That time is no longer available.", "error")
            else:
                current_appointment.slot_id = selected_slot.id
                db.session.commit()
                flash("Your appointment has been updated.", "success")
                return redirect(url_for("dashboard"))

        return render_template(
            "edit_appointment.html",
            current_user=signed_in_user,
            appointment=current_appointment,
            slots=get_available_slots(current_appointment),
        )

    # Canceling removes the appointment but keeps the time slot available for
    # another student to choose later.
    @app.post("/appointments/<int:appointment_id>/cancel")
    def cancel_appointment(appointment_id):
        signed_in_user = get_signed_in_user()
        if signed_in_user is None:
            return redirect(url_for("login"))

        current_appointment = get_users_appointment(
            appointment_id,
            signed_in_user.id,
        )

        if current_appointment is None:
            abort(404)

        db.session.delete(current_appointment)
        db.session.commit()
        flash("Your appointment has been canceled.", "success")
        return redirect(url_for("dashboard"))

    # This gives the user a helpful page instead of a plain browser error.
    @app.errorhandler(404)
    def page_not_found(_error):
        return render_template("errors/404.html"), 404

    with app.app_context():
        # This creates any missing tables when I start the app for the first time.
        db.create_all()

    return app


# This creates the regular version of the app that runs on my computer.
app = create_app()


if __name__ == "__main__":
    app.run(debug=True)
