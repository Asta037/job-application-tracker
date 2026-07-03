from models import db, Job
from flask import Flask, render_template, request, redirect
from datetime import datetime
from sqlalchemy import or_ 
from flask import flash

app = Flask(__name__)
app.config["SECRET_KEY"] = "job-tracker-v1-demo-key"
app.config["SQLALCHEMY_DATABASE_URI"] = "sqlite:///jobs.db"

db.init_app(app)

with app.app_context():
    db.create_all()


@app.route("/")
def home():

    query = Job.query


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

    # applied_jobs = Job.query.filter(Job.status == "Applied").count()
    # interview_jobs = Job.query.filter(Job.status == "Interview").count()
    # offer_jobs = Job.query.filter(Job.status == "Offer").count()
    # rejected_jobs = Job.query.filter(Job.status == "Rejected").count()
    # online_assessment_jobs = Job.query.filter(Job.status == "Online Assessment").count()

    


    return render_template("home.html", jobs=jobs, search = search, status = status, 
                           sort = sort, total_jobs = total_jobs, 
                           applied_jobs = applied_jobs, interview_jobs = interview_jobs,
                            offer_jobs = offer_jobs, rejected_jobs = rejected_jobs,
                            online_assessment_jobs = online_assessment_jobs)

@app.route("/add-job", methods = ["GET", "POST"])
def add_job():

    if request.method == "POST":
        # print("User clicked save job")
        company = request.form["company"]
        role = request.form["role"]
        applied_date = datetime.strptime(request.form["applied_date"], "%Y-%m-%d").date()
        status = request.form["status"]

        
        job = Job(company = company, role = role, applied_date = applied_date, status = status)
        db.session.add(job)
        db.session.commit()

        flash("Job added successfully!", "success")

        return redirect("/")
    
    return render_template("addJob.html")

@app.route("/delete-job/<int:id>", methods = ["POST"])
def delete_job(id):
    
    job = db.session.get(Job, id)
    db.session.delete(job)
    db.session.commit()

    flash("Job deleted successfully!", "danger")
    return redirect("/")

@app.route("/edit-job/<int:id>", methods = ["GET", "POST"])
def edit_job(id):
    
    job = db.session.get(Job, id)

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
        return redirect("/")


    return render_template("editJob.html", job = job)

if __name__ == "__main__":
    app.run(debug = True)
