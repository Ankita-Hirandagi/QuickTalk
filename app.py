import os
from datetime import datetime
from flask import Flask, render_template, redirect, url_for, request, flash, jsonify
from flask_sqlalchemy import SQLAlchemy
from flask_login import LoginManager, UserMixin, login_user, login_required, logout_user, current_user
from flask_bcrypt import Bcrypt
from flask_socketio import SocketIO, emit, join_room, leave_room
from werkzeug.utils import secure_filename

# Initialize extensions
db = SQLAlchemy()
login_manager = LoginManager()
bcrypt = Bcrypt()
socketio = SocketIO()

# Configuration
app = Flask(__name__)
app.config['SECRET_KEY'] = os.environ.get('SECRET_KEY', 'quicktalk-secret-key-2024')
app.config['SQLALCHEMY_DATABASE_URI'] = os.environ.get('DATABASE_URL', 'sqlite:///quicktalk.db')
app.config['SQLALCHEMY_TRACK_MODIFICATIONS'] = False
app.config['UPLOAD_FOLDER'] = 'static/uploads'
app.config['MAX_CONTENT_LENGTH'] = 16 * 1024 * 1024

# Allowed extensions for file uploads
ALLOWED_EXTENSIONS = {'png', 'jpg', 'jpeg', 'gif', 'pdf', 'doc', 'docx', 'txt'}

def allowed_file(filename):
    return '.' in filename and filename.rsplit('.', 1)[1].lower() in ALLOWED_EXTENSIONS

# Initialize extensions with app
db.init_app(app)
login_manager.init_app(app)
login_manager.login_view = 'login'
bcrypt.init_app(app)
socketio.init_app(app, cors_allowed_origins="*", async_mode='eventlet')

@login_manager.user_loader
def load_user(user_id):
    return db.session.get(User, int(user_id))

# ==================== DATABASE MODELS ====================

class User(UserMixin, db.Model):
    id = db.Column(db.Integer, primary_key=True)
    username = db.Column(db.String(50), unique=True, nullable=False)
    email = db.Column(db.String(120), unique=True, nullable=False)
    password = db.Column(db.String(60), nullable=False)
    profile_pic = db.Column(db.String(200), default='default.jpg')
    status = db.Column(db.String(50), default='offline')
    last_seen = db.Column(db.DateTime, default=datetime.utcnow)
    is_admin = db.Column(db.Boolean, default=False)
    created_at = db.Column(db.DateTime, default=datetime.utcnow)
    
    sent_messages = db.relationship('Message', foreign_keys='Message.sender_id', backref='sender', lazy=True)
    received_messages = db.relationship('Message', foreign_keys='Message.receiver_id', backref='receiver', lazy=True)
    contacts = db.relationship('Contact', foreign_keys='Contact.user_id', backref='user', lazy=True)
    groups = db.relationship('GroupMember', backref='user', lazy=True)

