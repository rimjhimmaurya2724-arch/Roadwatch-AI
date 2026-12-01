
from flask import Flask, render_template, request, redirect, url_for
import sqlite3

# Import AI models
from ai_model import predict_category, predict_priority
from duplicate_detector import check_duplicate

app = Flask(__name__)


# 1. Database connection
def get_db_connection():
    conn = sqlite3.connect("database.db")
    conn.row_factory = sqlite3.Row
    return conn


# 2. Create database table
def create_table():

    conn = get_db_connection()

    conn.execute("""
        CREATE TABLE IF NOT EXISTS complaints (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            title TEXT NOT NULL,
            category TEXT NOT NULL,
            location TEXT NOT NULL,
            description TEXT NOT NULL,
            latitude REAL,
            longitude REAL,
            status TEXT DEFAULT 'Pending',
            created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
        )
    """)

    columns = [
        row["name"]
        for row in conn.execute(
            "PRAGMA table_info(complaints)"
        ).fetchall()
    ]

    if "latitude" not in columns:
        conn.execute(
            "ALTER TABLE complaints ADD COLUMN latitude REAL"
        )

    if "longitude" not in columns:
        conn.execute(
            "ALTER TABLE complaints ADD COLUMN longitude REAL"
        )

    if "priority" not in columns:
        conn.execute(
            "ALTER TABLE complaints ADD COLUMN priority TEXT DEFAULT 'Medium'"
        )

    conn.commit()
    conn.close()


# 3. Homepage
@app.route("/")
def home():
    return render_template("index.html")


# 4. Submit complaint with all AI features
@app.route("/submit", methods=["GET", "POST"])
def submit():

    if request.method == "POST":

        title = request.form.get("title", "").strip()
        location = request.form.get("location", "").strip()
        description = request.form.get("description", "").strip()

        latitude = request.form.get("latitude")
        longitude = request.form.get("longitude")

        # Validate form
        if not title or not location or not description:
            return "Please fill all complaint details.", 400

        if not latitude or not longitude:
            return "Please select a location on the map.", 400

        try:
            latitude = float(latitude)
            longitude = float(longitude)
        except ValueError:
            return "Invalid location coordinates.", 400

        # AI 1: Category prediction
        category = predict_category(description)

        # AI 2: Priority prediction
        priority = predict_priority(description)

        # AI 3: Duplicate detection
        duplicate_info = check_duplicate(
            description,
            location
        )

        print("AI Predicted Category:", category)
        print("AI Predicted Priority:", priority)

        if duplicate_info:
            print("Possible Duplicate Found!")
            print(
                "Existing Complaint ID:",
                duplicate_info["complaint_id"]
            )
            print(
                "Similarity:",
                duplicate_info["similarity"],
                "%"
            )
        else:
            print("No Similar Complaint Found")

        # Save complaint in database
        conn = get_db_connection()

        conn.execute("""
            INSERT INTO complaints
            (title, category, location, description,
             latitude, longitude, priority)
            VALUES (?, ?, ?, ?, ?, ?, ?)
        """, (
            title,
            category,
            location,
            description,
            latitude,
            longitude,
            priority
        ))

        conn.commit()
        conn.close()

        # Send duplicate information to submit page
        if duplicate_info:
            return redirect(url_for(
                "submit",
                success=1,
                duplicate_id=duplicate_info["complaint_id"],
                similarity=duplicate_info["similarity"]
            ))

        return redirect(url_for("submit", success=1))

    success = request.args.get("success")
    duplicate_id = request.args.get("duplicate_id")
    similarity = request.args.get("similarity")

    return render_template(
        "submit.html",
        success=success,
        duplicate_id=duplicate_id,
        similarity=similarity
    )


# 5. Admin dashboard
@app.route("/admin")
def admin():

    conn = get_db_connection()

    complaints = conn.execute(
        "SELECT * FROM complaints ORDER BY id DESC"
    ).fetchall()

    total = conn.execute(
        "SELECT COUNT(*) FROM complaints"
    ).fetchone()[0]

    pending = conn.execute(
        "SELECT COUNT(*) FROM complaints WHERE status='Pending'"
    ).fetchone()[0]

    progress = conn.execute(
        "SELECT COUNT(*) FROM complaints WHERE status='In Progress'"
    ).fetchone()[0]

    resolved = conn.execute(
        "SELECT COUNT(*) FROM complaints WHERE status='Resolved'"
    ).fetchone()[0]

    # Priority analytics
    high_priority = conn.execute(
        "SELECT COUNT(*) FROM complaints WHERE priority='High'"
    ).fetchone()[0]

    medium_priority = conn.execute(
        "SELECT COUNT(*) FROM complaints WHERE priority='Medium'"
    ).fetchone()[0]

    low_priority = conn.execute(
        "SELECT COUNT(*) FROM complaints WHERE priority='Low'"
    ).fetchone()[0]

    # Map data
    map_complaints = [
        dict(row) for row in conn.execute("""
            SELECT id, title, category, location,
                   latitude, longitude, status, priority
            FROM complaints
            WHERE latitude IS NOT NULL
            AND longitude IS NOT NULL
        """).fetchall()
    ]

    conn.close()

    return render_template(
        "admin.html",
        complaints=complaints,
        total=total,
        pending=pending,
        progress=progress,
        resolved=resolved,
        high_priority=high_priority,
        medium_priority=medium_priority,
        low_priority=low_priority,
        map_complaints=map_complaints
    )


# 6. Update complaint status
@app.route("/update/<int:id>", methods=["POST"])
def update(id):

    status = request.form.get("status")

    if status not in ["Pending", "In Progress", "Resolved"]:
        return "Invalid status", 400

    conn = get_db_connection()

    conn.execute(
        "UPDATE complaints SET status=? WHERE id=?",
        (status, id)
    )

    conn.commit()
    conn.close()

    return redirect(url_for("admin"))


# 7. Run application
if __name__ == "__main__":

    create_table()

    app.run(debug=True)

