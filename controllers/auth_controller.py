#Controllers: Handles incoming requests from users and decides what action should happen.
#Authentication: The process of checking whether a user is registered and whether their login credentials are correct.
#auth_controller.py manages customer registration, user login, and logout
from flask import Blueprint, flash, redirect, render_template, request, session, url_for
from models.user_model import authenticate_user , create_customer, get_user_by_email

auth_bp = Blueprint("auth", __name__)


@auth_bp.route("/register", methods=["GET", "POST"]) #GET is used to display the registration page.POST is used to submit registration details.
def register():
    if request.method == "POST":
        name = request.form.get("name", "").strip() # "" provides an empty default value..strip() removes extra spaces from the beginning and end.
        email = request.form.get("email", "").strip()
        password = request.form.get("password", "").strip()
        phone_number = request.form.get("phone_number", "").strip()

        if not name or not email or not password or not phone_number:
            flash("All fields are required.", "error")
            return render_template("register.html")

        if "@" not in email or "." not in email.split("@")[-1]:
            flash("Please enter a valid email address.", "error")
            return render_template("register.html")

        if get_user_by_email(email):
            flash("Email already registered.", "error")
            return render_template("register.html")

        create_customer(name, email, password, phone_number)
        flash("Registration successful. Please <strong>login</strong> to continue.", "success") #flash:displays an error or success message
        return render_template("register.html")

    return render_template("register.html")


@auth_bp.route("/login", methods=["GET", "POST"])
def login():
    if request.method == "POST":
        email = request.form.get("email", "").strip()
        password = request.form.get("password", "").strip()

        if not email or not password:
            flash("Email and password are required.", "error")
            return render_template("login.html", email=email)

        user = authenticate_user(email, password) #Calls the authenticate_user() function from user_model.py
        if not user: #Checks whether authentication failed.
            flash("Invalid email or password.", "error")
            return render_template("login.html", email=email)

        session["user_id"] = user["id"] #session:It helps application remember which user is logged in while navigating between pages.
        session["user_name"] = user["name"]
        session["role"] = user["role"]

        if user["role"] == "Stylist":
            return redirect(url_for("dashboard.stylist_dashboard"))
        if user["role"] == "Customer":
            return redirect(url_for("dashboard.customer_dashboard"))

        flash("Invalid email or password.", "error")
        return render_template("login.html", email=email)

    return render_template("login.html")


@auth_bp.route("/logout", methods=["GET"])
def logout():
    session.clear()
    session.modified = True
    return redirect(url_for("auth.login"))