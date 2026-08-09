from flask import Flask, render_template, request, redirect, url_for
from flask_sqlalchemy import SQLAlchemy
import qrcode
import os


app = Flask(__name__)


# =========================
# DATABASE CONFIGURATION
# =========================

app.config["SQLALCHEMY_DATABASE_URI"] = "sqlite:///traffic.db"
app.config["SQLALCHEMY_TRACK_MODIFICATIONS"] = False

db = SQLAlchemy(app)


# =========================
# VIOLATION TABLE
# =========================

class Violation(db.Model):

    id = db.Column(
        db.Integer,
        primary_key=True
    )

    vehicle_number = db.Column(
        db.String(50),
        nullable=False
    )

    violation_type = db.Column(
        db.String(100),
        nullable=False
    )

    location = db.Column(
        db.String(100),
        nullable=False
    )

    date = db.Column(
        db.String(20),
        nullable=False
    )

    fine_amount = db.Column(
        db.Float,
        nullable=False
    )

    status = db.Column(
        db.String(20),
        default="Unpaid"
    )


# =========================
# CREATE DATABASE
# =========================

with app.app_context():
    db.create_all()


# =========================
# HOME
# =========================

@app.route("/")
def home():

    total = Violation.query.count()

    paid = Violation.query.filter_by(
        status="Paid"
    ).count()

    unpaid = Violation.query.filter_by(
        status="Unpaid"
    ).count()

    total_fine = db.session.query(
        db.func.sum(Violation.fine_amount)
    ).scalar() or 0

    return render_template(
        "index.html",
        total=total,
        paid=paid,
        unpaid=unpaid,
        total_fine=total_fine
    )


# =========================
# ADD VIOLATION
# =========================

@app.route("/add", methods=["GET", "POST"])
def add_violation():

    if request.method == "POST":

        vehicle_number = request.form[
            "vehicle_number"
        ]

        violation_type = request.form[
            "violation_type"
        ]

        location = request.form[
            "location"
        ]

        date = request.form[
            "date"
        ]

        fine_amount = request.form[
            "fine_amount"
        ]


        violation = Violation(

            vehicle_number=vehicle_number,

            violation_type=violation_type,

            location=location,

            date=date,

            fine_amount=float(
                fine_amount
            ),

            status="Unpaid"
        )


        db.session.add(
            violation
        )

        db.session.commit()


        return redirect(
            url_for("history")
        )


    return render_template(
        "add_violation.html"
    )


# =========================
# HISTORY + SEARCH + FILTER
# =========================

@app.route("/history")
def history():

    search = request.args.get(
        "search",
        ""
    ).strip()


    status = request.args.get(
        "status",
        ""
    ).strip()


    violation_type = request.args.get(
        "violation_type",
        ""
    ).strip()


    query = Violation.query


    # Vehicle number search

    if search:

        query = query.filter(
            Violation.vehicle_number.ilike(
                f"%{search}%"
            )
        )


    # Payment status filter

    if status:

        query = query.filter(
            Violation.status == status
        )


    # Violation type filter

    if violation_type:

        query = query.filter(
            Violation.violation_type
            == violation_type
        )


    violations = query.order_by(
        Violation.id.desc()
    ).all()


    return render_template(
        "history.html",
        violations=violations
    )


# =========================
# UPDATE VIOLATION
# =========================

@app.route(
    "/edit/<int:id>",
    methods=["GET", "POST"]
)
def edit_violation(id):

    violation = Violation.query.get_or_404(
        id
    )


    if request.method == "POST":

        violation.status = request.form[
            "status"
        ]


        db.session.commit()


        return redirect(
            url_for("history")
        )


    return render_template(
        "edit_violation.html",
        violation=violation
    )


# =========================
# PUBLIC STATUS PAGE
# =========================

@app.route("/status/<int:id>")
def status(id):

    violation = Violation.query.get_or_404(
        id
    )


    return render_template(
        "status.html",
        violation=violation
    )


# =========================
# MARK AS PAID
# =========================

@app.route("/pay/<int:id>")
def pay(id):

    violation = Violation.query.get_or_404(
        id
    )


    violation.status = "Paid"


    db.session.commit()


    return redirect(
        url_for(
            "status",
            id=id
        )
    )


# =========================
# DELETE VIOLATION
# =========================

@app.route("/delete/<int:id>")
def delete(id):

    violation = Violation.query.get_or_404(
        id
    )


    db.session.delete(
        violation
    )


    db.session.commit()


    return redirect(
        url_for("history")
    )


# =========================
# GENERATE QR CODE
# =========================

@app.route("/qr/<int:id>")
def generate_qr(id):

    violation = Violation.query.get_or_404(
        id
    )


    # Your laptop IP address
    phone_ip = "192.168.43.19"


    # URL opened after QR scan

    link = (
        f"http://{phone_ip}:5000"
        f"/status/{id}"
    )


    # Create QR folder

    qr_folder = os.path.join(
        app.root_path,
        "static",
        "qrcodes"
    )


    os.makedirs(
        qr_folder,
        exist_ok=True
    )


    # QR file path

    qr_file = os.path.join(
        qr_folder,
        f"violation_{id}.png"
    )


    # Generate QR

    qr = qrcode.make(
        link
    )


    qr.save(
        qr_file
    )


    return redirect(
        url_for(
            "show_qr",
            id=id
        )
    )


# =========================
# SHOW QR PAGE
# =========================

@app.route("/show-qr/<int:id>")
def show_qr(id):

    violation = Violation.query.get_or_404(
        id
    )


    return render_template(
        "qr.html",
        violation=violation
    )


# =========================
# RUN APPLICATION
# =========================

if __name__ == "__main__":

    app.run(
        host="0.0.0.0",
        port=5000,
        debug=True
    )