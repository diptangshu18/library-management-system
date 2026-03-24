from flask import Flask, render_template, request, redirect, session
import sqlite3
from datetime import datetime, timedelta
from login import login_bp

app = Flask(__name__)
app.secret_key = "secret123"

# Register login blueprint
app.register_blueprint(login_bp)

# ---------------- DATABASE ---------------- #
def get_db():
    conn = sqlite3.connect("library.db")
    conn.row_factory = sqlite3.Row
    return conn

# Create table if not exists
conn = get_db()
conn.execute("""
CREATE TABLE IF NOT EXISTS books (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    title TEXT,
    author TEXT,
    copies INTEGER,
    borrower TEXT,
    borrow_date TEXT,
    due_date TEXT
)
""")
conn.commit()
conn.close()

# ---------------- HOME ---------------- #
@app.route("/")
def index():
    if "user" not in session:
        return redirect("/login")

    conn = get_db()
    books = conn.execute("SELECT * FROM books").fetchall()
    conn.close()

    return render_template("index.html", books=books)

# ---------------- ADD ---------------- #
@app.route("/add", methods=["POST"])
def add():
    title = request.form["title"]
    author = request.form["author"]
    copies = int(request.form["copies"])

    conn = get_db()
    conn.execute("INSERT INTO books (title, author, copies) VALUES (?, ?, ?)",
                 (title, author, copies))
    conn.commit()
    conn.close()

    return redirect("/")

# ---------------- BORROW ---------------- #
@app.route("/borrow/<int:id>", methods=["POST"])
def borrow(id):
    borrower = request.form["borrower"]

    conn = get_db()
    book = conn.execute("SELECT * FROM books WHERE id=?", (id,)).fetchone()

    if book["copies"] > 0:
        borrow_date = datetime.now()
        due_date = borrow_date + timedelta(days=7)

        conn.execute("""
        UPDATE books SET
            copies = copies - 1,
            borrower = ?,
            borrow_date = ?,
            due_date = ?
        WHERE id = ?
        """, (borrower, str(borrow_date), str(due_date), id))

        conn.commit()

    conn.close()
    return redirect("/")

# ---------------- RETURN ---------------- #
@app.route("/return/<int:id>", methods=["POST"])
def return_book(id):
    conn = get_db()

    conn.execute("""
    UPDATE books SET
        copies = copies + 1,
        borrower = NULL,
        borrow_date = NULL,
        due_date = NULL
    WHERE id = ?
    """, (id,))

    conn.commit()
    conn.close()

    return redirect("/")
    
if __name__ == "__main__":
    app.run(debug=True)