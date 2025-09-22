from flask import Flask, render_template, request, redirect, url_for, flash
from flask_sqlalchemy import SQLAlchemy
from datetime import datetime

app = Flask(__name__)
app.secret_key = "secret123"
app.config['SQLALCHEMY_DATABASE_URI'] = 'sqlite:///booking.db'
db = SQLAlchemy(app)

# Models
class Counselor(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    name = db.Column(db.String(100), nullable=False)

class Booking(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    pseudonym = db.Column(db.String(100), nullable=False)
    counselor_id = db.Column(db.Integer, db.ForeignKey('counselor.id'))
    slot_time = db.Column(db.String(50), nullable=False)
    email = db.Column(db.String(120), nullable=True)
    phone = db.Column(db.String(20), nullable=True)

# Routes
@app.route("/")
def index():
    return render_template("index.html")

@app.route("/book", methods=["GET", "POST"])
def book():
    counselors = Counselor.query.all()
    bookings = []
    selected_counselor = None

    if request.method == "POST":
        pseudonym = request.form["pseudonym"]
        counselor_id = int(request.form["counselor"])
        slot_time = request.form["slot_time"]
        reason = request.form.get("reason")
        reg_no = request.form.get("reg_no")

        # Convert slot_time to ISO format
        try:
            slot_time_iso = datetime.fromisoformat(slot_time).isoformat()
        except:
            flash("Invalid date/time format.", "error")
            return redirect(url_for("book"))

        # Check if slot already booked
        existing = Booking.query.filter_by(counselor_id=counselor_id, slot_time=slot_time_iso).first()
        if existing:
            flash(f"Slot already booked by {existing.pseudonym}. Please choose another.", "error")
            selected_counselor = Counselor.query.get(counselor_id)
            bookings = Booking.query.filter_by(counselor_id=counselor_id).all()
            return render_template("book.html", counselors=counselors, bookings=bookings, selected_counselor=selected_counselor)

        # Create new booking
        booking = Booking(
            pseudonym=pseudonym,
            counselor_id=counselor_id,
            slot_time=slot_time_iso,
            email=None,
            phone=reg_no
        )
        db.session.add(booking)
        db.session.commit()
        flash("Booking confirmed!", "success")
        return redirect(url_for("index"))

    return render_template("book.html", counselors=counselors, bookings=bookings, selected_counselor=selected_counselor)

@app.route("/calendar")
def calendar():
    bookings = Booking.query.all()
    return render_template("calendar.html", bookings=bookings)

if __name__ == "__main__":
    with app.app_context():
        db.create_all()
        # Add sample counselors if empty
        if Counselor.query.count() == 0:
            db.session.add(Counselor(name="Dr. Smith"))
            db.session.add(Counselor(name="Dr. Priya"))
            db.session.commit()
    app.run(debug=True)