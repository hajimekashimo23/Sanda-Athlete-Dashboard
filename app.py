from flask import Flask, render_template, redirect, url_for, request, abort, session
from flask_sqlalchemy import SQLAlchemy
from sqlalchemy import func
from flask_login import (
    LoginManager,
    UserMixin,
    login_user,
    login_required,
    logout_user,
    current_user
)
from werkzeug.security import generate_password_hash, check_password_hash
from datetime import datetime

# =========================
# CONFIG & CONSTANTS
# =========================

ACHIEVEMENT_POINTS = {
    "Local": 10,
    "Regional": 25,
    "National": 50,
    "International": 100
}

LANGUAGES = {
    "en": {
        "dashboard": "Dashboard",
        "achievements": "Achievements",
        "leaderboard": "Leaderboard",
        "logout": "Logout",
        "welcome": "Welcome",
        "dashboard_intro": "This is your personal dashboard. From here, you can:",
        "view_achievements": "View your achievements",
        "track_progress": "Track your progress",
        "monthly_leaderboard": "Join monthly leaderboards",
        "practice_tests": "Take practice tests",
        "add_achievement": "Add Achievement",
        "rank": "Rank",
        "points": "Points",
        "no_data": "No data available",
        "add_achievement_title": "Add Achievement",
        "achievement_title": "Title",
        "achievement_description": "Description",
        "achievement_level": "Achievement Level",
        "select_level": "Select level",
        "submit": "Submit",
        "cancel": "Cancel",
        "leaderboard_title": "Monthly Leaderboard",
        "your_rank": "Your Rank",
        "your_points": "Your Points",
        "name": "Name",
        "no_leaderboard_data": "No leaderboard data yet",
        "profile": "Profile",
        "member_since": "Member Since",
        "total_achievements": "Total Achievements",
        "edit_profile": "Edit Profile"



    },
    "id": {
        "dashboard": "Dashboard",
        "achievements": "Prestasi",
        "leaderboard": "Papan Peringkat",
        "logout": "Keluar",
        "welcome": "Selamat Datang",
        "dashboard_intro": "Ini adalah dashboard pribadi kamu. Dari sini, kamu bisa:",
        "view_achievements": "Melihat prestasi",
        "track_progress": "Melacak perkembangan",
        "monthly_leaderboard": "Mengikuti papan peringkat bulanan",
        "practice_tests": "Mengerjakan latihan",
        "add_achievement": "Tambah Prestasi",
        "rank": "Peringkat",
        "points": "Poin",
        "no_data": "Belum ada data",
        "add_achievement_title": "Tambah Prestasi",
        "achievement_title": "Judul",
        "achievement_description": "Deskripsi",
        "achievement_level": "Tingkat Prestasi",
        "select_level": "Pilih tingkat",
        "submit": "Simpan",
        "cancel": "Batal",
        "leaderboard_title": "Papan Peringkat Bulanan",
        "your_rank": "Peringkat Kamu",
        "your_points": "Poin Kamu",
        "name": "Nama",
        "no_leaderboard_data": "Belum ada data peringkat",
        "profile": "Profil",
        "member_since": "Bergabung Sejak",
        "total_achievements": "Total Prestasi",
        "edit_profile": "Edit Profil"



    }
}


# =========================
# APP SETUP
# =========================

app = Flask(__name__)
app.secret_key = "supersecretkey"

app.config["SQLALCHEMY_DATABASE_URI"] = "sqlite:///database.db"
db = SQLAlchemy(app)

login_manager = LoginManager()
login_manager.login_view = "login"
login_manager.init_app(app)

# =========================
# MODELS
# =========================

class User(UserMixin, db.Model):
    id = db.Column(db.Integer, primary_key=True)
    full_name = db.Column(db.String(100))
    username = db.Column(db.String(50), unique=True)
    email = db.Column(db.String(100), unique=True)
    password = db.Column(db.String(200))
    created_at = db.Column(db.DateTime, default=datetime.utcnow)

    achievements = db.relationship("Achievement", backref="user", lazy=True)



