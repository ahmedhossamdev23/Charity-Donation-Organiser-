
import os
import sqlite3
from datetime import date

from flask import (
    Flask,
    render_template,
    request,
    redirect,
    url_for,
    flash,
    abort,
    current_app,
    g,
)

BASE_DIR = os.path.dirname(os.path.abspath(__file__))


# =========================
# DATABASE FUNCTIONS
# =========================

def get_db():
    if "db" not in g:
        db_path = current_app.config["DATABASE"]
        os.makedirs(os.path.dirname(db_path) or ".", exist_ok=True)

        g.db = sqlite3.connect(db_path)
        g.db.row_factory = sqlite3.Row
        g.db.execute("PRAGMA foreign_keys = ON")

    return g.db


def init_db():
    db = get_db()

    db.executescript("""
        CREATE TABLE IF NOT EXISTS drives (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            title TEXT NOT NULL,
            category TEXT NOT NULL,
            description TEXT NOT NULL,
            location TEXT NOT NULL,
            end_date TEXT NOT NULL,
            status TEXT NOT NULL DEFAULT 'Active'
        );

        CREATE TABLE IF NOT EXISTS items (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            drive_id INTEGER NOT NULL REFERENCES drives(id) ON DELETE CASCADE,
            name TEXT NOT NULL,
            target INTEGER NOT NULL CHECK(target > 0),
            emoji TEXT NOT NULL DEFAULT '📦'
        );

        CREATE TABLE IF NOT EXISTS pledges (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            drive_id INTEGER NOT NULL REFERENCES drives(id) ON DELETE CASCADE,
            item_id INTEGER NOT NULL REFERENCES items(id) ON DELETE CASCADE,
            donor TEXT NOT NULL,
            quantity INTEGER NOT NULL CHECK(quantity > 0),
            collection TEXT NOT NULL,
            status TEXT NOT NULL DEFAULT 'Pending',
            created_at TEXT NOT NULL
        );
    """)

    db.commit()


def seed_data():
    db = get_db()

    if db.execute("SELECT COUNT(*) FROM drives").fetchone()[0]:
        return

    drives = [
        (
            "Warmth for Winter",
            "Clothing",
            "Help families stay warm with clean coats, scarves and blankets.",
            "Community Centre, Downtown",
            "2027-01-20",
        ),
        (
            "School Ready Kits",
            "Education",
            "Prepare students for the new term with stationery and school bags.",
            "Hope School Hall",
            "2027-02-05",
        ),
        (
            "Pantry Essentials",
            "Food",
            "Collect non-perishable pantry essentials for local households.",
            "Neighbourhood Hub",
            "2027-01-12",
        ),
    ]

    for title, category, description, location, end_date in drives:
        cur = db.execute(
            """
            INSERT INTO drives
            (title, category, description, location, end_date)
            VALUES (?, ?, ?, ?, ?)
            """,
            (title, category, description, location, end_date),
        )

        drive_id = cur.lastrowid

        items = {
            "Warmth for Winter": [
                ("Winter coats", 40, "🧥"),
                ("Warm blankets", 30, "🛏️"),
                ("Scarves", 50, "🧣"),
            ],
            "School Ready Kits": [
                ("School bags", 25, "🎒"),
                ("Notebook sets", 60, "📚"),
                ("Pencil cases", 30, "✏️"),
            ],
            "Pantry Essentials": [
                ("Rice packs", 80, "🍚"),
                ("Canned food", 100, "🥫"),
            ],
        }[title]

        item_ids = {}

        for name, target, emoji in items:
            item_cur = db.execute(
                """
                INSERT INTO items (drive_id, name, target, emoji)
                VALUES (?, ?, ?, ?)
                """,
                (drive_id, name, target, emoji),
            )

            item_ids[name] = item_cur.lastrowid

        if title == "Warmth for Winter":
            db.execute(
                """
                INSERT INTO pledges
                (drive_id, item_id, donor, quantity, collection, status, created_at)
                VALUES (?, ?, ?, ?, ?, ?, ?)
                """,
                (
                    drive_id,
                    item_ids["Winter coats"],
                    "Alex Morgan",
                    5,
                    location,
                    "Received",
                    "2026-12-01",
                ),
            )

            db.execute(
                """
                INSERT INTO pledges
                (drive_id, item_id, donor, quantity, collection, status, created_at)
                VALUES (?, ?, ?, ?, ?, ?, ?)
                """,
                (
                    drive_id,
                    item_ids["Warm blankets"],
                    "Sam Taylor",
                    3,
                    location,
                    "Received",
                    "2026-12-02",
                ),
            )

    db.commit()


