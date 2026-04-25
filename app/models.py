from datetime import datetime
import secrets
from . import db


def gen_token(length=12):
    return secrets.token_urlsafe(length)[:length]


class SessionRoom(db.Model):
    __tablename__ = 'session_rooms'
    id = db.Column(db.Integer, primary_key=True)
    title = db.Column(db.String(255), nullable=False)
    slug = db.Column(db.String(64), unique=True, nullable=False, default=lambda: gen_token(10))
    presenter_token = db.Column(db.String(64), unique=True, nullable=False, default=lambda: gen_token(24))
    audience_token = db.Column(db.String(64), unique=True, nullable=False, default=lambda: gen_token(24))
    screen_token = db.Column(db.String(64), unique=True, nullable=False, default=lambda: gen_token(24))
    moderator_token = db.Column(db.String(64), unique=True, nullable=False, default=lambda: gen_token(24))
    pdf_filename = db.Column(db.String(255), nullable=True)
    page_count = db.Column(db.Integer, nullable=False, default=1)
    current_page = db.Column(db.Integer, nullable=False, default=1)
    is_live = db.Column(db.Boolean, nullable=False, default=True)
    created_at = db.Column(db.DateTime, default=datetime.utcnow, nullable=False)


class Participant(db.Model):
    __tablename__ = 'participants'
    id = db.Column(db.Integer, primary_key=True)
    room_id = db.Column(db.Integer, db.ForeignKey('session_rooms.id'), nullable=False)
    nickname = db.Column(db.String(120), nullable=True)
    device_id = db.Column(db.String(120), nullable=False)
    created_at = db.Column(db.DateTime, default=datetime.utcnow, nullable=False)
    last_seen = db.Column(db.DateTime, default=datetime.utcnow, nullable=False)


class Reaction(db.Model):
    __tablename__ = 'reactions'
    id = db.Column(db.Integer, primary_key=True)
    room_id = db.Column(db.Integer, db.ForeignKey('session_rooms.id'), nullable=False)
    participant_id = db.Column(db.Integer, db.ForeignKey('participants.id'), nullable=True)
    reaction_type = db.Column(db.String(20), nullable=False)
    created_at = db.Column(db.DateTime, default=datetime.utcnow, nullable=False)


class Comment(db.Model):
    __tablename__ = 'comments'
    id = db.Column(db.Integer, primary_key=True)
    room_id = db.Column(db.Integer, db.ForeignKey('session_rooms.id'), nullable=False)
    participant_id = db.Column(db.Integer, db.ForeignKey('participants.id'), nullable=True)
    nickname = db.Column(db.String(120), nullable=True)
    message = db.Column(db.String(400), nullable=False)
    is_visible = db.Column(db.Boolean, default=True, nullable=False)
    created_at = db.Column(db.DateTime, default=datetime.utcnow, nullable=False)
