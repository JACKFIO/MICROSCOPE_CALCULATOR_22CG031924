from flask import Flask, render_template, request, redirect, url_for, flash, send_from_directory
import sqlite3
import os
from datetime import datetime
from werkzeug.utils import secure_filename

app = Flask(__name__)
app.secret_key = "csc442_microscope_calculator_secret_key_2025"

DB_NAME = "microscope_calculator.db"
UPLOAD_FOLDER = "static/uploads"
ALLOWED_EXTENSIONS = {"png", "jpg", "jpeg", "gif", "bmp", "tiff"}

app.config["UPLOAD_FOLDER"] = UPLOAD_FOLDER
app.config["MAX_CONTENT_LENGTH"] = 16 * 1024 * 1024

os.makedirs(UPLOAD_FOLDER, exist_ok=True)

MICROSCOPES = {
    "Light Microscope (40x)": 40,
    "Light Microscope (100x)": 100,
    "Light Microscope (400x)": 400,
    "Light Microscope (1000x)": 1000,
    "Stereo Microscope (20x)": 20,
    "Electron Microscope - TEM (50000x)": 50000,
    "Electron Microscope - SEM (10000x)": 10000,
    "Scanning Probe Microscope (100000x)": 100000
}

UNITS = {
    "nm": 1_000_000,
    "µm": 1_000,
    "mm": 1,
    "cm": 0.1,
    "m": 0.001
}


def init_database():
    conn = sqlite3.connect(DB_NAME)
    cursor = conn.cursor()
    cursor.execute('''
        CREATE TABLE IF NOT EXISTS calculations (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            username TEXT NOT NULL,
            microscope_type TEXT NOT NULL,
            magnification INTEGER NOT NULL,
            measured_size_mm REAL NOT NULL,
            real_size_mm REAL NOT NULL,
            output_unit TEXT NOT NULL,
            real_size_converted REAL NOT NULL,
            timestamp TEXT NOT NULL,
            image_path TEXT
        )
    ''')
    conn.commit()
    conn.close()


def save_calculation(username, microscope_type, magnification, measured_size_mm,
                     real_size_mm, output_unit, real_size_converted, image_path=None):
    conn = sqlite3.connect(DB_NAME)
    cursor = conn.cursor()
    timestamp = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
    cursor.execute('''
        INSERT INTO calculations 
        (username, microscope_type, magnification, measured_size_mm, real_size_mm,
         output_unit, real_size_converted, timestamp, image_path)
        VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?)
    ''', (username, microscope_type, magnification, measured_size_mm, real_size_mm,
            output_unit, real_size_converted, timestamp, image_path))
    conn.commit()
    record_id = cursor.lastrowid
    conn.close()
    return record_id


def get_all_records():
    conn = sqlite3.connect(DB_NAME)
    conn.row_factory = sqlite3.Row
    cursor = conn.cursor()
    cursor.execute("SELECT * FROM calculations ORDER BY timestamp DESC")
    records = cursor.fetchall()
    conn.close()
    return records


def delete_record(record_id):
    conn = sqlite3.connect(DB_NAME)
    cursor = conn.cursor()
    cursor.execute("DELETE FROM calculations WHERE id = ?", (record_id,))
    deleted = cursor.rowcount > 0
    conn.commit()
    conn.close()
    return deleted


def allowed_file(filename):
    return "." in filename and filename.rsplit(".", 1)[1].lower() in ALLOWED_EXTENSIONS


def calculate_real_size(measured_size_mm, magnification, output_unit):
    real_size_mm = measured_size_mm / magnification
    conversion_factor = UNITS[output_unit]
    real_size_converted = real_size_mm * conversion_factor
    return real_size_mm, real_size_converted, conversion_factor


@app.route("/")
def index():
    return render_template("index.html", microscopes=MICROSCOPES, units=UNITS)


@app.route("/calculate", methods=["POST"])
def calculate():
    username = request.form.get("username", "").strip()
    microscope_type = request.form.get("microscope_type", "").strip()
    measured_size_str = request.form.get("measured_size", "").strip()
    output_unit = request.form.get("output_unit", "").strip()

    errors = []
    if not username:
        errors.append("Username is required.")
    if not microscope_type or microscope_type not in MICROSCOPES:
        errors.append("Please select a valid microscope type.")
    if not measured_size_str:
        errors.append("Measured size is required.")
    else:
        try:
            measured_size = float(measured_size_str)
            if measured_size <= 0:
                errors.append("Measured size must be greater than zero.")
        except ValueError:
            errors.append("Measured size must be a valid number.")
    if not output_unit or output_unit not in UNITS:
        errors.append("Please select a valid output unit.")

    if errors:
        for error in errors:
            flash(error, "danger")
        return redirect(url_for("index"))

    measured_size = float(measured_size_str)
    magnification = MICROSCOPES[microscope_type]

    real_size_mm, real_size_converted, conversion_factor = calculate_real_size(
        measured_size, magnification, output_unit
    )

    image_path = None
    uploaded_file = request.files.get("specimen_image")
    if uploaded_file and uploaded_file.filename:
        if allowed_file(uploaded_file.filename):
            filename = secure_filename(uploaded_file.filename)
            timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
            filename = f"{timestamp}_{filename}"
            file_path = os.path.join(app.config["UPLOAD_FOLDER"], filename)
            uploaded_file.save(file_path)
            image_path = file_path
        else:
            flash("Invalid file type. Allowed: PNG, JPG, JPEG, GIF, BMP, TIFF", "warning")

    record_id = save_calculation(
        username=username,
        microscope_type=microscope_type,
        magnification=magnification,
        measured_size_mm=measured_size,
        real_size_mm=real_size_mm,
        output_unit=output_unit,
        real_size_converted=real_size_converted,
        image_path=image_path
    )

    flash(f"Calculation completed! Record ID: {record_id}", "success")

    result_data = {
        "record_id": record_id,
        "username": username,
        "microscope_type": microscope_type,
        "magnification": magnification,
        "measured_size": measured_size,
        "real_size_mm": real_size_mm,
        "output_unit": output_unit,
        "real_size_converted": real_size_converted,
        "conversion_factor": conversion_factor,
        "image_path": image_path,
        "timestamp": datetime.now().strftime("%Y-%m-%d %H:%M:%S")
    }

    return render_template("index.html",
                         microscopes=MICROSCOPES,
                         units=UNITS,
                         result=result_data,
                         show_result=True)


@app.route("/history")
def history():
    records = get_all_records()
    return render_template("history.html", records=records)


@app.route("/delete/<int:record_id>", methods=["POST"])
def delete(record_id):
    if delete_record(record_id):
        flash(f"Record #{record_id} deleted.", "success")
    else:
        flash(f"Record #{record_id} not found.", "danger")
    return redirect(url_for("history"))


@app.route("/uploads/<filename>")
def uploaded_file(filename):
    return send_from_directory(app.config["UPLOAD_FOLDER"], filename)


@app.context_processor
def inject_now():
    return {"now": datetime.now()}


@app.template_filter("comma")
def comma_filter(value):
    try:
        return "{:,}".format(int(value))
    except (ValueError, TypeError):
        return value


# Initialize database on startup (works with both Flask dev server and Gunicorn)
init_database()

if __name__ == "__main__":
    app.run(debug=True)