def item_totals(db, item_id):
    row = db.execute(
        """
        SELECT
            COALESCE(
                SUM(CASE WHEN status != 'Cancelled' THEN quantity ELSE 0 END),
                0
            ) AS pledged,

            COALESCE(
                SUM(CASE WHEN status = 'Received' THEN quantity ELSE 0 END),
                0
            ) AS received

        FROM pledges
        WHERE item_id = ?
        """,
        (item_id,),
    ).fetchone()

    return {
        "pledged": row["pledged"],
        "received": row["received"],
    }


def get_drive(db, drive_id):
    drive = db.execute(
        "SELECT * FROM drives WHERE id = ?",
        (drive_id,),
    ).fetchone()

    if drive is None:
        abort(404)

    items = db.execute(
        "SELECT * FROM items WHERE drive_id = ? ORDER BY id",
        (drive_id,),
    ).fetchall()

    item_list = []

    target_total = 0
    received_total = 0
    pledged_total = 0

    for item in items:
        totals = item_totals(db, item["id"])

        remaining = max(0, item["target"] - totals["pledged"])

        item_list.append({
            **dict(item),
            **totals,
            "remaining": remaining,
        })

        target_total += item["target"]
        received_total += totals["received"]
        pledged_total += totals["pledged"]

    progress = (
        round(received_total / target_total * 100)
        if target_total
        else 0
    )

    return {
        **dict(drive),
        "items": item_list,
        "target_total": target_total,
        "received_total": received_total,
        "pledged_total": pledged_total,
        "progress": min(100, progress),
    }


# =========================
# FLASK APPLICATION
# =========================

