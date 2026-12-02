import os
from urllib.parse import quote_plus

from flask import Flask, redirect
from dotenv import load_dotenv

from models import db

from controllers.auth_controller import auth_bp
from controllers.dashboard_controller import dashboard_bp
from controllers.stylist_controller import stylist_bp


load_dotenv()


def create_app():

    app = Flask(__name__)
    app.secret_key = "salon-appointment-secret-key"

    # ======================================
    # DATABASE CONFIGURATION
    # ======================================

    database_url = os.getenv("DATABASE_URL")

    if database_url:

        app.config["SQLALCHEMY_DATABASE_URI"] = database_url

    else:

        db_user = os.getenv("MYSQL_USER", "root")
        db_password = quote_plus(
            os.getenv("MYSQL_PASSWORD", "")
        )
        db_host = os.getenv("MYSQL_HOST", "localhost")
        db_port = os.getenv("MYSQL_PORT", "3306")
        db_name = os.getenv(
            "MYSQL_DATABASE",
            "salon_appointment"
        )

        app.config["SQLALCHEMY_DATABASE_URI"] = (
            f"mysql+pymysql://{db_user}:{db_password}"
            f"@{db_host}:{db_port}/{db_name}"
        )

    app.config["SQLALCHEMY_TRACK_MODIFICATIONS"] = False

    # ======================================
    # INITIALIZE DATABASE
    # ======================================

    db.init_app(app)

    # ======================================
    # REGISTER BLUEPRINTS
    # ======================================

    app.register_blueprint(auth_bp)
    app.register_blueprint(dashboard_bp)
    app.register_blueprint(stylist_bp)

    # ======================================
    # ROOT ROUTE
    # ======================================

    @app.route("/")
    def home():
        return redirect("/login")

    return app


# ======================================
# CREATE APPLICATION
# ======================================

app = create_app()


# ======================================
# RUN APPLICATION
# ======================================

if __name__ == "__main__":
    app.run(
        debug=True,
        port=5001
    )