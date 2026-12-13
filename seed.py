from datetime import datetime, timedelta

from app import create_app
from models import TimeSlot, db


# I use this helper to find the date of the next Monday instead of keeping old
# appointment dates in the project.
def next_monday():
    today = datetime.now()
    days_ahead = (7 - today.weekday()) % 7
    return today + timedelta(days=days_ahead or 7)


# I create the app here because the database needs the Flask app's settings.
app = create_app()

with app.app_context():
    # I only add sample times when the table is empty. This prevents duplicate
    # times every time I run the file while practicing.
    if db.session.scalar(db.select(db.func.count(TimeSlot.id))) == 0:
        monday = next_monday()
        slots = []

        for day_number in (0, 2, 4):
            day = monday + timedelta(days=day_number)
            for hour in (10, 11, 14):
                start_time = day.replace(
                    hour=hour, minute=0, second=0, microsecond=0
                )
                slots.append(TimeSlot(start_time=start_time))

        db.session.add_all(slots)
        db.session.commit()
        print(f"Created {len(slots)} appointment times.")
    else:
        print("Appointment times already exist.")
