from flask import Blueprint, render_template, request, redirect, session

login_bp = Blueprint('login', __name__)

USERNAME = "admin"
PASSWORD = "1234"

@login_bp.route("/login", methods=["GET", "POST"])
def login():
    if request.method == "POST":
        user = request.form["username"]
        pwd = request.form["password"]

        if user == USERNAME and pwd == PASSWORD:
            session["user"] = user
            return redirect("/")
        else:
            return render_template("login.html", error="Invalid credentials")

    return render_template("login.html")


@login_bp.route("/logout")
def logout():
    session.pop("user", None)
    return redirect("/login")