class Achievement(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    title = db.Column(db.String(100))
    description = db.Column(db.Text)
    points = db.Column(db.Integer, default=0)
    created_at = db.Column(db.DateTime, default=datetime.utcnow)

    user_id = db.Column(db.Integer, db.ForeignKey("user.id"))

with app.app_context():
    db.create_all()

# =========================
# LANGUAGE SYSTEM (FIXED)
# =========================

@app.route("/set-language/<lang>")
def set_language(lang):
    if lang in LANGUAGES:
        session["lang"] = lang
    return redirect(request.referrer or url_for("dashboard"))

@app.context_processor
def inject_language():
    def t(key):
        lang = session.get("lang", "en")
        return LANGUAGES.get(lang, LANGUAGES["en"]).get(key, key)

    return {
        "t": t,
        "current_lang": session.get("lang", "en")
    }

# =========================
# AUTH
# =========================

@login_manager.user_loader
def load_user(user_id):
    return User.query.get(int(user_id))

@app.route("/")
def home():
    return redirect(url_for("signup"))

@app.route("/signup", methods=["GET", "POST"])
def signup():
    if request.method == "POST":
        hashed_pw = generate_password_hash(request.form["password"])
        user = User(
            full_name=request.form["name"],
            email=request.form["email"],
            password=hashed_pw
        )
        db.session.add(user)
        db.session.commit()
        return redirect(url_for("login"))
    return render_template("signup.html")

@app.route("/login", methods=["GET", "POST"])
def login():
    if request.method == "POST":
        user = User.query.filter_by(email=request.form["email"]).first()
        if user and check_password_hash(user.password, request.form["password"]):
            login_user(user)
            return redirect(url_for("dashboard"))
        return render_template("login.html", error="Invalid email or password")

    return render_template("login.html")

@app.route("/logout")
@login_required
def logout():
    logout_user()
    return redirect(url_for("login"))

# =========================
# PAGES
# =========================

@app.route("/dashboard")
@login_required
def dashboard():
    return render_template("dashboard.html")

@app.route("/achievements")
@login_required
def achievements():
    user_achievements = Achievement.query.filter_by(user_id=current_user.id).all()
    return render_template("achievements.html", achievements=user_achievements)

@app.route("/profile")
@login_required
def profile():
    return render_template("profile.html")


@app.route("/achievements/add", methods=["GET", "POST"])
@login_required
def add_achievement():
    if request.method == "POST":
        title = request.form["title"]
        description = request.form["description"]
        level = request.form["level"]

        points = ACHIEVEMENT_POINTS.get(level, 0)

        new_achievement = Achievement(
            title=title,
            description=description,
            points=points,
            user_id=current_user.id
        )

        db.session.add(new_achievement)
        db.session.commit()
        return redirect(url_for("achievements"))

    return render_template("add_achievement.html")

@app.route("/achievements/edit/<int:id>", methods=["GET", "POST"])
@login_required
def edit_achievement(id):
    achievement = Achievement.query.get_or_404(id)

    if achievement.user_id != current_user.id:
        abort(403)

    if request.method == "POST":
        achievement.title = request.form["title"]
        achievement.description = request.form["description"]
        db.session.commit()
        return redirect(url_for("achievements"))

    return render_template("edit_achievement.html", achievement=achievement)

@app.route("/achievements/delete/<int:id>", methods=["POST"])
@login_required
def delete_achievement(id):
    achievement = Achievement.query.get_or_404(id)

    if achievement.user_id != current_user.id:
        abort(403)

    db.session.delete(achievement)
    db.session.commit()
    return redirect(url_for("achievements"))

@app.route("/leaderboard")
@login_required
def leaderboard():
    current_month = datetime.utcnow().month
    current_year = datetime.utcnow().year

    leaderboard_data = (
        db.session.query(
            User.id,
            User.full_name,
            func.sum(Achievement.points).label("total_points")
        )
        .join(Achievement)
        .filter(
            func.extract("month", Achievement.created_at) == current_month,
            func.extract("year", Achievement.created_at) == current_year
        )
        .group_by(User.id)
        .order_by(func.sum(Achievement.points).desc())
        .all()
    )

    user_rank = None
    user_points = 0

    for index, user in enumerate(leaderboard_data, start=1):
        if user.id == current_user.id:
            user_rank = index
            user_points = user.total_points
            break

    return render_template(
        "leaderboard.html",
        leaderboard=leaderboard_data,
        user_rank=user_rank,
        user_points=user_points,
        current_user=current_user
    )

# =========================
# RUN
# =========================

if __name__ == "__main__":
    app.run()

