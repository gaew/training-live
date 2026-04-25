import os
import uuid
from datetime import datetime
from flask import (
    Blueprint, render_template, request, redirect, url_for, session,
    current_app, flash, send_from_directory, jsonify, Response
)
from sqlalchemy import func
from . import db, socketio
from .models import SessionRoom, Participant, Reaction, Comment
from .utils import save_pdf_and_count_pages, qr_code_png, sanitize_comment

bp = Blueprint('main', __name__)

REACTIONS = ['❤️', '👏', '👍', '😮', '😴']


def require_admin():
    return session.get('is_admin') is True


def get_or_create_participant(room: SessionRoom):
    device_id = request.cookies.get('device_id') or request.headers.get('X-Device-ID') or str(uuid.uuid4())
    p = Participant.query.filter_by(room_id=room.id, device_id=device_id).first()
    if not p:
        p = Participant(room_id=room.id, device_id=device_id, nickname=request.form.get('nickname') or request.args.get('nickname'))
        db.session.add(p)
        db.session.commit()
    else:
        p.last_seen = datetime.utcnow()
        if request.form.get('nickname'):
            p.nickname = request.form.get('nickname')[:120]
        db.session.commit()
    return p, device_id


@bp.route('/')
def index():
    rooms = SessionRoom.query.order_by(SessionRoom.created_at.desc()).all() if require_admin() else []
    return render_template('index.html', rooms=rooms)


@bp.route('/admin/login', methods=['GET', 'POST'])
def admin_login():
    if request.method == 'POST':
        if request.form.get('password') == current_app.config['ADMIN_PASSWORD']:
            session['is_admin'] = True
            return redirect(url_for('main.index'))
        flash('รหัสผ่านไม่ถูกต้อง', 'danger')
    return render_template('admin_login.html')


@bp.route('/admin/logout')
def admin_logout():
    session.clear()
    return redirect(url_for('main.admin_login'))


@bp.route('/admin/session/create', methods=['GET', 'POST'])
def create_session():
    if not require_admin():
        return redirect(url_for('main.admin_login'))

    if request.method == 'POST':
        title = request.form.get('title', '').strip()
        pdf = request.files.get('pdf')
        if not title or not pdf:
            flash('กรุณาระบุชื่อหัวข้อและอัปโหลด PDF', 'danger')
            return redirect(url_for('main.create_session'))

        room = SessionRoom(title=title)
        db.session.add(room)
        db.session.flush()
        pdf_filename, page_count = save_pdf_and_count_pages(pdf, room.slug)
        room.pdf_filename = pdf_filename
        room.page_count = page_count
        room.current_page = 1
        db.session.commit()
        flash('สร้าง session เรียบร้อย', 'success')
        return redirect(url_for('main.session_dashboard', slug=room.slug))

    return render_template('create_session.html')


@bp.route('/admin/session/<slug>')
def session_dashboard(slug):
    if not require_admin():
        return redirect(url_for('main.admin_login'))

    room = SessionRoom.query.filter_by(slug=slug).first_or_404()
    base = current_app.config['BASE_URL']
    links = {
        'presenter': f'{base}/present/{room.presenter_token}',
        'audience': f'{base}/join/{room.audience_token}',
        'screen': f'{base}/live/{room.screen_token}',
        'moderator': f'{base}/moderate/{room.moderator_token}',
    }
    recent_comments = Comment.query.filter_by(room_id=room.id).order_by(Comment.created_at.desc()).limit(10).all()
    reaction_counts = dict(
        db.session.query(Reaction.reaction_type, func.count(Reaction.id))
        .filter(Reaction.room_id == room.id)
        .group_by(Reaction.reaction_type)
        .all()
    )
    return render_template('session_dashboard.html', room=room, links=links, recent_comments=recent_comments, reaction_counts=reaction_counts)


@bp.route('/qr')
def qr():
    data = request.args.get('data', '')
    return Response(qr_code_png(data), mimetype='image/png')


@bp.route('/pdf/<slug>')
def pdf_file(slug):
    room = SessionRoom.query.filter_by(slug=slug).first_or_404()
    return send_from_directory(current_app.config['UPLOAD_FOLDER'], room.pdf_filename)


@bp.route('/present/<token>')
def presenter_view(token):
    room = SessionRoom.query.filter_by(presenter_token=token).first_or_404()
    return render_template('presenter.html', room=room, reactions=REACTIONS)


