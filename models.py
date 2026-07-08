from flask_login import UserMixin
from flask_sqlalchemy import SQLAlchemy

db = SQLAlchemy()

class User(UserMixin, db.Model):

    __tablename__ = "users"

    id = db.Column(db.Integer, primary_key = True)
    username = db.Column(db.String(50), nullable = False)
    email = db.Column(db.String(120), unique = True, nullable  = False)
    password_hash = db.Column(db.String(225), nullable = False)

    jobs = db.relationship("Job", backref = "user", lazy = True)
    

class Job(db.Model):

    __tablename__ = "jobs"

    id = db.Column(db.Integer, primary_key = True)
    company = db.Column(db.String(100), nullable = False)
    role = db.Column(db.String(200), nullable = False)
    applied_date = db.Column(db.Date, nullable = False)
    status = db.Column(db.String(50), nullable = False)

    user_id = db.Column(db.Integer, db.ForeignKey("users.id"), nullable = False)

    


