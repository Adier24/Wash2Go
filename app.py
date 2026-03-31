from flask import Flask, render_template, request, redirect, url_for
import sqlite3

app = Flask(__name__)

DATABASE = "database.db"


def get_db_connection():
    conn = sqlite3.connect(DATABASE)
    conn.row_factory = sqlite3.Row
    return conn


def init_db():
    conn = get_db_connection()

    conn.execute("""
        CREATE TABLE IF NOT EXISTS appointments (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            customer_name TEXT NOT NULL,
            phone TEXT NOT NULL,
            location TEXT NOT NULL,
            appointment_date TEXT NOT NULL,
            appointment_time TEXT NOT NULL,
            service_type TEXT NOT NULL,
            price TEXT NOT NULL DEFAULT '0',
            notes TEXT
        )
    """)

    try:
        conn.execute("ALTER TABLE appointments ADD COLUMN price TEXT NOT NULL DEFAULT '0'")
    except sqlite3.OperationalError:
        pass

    conn.commit()
    conn.close()


init_db()


# PAGINA PRINCIPAL DEL CARWASH
@app.route("/")
def home():
    return render_template("project.html")


# PAGINA DEL FORMULARIO PARA SACAR CITA
@app.route("/index")
def index():
    return render_template("index.html")


# PROCESAR CITA
@app.route("/book", methods=["POST"])
def book():
    customer_name = request.form.get("customer_name", "").strip()
    phone = request.form.get("phone", "").strip()
    location = request.form.get("location", "").strip()
    appointment_date = request.form.get("appointment_date", "").strip()
    appointment_time = request.form.get("appointment_time", "").strip()
    services = request.form.getlist("service_type")
    price = request.form.get("price", "0").strip()
    notes = request.form.get("notes", "").strip()

    service_type = ", ".join(services)

    if not customer_name or not phone or not location or not appointment_date or not appointment_time or not services:
        return "Error: Missing required fields.", 400

    conn = get_db_connection()
    cursor = conn.cursor()

    cursor.execute("""
        INSERT INTO appointments (
            customer_name, phone, location,
            appointment_date, appointment_time,
            service_type, price, notes
        ) VALUES (?, ?, ?, ?, ?, ?, ?, ?)
    """, (
        customer_name,
        phone,
        location,
        appointment_date,
        appointment_time,
        service_type,
        price,
        notes
    ))

    conn.commit()
    conn.close()

    return render_template(
        "confirm.html",
        customer_name=customer_name,
        phone=phone,
        location=location,
        appointment_date=appointment_date,
        appointment_time=appointment_time,
        service_type=service_type,
        price=price,
        notes=notes
    )


# HISTORIAL DE CITAS
@app.route("/history")
def history():
    conn = get_db_connection()
    appointments = conn.execute("""
        SELECT * FROM appointments
        ORDER BY id DESC
    """).fetchall()
    conn.close()

    return render_template("history.html", appointments=appointments)


if __name__ == "__main__":
    app.run(debug=True)