class Contact(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    user_id = db.Column(db.Integer, db.ForeignKey('user.id'), nullable=False)
    contact_id = db.Column(db.Integer, db.ForeignKey('user.id'), nullable=False)
    is_blocked = db.Column(db.Boolean, default=False)
    is_muted = db.Column(db.Boolean, default=False)
    created_at = db.Column(db.DateTime, default=datetime.utcnow)

class Group(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    name = db.Column(db.String(100), nullable=False)
    description = db.Column(db.String(500))
    admin_id = db.Column(db.Integer, db.ForeignKey('user.id'), nullable=False)
    created_at = db.Column(db.DateTime, default=datetime.utcnow)
    members = db.relationship('GroupMember', backref='group', lazy=True)
    messages = db.relationship('GroupMessage', backref='group', lazy=True)

class GroupMember(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    group_id = db.Column(db.Integer, db.ForeignKey('group.id'), nullable=False)
    user_id = db.Column(db.Integer, db.ForeignKey('user.id'), nullable=False)
    joined_at = db.Column(db.DateTime, default=datetime.utcnow)

class Message(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    sender_id = db.Column(db.Integer, db.ForeignKey('user.id'), nullable=False)
    receiver_id = db.Column(db.Integer, db.ForeignKey('user.id'), nullable=False)
    content = db.Column(db.Text, nullable=False)
    message_type = db.Column(db.String(20), default='text')
    file_path = db.Column(db.String(200))
    status = db.Column(db.String(20), default='sent')
    is_edited = db.Column(db.Boolean, default=False)
    is_deleted = db.Column(db.Boolean, default=False)
    reaction = db.Column(db.String(50))
    created_at = db.Column(db.DateTime, default=datetime.utcnow)

class GroupMessage(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    group_id = db.Column(db.Integer, db.ForeignKey('group.id'), nullable=False)
    sender_id = db.Column(db.Integer, db.ForeignKey('user.id'), nullable=False)
    content = db.Column(db.Text, nullable=False)
    message_type = db.Column(db.String(20), default='text')
    file_path = db.Column(db.String(200))
    created_at = db.Column(db.DateTime, default=datetime.utcnow)

class ChatSession(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    user1_id = db.Column(db.Integer, db.ForeignKey('user.id'), nullable=False)
    user2_id = db.Column(db.Integer, db.ForeignKey('user.id'), nullable=False)
    last_message = db.Column(db.Text)
    last_message_time = db.Column(db.DateTime, default=datetime.utcnow)
    is_pinned = db.Column(db.Boolean, default=False)
    is_archived = db.Column(db.Boolean, default=False)

# ==================== ROUTES ====================

@app.route('/')
def index():
    if current_user.is_authenticated:
        return redirect(url_for('dashboard'))
    return render_template('index.html')

@app.route('/login', methods=['GET', 'POST'])
def login():
    if current_user.is_authenticated:
        return redirect(url_for('dashboard'))
    
    if request.method == 'POST':
        email = request.form.get('email')
        password = request.form.get('password')
        remember = request.form.get('remember', False)
        
        user = User.query.filter_by(email=email).first()
        
        if user and bcrypt.check_password_hash(user.password, password):
            login_user(user, remember=remember)
            user.status = 'online'
            user.last_seen = datetime.utcnow()
            db.session.commit()
            
            socketio.emit('user_status', {'user_id': user.id, 'status': 'online'}, room='global')
            
            next_page = request.args.get('next')
            return redirect(next_page) if next_page else redirect(url_for('dashboard'))
        else:
            flash('Invalid email or password', 'error')
    
    return render_template('login.html')

@app.route('/register', methods=['GET', 'POST'])
def register():
    if current_user.is_authenticated:
        return redirect(url_for('dashboard'))
    
    if request.method == 'POST':
        username = request.form.get('username')
        email = request.form.get('email')
        password = request.form.get('password')
        confirm_password = request.form.get('confirm_password')
        
        if password != confirm_password:
            flash('Passwords do not match', 'error')
            return render_template('register.html')
        
        if User.query.filter_by(email=email).first():
            flash('Email already registered', 'error')
            return render_template('register.html')
        
        if User.query.filter_by(username=username).first():
            flash('Username already taken', 'error')
            return render_template('register.html')
        
        hashed_password = bcrypt.generate_password_hash(password).decode('utf-8')
        new_user = User(username=username, email=email, password=hashed_password)
        db.session.add(new_user)
        db.session.commit()
        
        flash('Account created successfully! Please login.', 'success')
        return redirect(url_for('login'))
    
    return render_template('register.html')

@app.route('/dashboard')
@login_required
def dashboard():
    current_user.status = 'online'
    current_user.last_seen = datetime.utcnow()
    db.session.commit()
    
    users = User.query.filter(User.id != current_user.id).all()
    
    sessions = ChatSession.query.filter(
        (ChatSession.user1_id == current_user.id) | 
        (ChatSession.user2_id == current_user.id)
    ).order_by(ChatSession.last_message_time.desc()).all()
    
    group_memberships = GroupMember.query.filter_by(user_id=current_user.id).all()
    groups = [m.group for m in group_memberships]
    
    return render_template('dashboard.html', users=users, sessions=sessions, groups=groups)

@app.route('/chat/<int:user_id>')
@login_required
def chat(user_id):
    other_user = User.query.get_or_404(user_id)
    
    session = ChatSession.query.filter(
        ((ChatSession.user1_id == current_user.id) & (ChatSession.user2_id == user_id)) |
        ((ChatSession.user1_id == user_id) & (ChatSession.user2_id == current_user.id))
    ).first()
    
    if not session:
        session = ChatSession(user1_id=current_user.id, user2_id=user_id)
        db.session.add(session)
        db.session.commit()
    
    messages = Message.query.filter(
        ((Message.sender_id == current_user.id) & (Message.receiver_id == user_id)) |
        ((Message.sender_id == user_id) & (Message.receiver_id == current_user.id))
    ).order_by(Message.created_at.asc()).all()
    
    for msg in messages:
        if msg.receiver_id == current_user.id and msg.status != 'read':
            msg.status = 'read'
    db.session.commit()
    
    users = User.query.filter(User.id != current_user.id).all()
    group_memberships = GroupMember.query.filter_by(user_id=current_user.id).all()
    groups = [m.group for m in group_memberships]
    
    return render_template('chat.html', other_user=other_user, messages=messages, 
                         users=users, groups=groups, session=session)

@app.route('/group/<int:group_id>')
@login_required
def group_chat(group_id):
    group = Group.query.get_or_404(group_id)
    
    membership = GroupMember.query.filter_by(group_id=group_id, user_id=current_user.id).first()
    if not membership:
        flash('You are not a member of this group', 'error')
        return redirect(url_for('dashboard'))
    
    messages = GroupMessage.query.filter_by(group_id=group_id).order_by(GroupMessage.created_at.asc()).all()
    
    users = User.query.filter(User.id != current_user.id).all()
    group_memberships = GroupMember.query.filter_by(user_id=current_user.id).all()
    groups = [m.group for m in group_memberships]
    
    return render_template('group_chat.html', group=group, messages=messages, 
                         users=users, groups=groups)

@app.route('/create_group', methods=['POST'])
@login_required
def create_group():
    name = request.form.get('group_name')
    description = request.form.get('group_description')
    
    new_group = Group(name=name, description=description, admin_id=current_user.id)
    db.session.add(new_group)
    db.session.commit()
    
    member = GroupMember(group_id=new_group.id, user_id=current_user.id)
    db.session.add(member)
    db.session.commit()
    
    flash(f'Group "{name}" created successfully!', 'success')
    return redirect(url_for('dashboard'))

@app.route('/join_group/<int:group_id>')
@login_required
def join_group(group_id):
    group = Group.query.get_or_404(group_id)
    
    membership = GroupMember.query.filter_by(group_id=group_id, user_id=current_user.id).first()
    if membership:
        flash('You are already a member', 'info')
    else:
        member = GroupMember(group_id=group_id, user_id=current_user.id)
        db.session.add(member)
        db.session.commit()
        flash(f'Joined group "{group.name}"!', 'success')
    
    return redirect(url_for('dashboard'))

@app.route('/profile', methods=['GET', 'POST'])
@login_required
def profile():
    if request.method == 'POST':
        username = request.form.get('username')
        
        if username != current_user.username and User.query.filter_by(username=username).first():
            flash('Username already taken', 'error')
        else:
            current_user.username = username
            
            if 'profile_pic' in request.files:
                file = request.files['profile_pic']
                if file and allowed_file(file.filename):
                    filename = secure_filename(f"{current_user.id}_{file.filename}")
                    file.save(os.path.join(app.config['UPLOAD_FOLDER'], filename))
                    current_user.profile_pic = filename
            
            db.session.commit()
            flash('Profile updated successfully!', 'success')
    
    users = User.query.filter(User.id != current_user.id).all()
    return render_template('profile.html', users=users)

@app.route('/search')
@login_required
def search():
    query = request.args.get('q', '')
    
    if query:
        users = User.query.filter(
            (User.username.contains(query)) | 
            (User.email.contains(query))
        ).filter(User.id != current_user.id).all()
    else:
        users = []
    
    return render_template('search.html', users=users, query=query)

@app.route('/search_messages')
@login_required
def search_messages():
    query = request.args.get('q', '')
    
    messages = []
    if query:
        messages = Message.query.filter(
            ((Message.sender_id == current_user.id) | (Message.receiver_id == current_user.id)) &
            (Message.content.contains(query))
        ).order_by(Message.created_at.desc()).limit(50).all()
    
    return render_template('search_messages.html', messages=messages, query=query)

@app.route('/get_contacts')
@login_required
def get_contacts():
    contacts = Contact.query.filter_by(user_id=current_user.id).all()
    contact_ids = [c.contact_id for c in contacts]
    users = User.query.filter(User.id != current_user.id).all()
    available_users = [u for u in users if u.id not in contact_ids]
    
    return jsonify([{'id': u.id, 'username': u.username, 'status': u.status} for u in available_users])

@app.route('/add_contact/<int:user_id>')
@login_required
def add_contact(user_id):
    existing = Contact.query.filter_by(user_id=current_user.id, contact_id=user_id).first()
    if existing:
        flash('Contact already added', 'info')
    else:
        contact = Contact(user_id=current_user.id, contact_id=user_id)
        db.session.add(contact)
        db.session.commit()
        flash('Contact added successfully!', 'success')
    
    return redirect(url_for('dashboard'))

@app.route('/block_user/<int:user_id>')
@login_required
def block_user(user_id):
    contact = Contact.query.filter_by(user_id=current_user.id, contact_id=user_id).first()
    if contact:
        contact.is_blocked = not contact.is_blocked
        db.session.commit()
        status = 'blocked' if contact.is_blocked else 'unblocked'
        flash(f'User {status}', 'success')
    
    return redirect(url_for('dashboard'))

@app.route('/toggle_pin/<int:session_id>')
@login_required
def toggle_pin(session_id):
    session = ChatSession.query.get_or_404(session_id)
    if session.user1_id == current_user.id or session.user2_id == current_user.id:
        session.is_pinned = not session.is_pinned
        db.session.commit()
    
    return redirect(url_for('dashboard'))

@app.route('/toggle_archive/<int:session_id>')
@login_required
def toggle_archive(session_id):
    session = ChatSession.query.get_or_404(session_id)
    if session.user1_id == current_user.id or session.user2_id == current_user.id:
        session.is_archived = not session.is_archived
        db.session.commit()
    
    return redirect(url_for('dashboard'))

@app.route('/delete_message/<int:message_id>')
@login_required
def delete_message(message_id):
    message = Message.query.get_or_404(message_id)
    if message.sender_id == current_user.id:
        message.is_deleted = True
        message.content = 'This message was deleted'
        db.session.commit()
        flash('Message deleted', 'success')
    
    return redirect(request.referrer or url_for('dashboard'))

@app.route('/camera')
@login_required
def camera():
    """Standalone camera page with filters - can be used without chatting"""
    return render_template('camera.html')

@app.route('/admin')
@login_required
def admin():
    if not current_user.is_admin:
        flash('Access denied', 'error')
        return redirect(url_for('dashboard'))
    
    users = User.query.all()
    messages = Message.query.order_by(Message.created_at.desc()).limit(100).all()
    
    return render_template('admin.html', users=users, messages=messages)

@app.route('/logout')
@login_required
def logout():
    current_user.status = 'offline'
    current_user.last_seen = datetime.utcnow()
    db.session.commit()
    
    socketio.emit('user_status', {'user_id': current_user.id, 'status': 'offline'}, room='global')
    
    logout_user()
    flash('You have been logged out', 'info')
    return redirect(url_for('index'))

# ==================== SOCKET.IO EVENTS ====================

@socketio.on('connect')
def handle_connect():
    if current_user.is_authenticated:
        current_user.status = 'online'
        current_user.last_seen = datetime.utcnow()
        db.session.commit()
        emit('user_status', {'user_id': current_user.id, 'status': 'online'}, room='global')

@socketio.on('disconnect')
def handle_disconnect():
    if current_user.is_authenticated:
        current_user.status = 'offline'
        current_user.last_seen = datetime.utcnow()
        db.session.commit()
        emit('user_status', {'user_id': current_user.id, 'status': 'offline'}, room='global', broadcast=True)

@socketio.on('join')
def handle_join(data):
    if 'room' in data:
        join_room(data['room'])
        emit('joined', {'room': data['room']}, room=data['room'])

@socketio.on('leave')
def handle_leave(data):
    if 'room' in data:
        leave_room(data['room'])
        emit('left', {'room': data['room']}, room=data['room'])

@socketio.on('typing')
def handle_typing(data):
    receiver_id = data.get('receiver_id')
    group_id = data.get('group_id')
    
    if receiver_id:
        room = f"user_{receiver_id}"
        emit('user_typing', {'user_id': current_user.id, 'username': current_user.username}, room=room)
    elif group_id:
        room = f"group_{group_id}"
        emit('group_typing', {'user_id': current_user.id, 'username': current_user.username}, room=room)

@socketio.on('stop_typing')
def handle_stop_typing(data):
    receiver_id = data.get('receiver_id')
    group_id = data.get('group_id')
    
    if receiver_id:
        room = f"user_{receiver_id}"
        emit('user_stop_typing', {'user_id': current_user.id}, room=room)
    elif group_id:
        room = f"group_{group_id}"
        emit('user_stop_typing', {'user_id': current_user.id}, room=room)

@socketio.on('send_message')
def handle_message(data):
    receiver_id = data.get('receiver_id')
    content = data.get('content')
    message_type = data.get('message_type', 'text')
    file_path = data.get('file_path')
    
    if receiver_id and content:
        message = Message(
            sender_id=current_user.id,
            receiver_id=receiver_id,
            content=content,
            message_type=message_type,
            file_path=file_path,
            status='delivered'
        )
        db.session.add(message)
        
        session = ChatSession.query.filter(
            ((ChatSession.user1_id == current_user.id) & (ChatSession.user2_id == receiver_id)) |
            ((ChatSession.user1_id == receiver_id) & (ChatSession.user2_id == current_user.id))
        ).first()
        
        if session:
            session.last_message = content[:50]
            session.last_message_time = datetime.utcnow()
        
        db.session.commit()
        
        room = f"user_{receiver_id}"
        emit('new_message', {
            'id': message.id,
            'sender_id': current_user.id,
            'sender_name': current_user.username,
            'sender_pic': current_user.profile_pic,
            'content': content,
            'message_type': message_type,
            'file_path': file_path,
            'status': message.status,
            'created_at': message.created_at.strftime('%Y-%m-%d %H:%M:%S')
        }, room=room)
        
        emit('message_sent', {
            'id': message.id,
            'receiver_id': receiver_id,
            'status': 'sent'
        })

@socketio.on('send_group_message')
def handle_group_message(data):
    group_id = data.get('group_id')
    content = data.get('content')
    message_type = data.get('message_type', 'text')
    file_path = data.get('file_path')
    
    if group_id and content:
        message = GroupMessage(
            group_id=group_id,
            sender_id=current_user.id,
            content=content,
            message_type=message_type,
            file_path=file_path
        )
        db.session.add(message)
        db.session.commit()
        
        room = f"group_{group_id}"
        emit('new_group_message', {
            'id': message.id,
            'group_id': group_id,
            'sender_id': current_user.id,
            'sender_name': current_user.username,
            'sender_pic': current_user.profile_pic,
            'content': content,
            'message_type': message_type,
            'file_path': file_path,
            'created_at': message.created_at.strftime('%Y-%m-%d %H:%M:%S')
        }, room=room)

@socketio.on('message_read')
def handle_message_read(data):
    message_id = data.get('message_id')
    message = db.session.get(Message, message_id)
    
    if message and message.receiver_id == current_user.id:
        message.status = 'read'
        db.session.commit()
        
        room = f"user_{message.sender_id}"
        emit('message_read', {'message_id': message_id, 'status': 'read'}, room=room)

@socketio.on('add_reaction')
def handle_reaction(data):
    message_id = data.get('message_id')
    reaction = data.get('reaction')
    
    message = db.session.get(Message, message_id)
    if message:
        message.reaction = reaction
        db.session.commit()
        
        room = f"user_{message.sender_id}"
        emit('reaction_added', {'message_id': message_id, 'reaction': reaction}, room=room)
        
        room = f"user_{message.receiver_id}"
        emit('reaction_added', {'message_id': message_id, 'reaction': reaction}, room=room)

# Video Call Socket Events
@socketio.on('call-request')
def handle_call_request(data):
    receiver_id = data.get('to')
    peer_id = data.get('peerId')
    if receiver_id:
        room = f"user_{receiver_id}"
        emit('call-request', {'from': current_user.id, 'peerId': peer_id}, room=room)

@socketio.on('call-accepted')
def handle_call_accepted(data):
    receiver_id = data.get('to')
    peer_id = data.get('peerId')
    if receiver_id:
        room = f"user_{receiver_id}"
        emit('call-accepted', {'from': current_user.id, 'peerId': peer_id}, room=room)

@socketio.on('call-declined')
def handle_call_declined(data):
    receiver_id = data.get('to')
    if receiver_id:
        room = f"user_{receiver_id}"
        emit('call-declined', {'from': current_user.id}, room=room)

@socketio.on('ice-candidate')
def handle_ice_candidate(data):
    receiver_id = data.get('to')
    candidate = data.get('candidate')
    if receiver_id:
        room = f"user_{receiver_id}"
        emit('ice-candidate', {'from': current_user.id, 'candidate': candidate}, room=room)

# ==================== ERROR HANDLERS ====================

@app.errorhandler(404)
def not_found(error):
    return render_template('error.html', error='Page not found'), 404

@app.errorhandler(500)
def internal_error(error):
    db.session.rollback()
    return render_template('error.html', error='Internal server error'), 500

# ==================== CLI COMMANDS ====================

@app.cli.command('create-db')
def create_db():
    """Create the database tables"""
    with app.app_context():
        db.create_all()
        
        admin = User.query.filter_by(email='admin@quicktalk.com').first()
        if not admin:
            admin = User(
                username='admin',
                email='admin@quicktalk.com',
                password=bcrypt.generate_password_hash('admin123').decode('utf-8'),
                is_admin=True
            )
            db.session.add(admin)
            db.session.commit()
            print('Admin user created (email: admin@quicktalk.com, password: admin123)')
        
        os.makedirs(app.config['UPLOAD_FOLDER'], exist_ok=True)
        
        print('Database created successfully!')

# ==================== MAIN ====================

if __name__ == '__main__':
    os.makedirs('static/uploads', exist_ok=True)
    
    with app.app_context():
        db.create_all()
    
    socketio.run(app, debug=True, allow_unsafe_werkzeug=True)
