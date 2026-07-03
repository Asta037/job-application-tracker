from flask_sqlalchemy import SQLAlchemy

db = SQLAlchemy()

class Job(db.Model):

    __tablename__ = "jobs"

    id = db.Column(db.Integer, primary_key = True)
    company = db.Column(db.String(100), nullable = False)
    role = db.Column(db.String(200), nullable = False)
    applied_date = db.Column(db.Date, nullable = False)
    status = db.Column(db.String(50), nullable = False)

    


