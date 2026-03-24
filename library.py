from flask import Flask, render_template, request, redirect, session
import sqlite3
from datetime import datetime, timedelta

app = Flask(__name__)
app.secret_key = "secret123"  # required for login sessions

def get_db():
    conn = sqlite3.connect("library.db")
    conn.row_factory = sqlite3.Row
    return conn

# Create tables
conn = get_db()
conn.execute("""
CREATE TABLE IF NOT EXISTS users (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    username TEXT,
    password TEXT
)
""")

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

# ---------------- AUTH ---------------- #

@app.route('/login', methods=['GET', 'POST'])
def login():
    if request.method == 'POST':
        username = request.form['username']
        password = request.form['password']

        conn = get_db()
        user = conn.execute(
            "SELECT * FROM users WHERE username=? AND password=?",
            (username, password)
        ).fetchone()
        conn.close()

        if user:
            session['user'] = username
            return redirect('/')
        else:
            return "Invalid credentials"

    return render_template("login.html")


@app.route('/register', methods=['GET', 'POST'])
def register():
    if request.method == 'POST':
        username = request.form['username']
        password = request.form['password']

        conn = get_db()
        conn.execute(
            "INSERT INTO users (username, password) VALUES (?, ?)",
            (username, password)
        )
        conn.commit()
        conn.close()

        return redirect('/login')

    return render_template("register.html")


@app.route('/logout')
def logout():
    session.pop('user', None)
    return redirect('/login')

# ---------------- MAIN ---------------- #

@app.route('/')
def index():
    if 'user' not in session:
        return redirect('/login')

    conn = get_db()
    books = conn.execute("SELECT * FROM books").fetchall()
    conn.close()

    return render_template("index.html", books=books, datetime=datetime)


@app.route('/add', methods=['POST'])
def add():
    if 'user' not in session:
        return redirect('/login')

    title = request.form['title']
    author = request.form['author']
    copies = int(request.form['copies'])

    conn = get_db()
    conn.execute("INSERT INTO books (title, author, copies) VALUES (?, ?, ?)",
                 (title, author, copies))
    conn.commit()
    conn.close()

    return redirect('/')


@app.route('/borrow/<int:id>', methods=['POST'])
def borrow(id):
    if 'user' not in session:
        return redirect('/login')

    borrower = request.form['borrower']
    conn = get_db()

    book = conn.execute("SELECT * FROM books WHERE id=?", (id,)).fetchone()

    if book['copies'] > 0:
        now = datetime.now()
        due = now + timedelta(days=7)

        conn.execute("""
        UPDATE books
        SET copies = copies - 1,
            borrower = ?,
            borrow_date = ?,
            due_date = ?
        WHERE id = ?
        """, (borrower, str(now), str(due), id))

    conn.commit()
    conn.close()
    return redirect('/')


@app.route('/return/<int:id>')
def return_book(id):
    if 'user' not in session:
        return redirect('/login')

    conn = get_db()

    conn.execute("""
    UPDATE books
    SET copies = copies + 1,
        borrower = NULL,
        borrow_date = NULL,
        due_date = NULL
    WHERE id = ?
    """, (id,))

    conn.commit()
    conn.close()
    return redirect('/')


if __name__ == '__main__':
    app.run(debug=True)