def create_app(test_config=None):
    app = Flask(__name__)

    app.config.update(
        SECRET_KEY="kindred-local-demo-key",
        DATABASE=os.path.join(
            BASE_DIR,
            "instance",
            "kindred.sqlite",
        ),
    )

    if test_config:
        app.config.update(test_config)

    @app.teardown_appcontext
    def close_db(exception=None):
        db = g.pop("db", None)

        if db is not None:
            db.close()

    with app.app_context():
        init_db()

        if app.config.get("SEED_DATA", True):
            seed_data()

    @app.context_processor
    def inject_globals():
        return {
            "current_year": date.today().year
        }

    # =========================
    # DASHBOARD
    # =========================

    @app.get("/")
    def dashboard():
        db = get_db()

        drives = [
            get_drive(db, row["id"])
            for row in db.execute(
                "SELECT id FROM drives ORDER BY id DESC"
            ).fetchall()
        ]

        active_count = sum(
            1 for d in drives if d["status"] == "Active"
        )

        pledge_count = db.execute(
            """
            SELECT COALESCE(SUM(quantity), 0)
            FROM pledges
            WHERE status != 'Cancelled'
            """
        ).fetchone()[0]

        received_count = db.execute(
            """
            SELECT COALESCE(SUM(quantity), 0)
            FROM pledges
            WHERE status = 'Received'
            """
        ).fetchone()[0]

        target_count = sum(
            d["target_total"] for d in drives
        )

        recent = db.execute(
            """
            SELECT
                p.*,
                d.title AS drive_title,
                i.name AS item_name
            FROM pledges p
            JOIN drives d ON d.id = p.drive_id
            JOIN items i ON i.id = p.item_id
            ORDER BY p.id DESC
            LIMIT 5
            """
        ).fetchall()

        return render_template(
            "dashboard.html",
            drives=drives[:3],
            active_count=active_count,
            pledge_count=pledge_count,
            received_count=received_count,
            target_count=target_count,
            recent=recent,
        )

    # =========================
    # DONATION DRIVES
    # =========================

    @app.get("/drives")
    def drives():
        db = get_db()

        search = request.args.get("q", "").strip()
        category = request.args.get("category", "All")

        rows = db.execute(
            "SELECT id FROM drives ORDER BY id DESC"
        ).fetchall()

        results = [
            get_drive(db, row["id"])
            for row in rows
        ]

        if search:
            results = [
                d for d in results
                if search.lower() in (
                    d["title"] + " " +
                    d["location"] + " " +
                    d["description"]
                ).lower()
            ]

        if category != "All":
            results = [
                d for d in results
                if d["category"] == category
            ]

        return render_template(
            "drives.html",
            drives=results,
            search=search,
            category=category,
        )

    # =========================
    # CREATE DONATION DRIVE
    # =========================

    @app.route("/drives/new", methods=["GET", "POST"])
    def create_drive():
        if request.method == "POST":
            title = request.form.get("title", "").strip()
            category = request.form.get("category", "Other").strip()
            description = request.form.get("description", "").strip()
            location = request.form.get("location", "").strip()
            end_date = request.form.get("end_date", "").strip()

            names = request.form.getlist("item_name[]")
            targets = request.form.getlist("item_target[]")

            valid_items = []

            try:
                for name, target in zip(names, targets):
                    name = name.strip()

                    if name:
                        quantity = int(target)

                        if quantity < 1:
                            raise ValueError

                        valid_items.append((name, quantity))

            except ValueError:
                flash(
                    "Each item needs a positive whole-number target.",
                    "error",
                )

                return render_template("create_drive.html")

            if not all([
                title,
                description,
                location,
                end_date,
            ]) or not valid_items:

                flash(
                    "Complete all required fields and add at least one requested item.",
                    "error",
                )

                return render_template("create_drive.html")

            db = get_db()

            cur = db.execute(
                """
                INSERT INTO drives
                (title, category, description, location, end_date)
                VALUES (?, ?, ?, ?, ?)
                """,
                (
                    title,
                    category,
                    description,
                    location,
                    end_date,
                ),
            )

            for name, target in valid_items:
                db.execute(
                    """
                    INSERT INTO items (drive_id, name, target)
                    VALUES (?, ?, ?)
                    """,
                    (cur.lastrowid, name, target),
                )

            db.commit()

            flash(
                "Your donation drive has been created.",
                "success",
            )

            return redirect(
                url_for(
                    "drive_detail",
                    drive_id=cur.lastrowid,
                )
            )

        return render_template("create_drive.html")

    # =========================
    # DRIVE DETAILS
    # =========================

    @app.get("/drives/<int:drive_id>")
    def drive_detail(drive_id):
        db = get_db()

        drive = get_drive(db, drive_id)

        return render_template(
            "drive_detail.html",
            drive=drive,
        )

    # =========================
    # MAKE A PLEDGE
    # =========================

    @app.post("/drives/<int:drive_id>/pledge")
    def pledge(drive_id):
        db = get_db()

        drive = db.execute(
            "SELECT * FROM drives WHERE id = ?",
            (drive_id,),
        ).fetchone()

        if drive is None:
            abort(404)

        donor = request.form.get("donor", "").strip()
        item_id = request.form.get("item_id", type=int)
        quantity = request.form.get("quantity", type=int)

        item = db.execute(
            """
            SELECT * FROM items
            WHERE id = ? AND drive_id = ?
            """,
            (item_id, drive_id),
        ).fetchone()

        if (
            drive["status"] != "Active"
            or not donor
            or not item
            or not quantity
            or quantity < 1
        ):
            flash(
                "Please enter a valid name, item and positive quantity.",
                "error",
            )

            return redirect(
                url_for("drive_detail", drive_id=drive_id)
            )

        totals = item_totals(db, item_id)

        remaining = item["target"] - totals["pledged"]

        if quantity > remaining:
            flash(
                f"Only {max(0, remaining)} more can be pledged for this item.",
                "error",
            )

            return redirect(
                url_for("drive_detail", drive_id=drive_id)
            )

        db.execute(
            """
            INSERT INTO pledges
            (drive_id, item_id, donor, quantity, collection, status, created_at)
            VALUES (?, ?, ?, ?, ?, 'Pending', ?)
            """,
            (
                drive_id,
                item_id,
                donor,
                quantity,
                drive["location"],
                date.today().isoformat(),
            ),
        )

        db.commit()

        flash(
            "Thank you! Your pledge has been recorded.",
            "success",
        )

        return redirect(url_for("pledges"))

    # =========================
    # PLEDGES
    # =========================

    @app.get("/pledges")
    def pledges():
        status = request.args.get("status", "All")

        db = get_db()

        query = """
            SELECT
                p.*,
                d.title AS drive_title,
                i.name AS item_name
            FROM pledges p
            JOIN drives d ON d.id = p.drive_id
            JOIN items i ON i.id = p.item_id
        """

        params = ()

        if status in ("Pending", "Received", "Cancelled"):
            query += " WHERE p.status = ?"
            params = (status,)

        query += " ORDER BY p.id DESC"

        rows = db.execute(query, params).fetchall()

        return render_template(
            "pledges.html",
            pledges=rows,
            status=status,
        )

    # =========================
    # VOLUNTEER DESK
    # =========================

    @app.get("/volunteer")
    def volunteer():
        db = get_db()

        rows = db.execute(
            """
            SELECT
                p.*,
                d.title AS drive_title,
                i.name AS item_name
            FROM pledges p
            JOIN drives d ON d.id = p.drive_id
            JOIN items i ON i.id = p.item_id
            WHERE p.status = 'Pending'
            ORDER BY p.id
            """
        ).fetchall()

        return render_template(
            "volunteer.html",
            pledges=rows,
        )

    # =========================
    # CONFIRM PLEDGE
    # =========================

    @app.post("/pledges/<int:pledge_id>/confirm")
    def confirm_pledge(pledge_id):
        db = get_db()

        result = db.execute(
            """
            UPDATE pledges
            SET status = 'Received'
            WHERE id = ? AND status = 'Pending'
            """,
            (pledge_id,),
        )

        db.commit()

        if result.rowcount == 0:
            flash(
                "That pending pledge could not be found.",
                "error",
            )
        else:
            flash(
                "Pledge confirmed as received.",
                "success",
            )

        return redirect(url_for("volunteer"))

    # =========================
    # CANCEL PLEDGE
    # =========================

    @app.post("/pledges/<int:pledge_id>/cancel")
    def cancel_pledge(pledge_id):
        db = get_db()

        result = db.execute(
            """
            UPDATE pledges
            SET status = 'Cancelled'
            WHERE id = ? AND status = 'Pending'
            """,
            (pledge_id,),
        )

        db.commit()

        flash(
            "Pledge cancelled."
            if result.rowcount
            else "That pending pledge could not be found.",
            "success"
            if result.rowcount
            else "error",
        )

        return redirect(url_for("pledges"))

    # =========================
    # RESET DEMO DATA
    # =========================

    @app.post("/demo/reset")
    def reset_demo():
        db = get_db()

        db.execute("DELETE FROM pledges")
        db.execute("DELETE FROM items")
        db.execute("DELETE FROM drives")

        db.commit()

        seed_data()

        flash(
            "Sample data has been reset.",
            "success",
        )

        return redirect(url_for("dashboard"))

    return app


# =========================
# APPLICATION ENTRY POINT
# =========================

app = create_app()

if __name__ == "__main__":
    app.run(debug=True)
