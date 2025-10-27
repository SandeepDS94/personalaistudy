from flask_sqlalchemy import SQLAlchemy
from datetime import datetime

db = SQLAlchemy()

class User(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    name = db.Column(db.String(120))
    email = db.Column(db.String(120), unique=True, nullable=False)
    password_hash = db.Column(db.String(256))
    is_admin = db.Column(db.Boolean, default=False)
    learning_style = db.Column(db.String(50), default="visual")
    created_at = db.Column(db.DateTime, default=datetime.utcnow)

class Material(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    title = db.Column(db.String(200))
    subject = db.Column(db.String(100))
    difficulty = db.Column(db.Integer, default=1)
    content_url = db.Column(db.String(500))
    tags = db.Column(db.String(300))
    embedding = db.Column(db.PickleType, nullable=True)
    uploaded_file = db.Column(db.String(500), nullable=True)

class Progress(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    user_id = db.Column(db.Integer, db.ForeignKey('user.id'))
    material_id = db.Column(db.Integer, db.ForeignKey('material.id'), nullable=True)
    score = db.Column(db.Float)
    timestamp = db.Column(db.DateTime, default=datetime.utcnow)
    duration_seconds = db.Column(db.Float, nullable=True)

class QuizQuestion(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    subject = db.Column(db.String(120))
    difficulty = db.Column(db.Integer)
    question = db.Column(db.Text)
    choices = db.Column(db.Text)
    answer = db.Column(db.Text)
    exposure_count = db.Column(db.Integer, default=0)

class UserQuestionExposure(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    user_id = db.Column(db.Integer, db.ForeignKey('user.id'))
    question_id = db.Column(db.Integer, db.ForeignKey('quiz_question.id'))
    last_shown = db.Column(db.DateTime, default=datetime.utcnow)
    times_shown = db.Column(db.Integer, default=0)
