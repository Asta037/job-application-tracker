from models import db, Job, User
from flask import Flask, render_template, request, redirect
from datetime import datetime
from sqlalchemy import or_ 
from flask import flash, url_for
from flask_login import LoginManager, login_user, current_user, login_required, logout_user
from werkzeug.security import generate_password_hash, check_password_hash

app = Flask(__name__)
login_manager = LoginManager()
app.config["SECRET_KEY"] = "job-tracker-v1-demo-key"
app.config["SQLALCHEMY_DATABASE_URI"] = "sqlite:///jobs.db"

db.init_app(app)
login_manager.init_app(app)
login_manager.login_view = "login"

@login_manager.user_loader
def load_user(user_id):
    return User.query.get(int(user_id))

with app.app_context():
    db.create_all()


@app.route("/register", methods = ["GET", "POST"])
def register():

    if current_user.is_authenticated:
        return redirect(url_for("home"))

    if request.method == "POST":

        username = request.form.get("username")
        email = request.form.get("email")
        password = request.form.get("password")

        existing_user = User.query.filter(User.email == email).first()

        if existing_user:
            flash("An account with this email already exists", "warning")
            return redirect("/register")

        hashed_password = generate_password_hash(password)

        new_user = User(username = username , email = email, password_hash = hashed_password)

        db.session.add(new_user)
        db.session.commit()

        flash("Account created successfully!", "success")

        return redirect(url_for("login"))

    return render_template("register.html")


@app.route("/login", methods = ["GET", "POST"])
def login():

    if current_user.is_authenticated:
        return redirect(url_for("home"))

    if request.method == "POST":
        email = request.form.get("email")
        password = request.form.get("password")

        user = User.query.filter(User.email == email).first()

        if user and check_password_hash(user.password_hash, password):
            login_user(user)
            flash("Welcome back!", "success")
            return redirect(url_for("home"))
        
        flash("Invalid email or password", "danger")

    return render_template("login.html")

@app.route("/logout")
@login_required
def logout():

    logout_user()
    flash("Logged out successfully", "info")

    return redirect(url_for("login"))


@app.route("/")
@login_required
def home():

    query = Job.query.filter_by(user_id = current_user.id)


    search = request.args.get("search")
    status = request.args.get("status")
    sort = request.args.get("sort")

    if search:
        query = query.filter(
            or_(
                Job.company.ilike(f"%{search}%"), 
                Job.role.ilike(f"%{search}%")
            )
        )

    if status:
        query = query.filter(Job.status == status)

    if sort == "company_asc":
        query = query.order_by(Job.company)
    elif sort == "company_desc":
        query = query.order_by(Job.company.desc())
    elif sort == "newest":
        query = query.order_by(Job.applied_date.desc())
    elif sort == "oldest":
        query = query.order_by(Job.applied_date)

    
    jobs = query.all()

    total_jobs = query.count()
    applied_jobs = query.filter(Job.status == "Applied").count()
    interview_jobs = query.filter(Job.status == "Interview").count()
    offer_jobs = query.filter(Job.status == "Offer").count()
    rejected_jobs = query.filter(Job.status == "Rejected").count()
    online_assessment_jobs = query.filter(Job.status == "Online Assessment").count()


    return render_template("home.html", jobs=jobs, search = search, status = status, 
                           sort = sort, total_jobs = total_jobs, 
                           applied_jobs = applied_jobs, interview_jobs = interview_jobs,
                            offer_jobs = offer_jobs, rejected_jobs = rejected_jobs,
                            online_assessment_jobs = online_assessment_jobs)

@app.route("/add-job", methods = ["GET", "POST"])
@login_required
def add_job():

    if request.method == "POST":
        # print("User clicked save job")
        company = request.form["company"]
        role = request.form["role"]
        applied_date = datetime.strptime(request.form["applied_date"], "%Y-%m-%d").date()
        status = request.form["status"]

        
        job = Job(company = company, role = role, applied_date = applied_date, status = status, user = current_user)
        db.session.add(job)
        db.session.commit()

        flash("Job added successfully!", "success")

        return redirect("/")
    
    return render_template("addJob.html")

@app.route("/delete-job/<int:id>", methods = ["POST"])
@login_required
def delete_job(id):
    
    job = Job.query.filter_by(id = id, 
                              user_id = current_user.id
                              ).first_or_404()
     
    db.session.delete(job)
    db.session.commit()

    flash("Job deleted successfully!", "danger")
    return redirect(url_for("home"))

@app.route("/edit-job/<int:id>", methods = ["GET", "POST"])
@login_required
def edit_job(id):
    
    job = Job.query.filter_by(id = id, 
                              user_id = current_user.id
                              ).first_or_404()

    if request.method == "POST":
        company = request.form["company"]
        role = request.form['role']
        applied_date = datetime.strptime(request.form["applied_date"],"%Y-%m-%d").date()
        status = request.form["status"]

        job.company = company
        job.role = role
        job.applied_date = applied_date
        job.status = status

        db.session.commit()

        flash("Job updated successfully!", "info")
        return redirect(url_for("home"))


    return render_template("editJob.html", job = job)


@app.after_request
def add_cache_control_headers(response):
    if current_user.is_authenticated:
        response.headers["Cache-Control"] = "no-cache, no-store, must-revalidate"
        response.headers["Pragma"] = "no-cache"
        response.headers["Expires"] = "0"

    return response

if __name__ == "__main__":
    app.run(debug = True)
