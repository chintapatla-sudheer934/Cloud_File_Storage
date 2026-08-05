import os
from flask import Flask, render_template, request, redirect, url_for, flash, send_from_directory, session
from flask_sqlalchemy import SQLAlchemy
from werkzeug.security import generate_password_hash, check_password_hash
from werkzeug.utils import secure_filename
from functools import wraps

BASE_DIR = os.path.abspath(os.path.dirname(__file__))
DATABASE_DIR = os.path.join(BASE_DIR, "database")
UPLOAD_FOLDER = os.path.join(BASE_DIR, "uploads")

os.makedirs(DATABASE_DIR, exist_ok=True)
os.makedirs(UPLOAD_FOLDER, exist_ok=True)

app = Flask(__name__)
app.config["SECRET_KEY"] = os.environ.get("SECRET_KEY", "change-this-secret-key")
app.config["SQLALCHEMY_DATABASE_URI"] = "sqlite:///" + os.path.join(DATABASE_DIR, "database.db")
app.config["SQLALCHEMY_TRACK_MODIFICATIONS"] = False
app.config["UPLOAD_FOLDER"] = UPLOAD_FOLDER
app.config["MAX_CONTENT_LENGTH"] = 16 * 1024 * 1024  # 16 MB

db = SQLAlchemy(app)

ALLOWED_EXTENSIONS = {
    "txt", "pdf", "png", "jpg", "jpeg", "gif",
    "doc", "docx", "ppt", "pptx", "xls", "xlsx", "zip"
}

class User(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    name = db.Column(db.String(100), nullable=False)
    email = db.Column(db.String(150), unique=True, nullable=False)
    password = db.Column(db.String(255), nullable=False)
    files = db.relationship("StoredFile", backref="owner", lazy=True, cascade="all, delete-orphan")

class StoredFile(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    original_name = db.Column(db.String(255), nullable=False)
    stored_name = db.Column(db.String(255), unique=True, nullable=False)
    size = db.Column(db.Integer, nullable=False, default=0)
    uploaded_at = db.Column(db.DateTime, server_default=db.func.now())
    user_id = db.Column(db.Integer, db.ForeignKey("user.id"), nullable=False)

def allowed_file(filename):
    return "." in filename and filename.rsplit(".", 1)[1].lower() in ALLOWED_EXTENSIONS

def login_required(view):
    @wraps(view)
    def wrapped(*args, **kwargs):
        if "user_id" not in session:
            flash("Please login first.", "warning")
            return redirect(url_for("login"))
        return view(*args, **kwargs)
    return wrapped

@app.route("/")
def index():
    return render_template("index.html")

@app.route("/register", methods=["GET", "POST"])
def register():
    if "user_id" in session:
        return redirect(url_for("dashboard"))

    if request.method == "POST":
        name = request.form.get("name", "").strip()
        email = request.form.get("email", "").strip().lower()
        password = request.form.get("password", "")

        if not name or not email or not password:
            flash("All fields are required.", "danger")
            return redirect(url_for("register"))

        if len(password) < 6:
            flash("Password must contain at least 6 characters.", "danger")
            return redirect(url_for("register"))

        if User.query.filter_by(email=email).first():
            flash("An account with this email already exists.", "danger")
            return redirect(url_for("register"))

        user = User(
            name=name,
            email=email,
            password=generate_password_hash(password)
        )
        db.session.add(user)
        db.session.commit()
        flash("Registration successful. Please login.", "success")
        return redirect(url_for("login"))

    return render_template("register.html")

@app.route("/login", methods=["GET", "POST"])
def login():
    if "user_id" in session:
        return redirect(url_for("dashboard"))

    if request.method == "POST":
        email = request.form.get("email", "").strip().lower()
        password = request.form.get("password", "")
        user = User.query.filter_by(email=email).first()

        if user and check_password_hash(user.password, password):
            session["user_id"] = user.id
            session["user_name"] = user.name
            flash("Login successful.", "success")
            return redirect(url_for("dashboard"))

        flash("Invalid email or password.", "danger")

    return render_template("login.html")

@app.route("/dashboard")
@login_required
def dashboard():
    files = StoredFile.query.filter_by(user_id=session["user_id"]).order_by(
        StoredFile.uploaded_at.desc()
    ).all()
    total_size = sum(file.size for file in files)
    return render_template(
        "dashboard.html",
        files=files,
        total_files=len(files),
        total_size=total_size
    )

@app.route("/upload", methods=["GET", "POST"])
@login_required
def upload():
    if request.method == "POST":
        if "file" not in request.files:
            flash("Please choose a file.", "danger")
            return redirect(url_for("upload"))

        file = request.files["file"]

        if file.filename == "":
            flash("Please choose a file.", "danger")
            return redirect(url_for("upload"))

        if not allowed_file(file.filename):
            flash("This file type is not allowed.", "danger")
            return redirect(url_for("upload"))

        original_name = secure_filename(file.filename)
        extension = original_name.rsplit(".", 1)[1].lower()
        import uuid
        stored_name = f"{uuid.uuid4().hex}.{extension}"
        path = os.path.join(app.config["UPLOAD_FOLDER"], stored_name)
        file.save(path)

        record = StoredFile(
            original_name=original_name,
            stored_name=stored_name,
            size=os.path.getsize(path),
            user_id=session["user_id"]
        )
        db.session.add(record)
        db.session.commit()

        flash("File uploaded successfully.", "success")
        return redirect(url_for("dashboard"))

    return render_template("upload.html")

@app.route("/download/<int:file_id>")
@login_required
def download(file_id):
    record = StoredFile.query.filter_by(
        id=file_id, user_id=session["user_id"]
    ).first_or_404()

    return send_from_directory(
        app.config["UPLOAD_FOLDER"],
        record.stored_name,
        as_attachment=True,
        download_name=record.original_name
    )

@app.route("/delete/<int:file_id>", methods=["POST"])
@login_required
def delete_file(file_id):
    record = StoredFile.query.filter_by(
        id=file_id, user_id=session["user_id"]
    ).first_or_404()

    path = os.path.join(app.config["UPLOAD_FOLDER"], record.stored_name)
    if os.path.exists(path):
        os.remove(path)

    db.session.delete(record)
    db.session.commit()
    flash("File deleted successfully.", "success")
    return redirect(url_for("dashboard"))

@app.route("/logout")
def logout():
    session.clear()
    flash("You have been logged out.", "success")
    return redirect(url_for("index"))

@app.errorhandler(413)
def file_too_large(error):
    flash("File is too large. Maximum size is 16 MB.", "danger")
    return redirect(url_for("upload"))

if __name__ == "__main__":
    with app.app_context():
        db.create_all()
    app.run(debug=True)
