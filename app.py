from flask import Flask, render_template, request, redirect, session
import sqlite3

app = Flask(__name__)
app.secret_key = "secret123"


# ---------------- DATABASE ----------------
def get_db():
    return sqlite3.connect("database.db")


# ---------------- LOGIN ----------------
@app.route("/", methods=["GET", "POST"])
def login():
    if request.method == "POST":
        email = request.form["email"]
        password = request.form["password"]

        db = get_db()
        cur = db.cursor()
        cur.execute("SELECT * FROM users WHERE email=? AND password=?", (email, password))
        user = cur.fetchone()
        db.close()

        if user:
            session["user"] = user[1]  # name
            session["email"] = user[2]  # email
            return redirect("/dashboard")

        return "❌ Invalid Login!"

    return render_template("login.html")


# ---------------- SIGNUP ----------------
@app.route("/signup", methods=["GET", "POST"])
def signup():
    if request.method == "POST":
        name = request.form["name"]
        email = request.form["email"]
        password = request.form["password"]

        db = get_db()
        db.execute(
            "INSERT INTO users(name, email, password) VALUES (?,?,?)",
            (name, email, password),
        )
        db.commit()
        db.close()

        return redirect("/")

    return render_template("signup.html")


# ---------------- DASHBOARD ----------------
@app.route("/dashboard")
def dashboard():
    if "user" not in session:
        return redirect("/")

    return render_template(
        "dashboard.html",
        name=session["user"],
        email=session["email"]
    )


# ---------------- TAX CALCULATION ----------------
@app.route("/calculate", methods=["GET", "POST"])
def calculate():
    if "user" not in session:
        return redirect("/")

    tax = None
    if request.method == "POST":
        try:
            income = float(request.form["income"])
            country = request.form["country"]

            tax_rates = {
                "India": 0.10,
                "USA": 0.15,
                "UK": 0.20,
                "Australia": 0.18
            }

            tax = income * tax_rates.get(country, 0.10)

            session["income"] = income
            session["country"] = country
            session["tax"] = tax

            return redirect("/result")

        except ValueError:
            tax = "⚠️ Invalid input! Please enter numeric values."

    return render_template("calculate.html", tax=tax)


# ---------------- RESULT ----------------
@app.route("/result")
def result():
    if "tax" not in session:
        return redirect("/dashboard")

    return render_template(
        "result.html",
        income=session["income"],
        country=session["country"],
        tax=session["tax"]
    )


# ---------------- PAY TAX ----------------
@app.route("/pay_tax")
def pay_tax():
    if "tax" not in session:
        return redirect("/dashboard")

    return render_template(
        "pay_tax.html",
        tax=session["tax"],
        country=session["country"]
    )


# ---------------- CONFIRM PAYMENT ----------------
@app.route("/confirm_payment", methods=["POST"])
def confirm_payment():
    session.pop("income", None)
    session.pop("country", None)
    session.pop("tax", None)

    return redirect("/dashboard")


# ---------------- LOGOUT ----------------
@app.route("/logout")
def logout():
    session.clear()
    return redirect("/")


# ---------------- RUN ----------------
if __name__ == "__main__":
    app.run(debug=True)