@bp.route('/join/<token>', methods=['GET', 'POST'])
def audience_view(token):
    room = SessionRoom.query.filter_by(audience_token=token).first_or_404()
    response = render_template('audience.html', room=room, reactions=REACTIONS)
    participant, device_id = get_or_create_participant(room)
    resp = current_app.make_response(response)
    resp.set_cookie('device_id', device_id, max_age=60 * 60 * 24 * 365)
    return resp


@bp.route('/live/<token>')
def live_view(token):
    room = SessionRoom.query.filter_by(screen_token=token).first_or_404()
    return render_template('live.html', room=room)


@bp.route('/moderate/<token>')
def moderate_view(token):
    room = SessionRoom.query.filter_by(moderator_token=token).first_or_404()
    comments = Comment.query.filter_by(room_id=room.id).order_by(Comment.created_at.desc()).limit(100).all()
    return render_template('moderate.html', room=room, comments=comments)


@bp.route('/api/room/<slug>/state')
def room_state(slug):
    room = SessionRoom.query.filter_by(slug=slug).first_or_404()
    reaction_counts = dict(
        db.session.query(Reaction.reaction_type, func.count(Reaction.id))
        .filter(Reaction.room_id == room.id)
        .group_by(Reaction.reaction_type)
        .all()
    )
    visible_comments = Comment.query.filter_by(room_id=room.id, is_visible=True).order_by(Comment.created_at.desc()).limit(20).all()
    return jsonify({
        'current_page': room.current_page,
        'page_count': room.page_count,
        'reaction_counts': reaction_counts,
        'comments': [
            {
                'id': c.id,
                'nickname': c.nickname or 'ผู้เข้าร่วม',
                'message': c.message,
                'created_at': c.created_at.isoformat()
            } for c in visible_comments
        ]
    })


@bp.route('/api/comment/<int:comment_id>/toggle', methods=['POST'])
def toggle_comment(comment_id):
    comment = Comment.query.get_or_404(comment_id)
    comment.is_visible = not comment.is_visible
    db.session.commit()
    socketio.emit('comment_toggled', {'comment_id': comment.id, 'is_visible': comment.is_visible}, room=f'room_{comment.room_id}')
    return jsonify({'ok': True, 'is_visible': comment.is_visible})


@socketio.on('join_room')
def on_join_room(data):
    from flask_socketio import join_room
    slug = data.get('slug')
    room = SessionRoom.query.filter_by(slug=slug).first()
    if not room:
        return
    join_room(f'room_{room.id}')
    socketio.emit('slide_changed', {'current_page': room.current_page, 'page_count': room.page_count}, room=request.sid)


@socketio.on('change_slide')
def on_change_slide(data):
    token = data.get('token')
    new_page = int(data.get('page', 1))
    room = SessionRoom.query.filter_by(presenter_token=token).first()
    if not room:
        return
    room.current_page = max(1, min(new_page, room.page_count))
    db.session.commit()
    socketio.emit('slide_changed', {'current_page': room.current_page, 'page_count': room.page_count}, room=f'room_{room.id}')


@socketio.on('send_reaction')
def on_send_reaction(data):
    audience_token = data.get('token')
    reaction_type = data.get('reaction_type')
    room = SessionRoom.query.filter_by(audience_token=audience_token).first()
    if not room or reaction_type not in REACTIONS:
        return
    reaction = Reaction(room_id=room.id, reaction_type=reaction_type)
    db.session.add(reaction)
    db.session.commit()
    count = db.session.query(func.count(Reaction.id)).filter(Reaction.room_id == room.id, Reaction.reaction_type == reaction_type).scalar()
    socketio.emit('reaction_received', {
        'reaction_type': reaction_type,
        'count': count,
        'created_at': reaction.created_at.isoformat()
    }, room=f'room_{room.id}')


@socketio.on('send_comment')
def on_send_comment(data):
    audience_token = data.get('token')
    message = sanitize_comment(data.get('message', ''))
    nickname = (data.get('nickname') or 'ผู้เข้าร่วม')[:120]
    room = SessionRoom.query.filter_by(audience_token=audience_token).first()
    if not room or not message:
        return
    comment = Comment(room_id=room.id, nickname=nickname, message=message, is_visible=True)
    db.session.add(comment)
    db.session.commit()
    payload = {
        'id': comment.id,
        'nickname': comment.nickname,
        'message': comment.message,
        'created_at': comment.created_at.isoformat(),
        'is_visible': comment.is_visible,
    }
    socketio.emit('comment_received', payload, room=f'room_{room.id}')
