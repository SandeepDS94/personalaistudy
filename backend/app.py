from flask import Flask, request, jsonify, send_from_directory
from flask_cors import CORS
from models import db, User, Material, Progress, QuizQuestion, UserQuestionExposure
from recommender_openai import build_material_embeddings, recommend_by_query
from adaptive_quiz import select_quiz_questions, grade_quiz
from auth_utils import hash_password, check_password
from flask_jwt_extended import JWTManager, create_access_token, jwt_required, get_jwt_identity
from pdf_utils import extract_text_from_pdf, extract_tags_from_text
from dotenv import load_dotenv
import os

load_dotenv()

app = Flask(__name__)
app.config['SQLALCHEMY_DATABASE_URI'] = 'sqlite:///study_assistant.db'
app.config['SQLALCHEMY_TRACK_MODIFICATIONS'] = False
app.config['JWT_SECRET_KEY'] = os.environ.get(
    'JWT_SECRET',
    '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'
)
CORS(app)
db.init_app(app)
jwt = JWTManager(app)

# --- Startup Initialization ---
def initialize_app():
    with app.app_context():
        db.create_all()
        # Populate admin if not exists
        if not User.query.filter_by(email='admin@example.com').first():
            from sample_data import populate
            populate(db.session)
        # Pre-build embeddings (best-effort)
        try:
            build_material_embeddings(db.session, use_cache=True)
        except Exception as e:
            print('Embedding build failed:', e)

# --- Auth routes ---
@app.route('/api/auth/register', methods=['POST'])
def register():
    data = request.json or {}
    if not data.get('email') or not data.get('password'):
        return jsonify({'msg':'email and password required'}), 400
    if User.query.filter_by(email=data['email']).first():
        return jsonify({'msg':'email exists'}), 400
    user = User(
        name=data.get('name',''),
        email=data['email'],
        password_hash=hash_password(data['password'])
    )
    db.session.add(user)
    db.session.commit()
    return jsonify({'id': user.id, 'email': user.email}), 201

@app.route('/api/auth/login', methods=['POST'])
def login():
    data = request.json or {}
    user = User.query.filter_by(email=data.get('email')).first()
    if not user or not check_password(user.password_hash, data.get('password','')):
        return jsonify({'msg':'bad credentials'}), 401
    token = create_access_token(identity={'id': user.id, 'is_admin': user.is_admin})
    return jsonify({'access_token': token})

@app.route('/api/auth/me', methods=['GET'])
@jwt_required()
def me():
    identity = get_jwt_identity()
    user = User.query.get(identity['id'])
    return jsonify({
        'id': user.id,
        'name': user.name,
        'email': user.email,
        'is_admin': user.is_admin,
        'learning_style': user.learning_style
    })

# --- Uploads ---
UPLOAD_FOLDER = os.path.join(os.path.dirname(__file__), 'uploads')
os.makedirs(UPLOAD_FOLDER, exist_ok=True)

@app.route('/api/upload', methods=['POST'])
@jwt_required()
def upload():
    if 'file' not in request.files:
        return jsonify({'msg':'no file'}), 400
    f = request.files['file']
    filename = f.filename
    save_path = os.path.join(UPLOAD_FOLDER, filename)
    f.save(save_path)

    tags = []
    try:
        if filename.lower().endswith('.pdf'):
            with open(save_path, 'rb') as fh:
                text = extract_text_from_pdf(fh)
                tags = extract_tags_from_text(text)
    except Exception as e:
        print('Parse error:', e)

    title = request.form.get('title') or filename
    subject = request.form.get('subject') or 'General'
    tags_str = request.form.get('tags') or ','.join(tags)

    m = Material(
        title=title,
        subject=subject,
        difficulty=int(request.form.get('difficulty') or 2),
        content_url='',
        tags=tags_str,
        uploaded_file=save_path
    )
    db.session.add(m)
    db.session.commit()

    # Compute embedding for new material
    try:
        build_material_embeddings(db.session, use_cache=True)
    except Exception as e:
        print('Embedding build failed for new file', e)

    return jsonify({'id': m.id, 'title': m.title, 'tags': tags_str})

# --- Materials ---
@app.route('/api/materials')
def get_materials():
    subject = request.args.get('subject')
    mats = Material.query if not subject else Material.query.filter_by(subject=subject)
    out = [{
        "id": m.id,
        "title": m.title,
        "subject": m.subject,
        "difficulty": m.difficulty,
        "url": m.content_url,
        "tags": m.tags,
        "uploaded_file": m.uploaded_file
    } for m in mats.all()]
    return jsonify(out)

@app.route('/api/materials/<int:mat_id>/file')
def serve_material_file(mat_id):
    m = Material.query.get_or_404(mat_id)
    if not m.uploaded_file:
        return jsonify({'msg':'no file'}), 404
    return send_from_directory(os.path.dirname(m.uploaded_file), os.path.basename(m.uploaded_file))

# --- Recommend ---
@app.route('/api/recommend')
def recommend():
    q = request.args.get('q') or ''
    top_k = int(request.args.get('k') or 6)
    subject = request.args.get('subject')
    if q.strip():
        recs = recommend_by_query(db.session, query=q, top_k=top_k, subject=subject, use_cache=True)
    else:
        recs = Material.query.filter_by(subject=subject).limit(top_k).all() if subject else Material.query.limit(top_k).all()
    out = [{
        "id": m.id,
        "title": m.title,
        "subject": m.subject,
        "difficulty": m.difficulty,
        "url": m.content_url,
        "tags": m.tags
    } for m in recs]
    return jsonify(out)

# --- Quiz endpoints ---
@app.route('/api/quiz/<int:user_id>')
def get_quiz(user_id):
    subject = request.args.get('subject')
    questions = select_quiz_questions(db.session, user_id, subject=subject, n=5)
    out = [{
        "id": q.id,
        "subject": q.subject,
        "difficulty": q.difficulty,
        "question": q.question,
        "choices": q.choices
    } for q in questions]
    return jsonify(out)

@app.route('/api/quiz/submit/<int:user_id>', methods=['POST'])
def submit_quiz(user_id):
    data = request.json or {}
    submissions = data.get('submissions', [])
    duration = data.get('duration_seconds')
    score = grade_quiz(submissions)
    db.session.add(Progress(user_id=user_id, score=score, duration_seconds=duration))
    db.session.commit()
    return jsonify({'score': score})

# --- Analytics ---
@app.route('/api/analytics/progress/<int:user_id>')
def analytics_progress(user_id):
    from datetime import datetime, timedelta
    now = datetime.utcnow()
    weeks = []
    for i in range(8):
        end = now - timedelta(weeks=i)
        start = end - timedelta(weeks=1)
        rows = Progress.query.filter(
            Progress.user_id==user_id,
            Progress.timestamp>=start,
            Progress.timestamp<end
        ).all()
        scores = [r.score for r in rows if r.score is not None]
        avg = sum(scores)/len(scores) if scores else 0
        weeks.append({'start': start.isoformat(), 'end': end.isoformat(), 'avg_score': avg, 'count': len(scores)})
    weeks.reverse()
    return jsonify(weeks)

# --- Admin decorator ---
def admin_required(fn):
    from functools import wraps
    @wraps(fn)
    @jwt_required()
    def wrapper(*args, **kwargs):
        identity = get_jwt_identity()
        if not identity.get('is_admin'):
            return jsonify({'msg':'admin required'}), 403
        return fn(*args, **kwargs)
    return wrapper

# --- Admin endpoints ---
@app.route('/api/admin/materials', methods=['POST'])
@admin_required
def add_material():
    data = request.json or {}
    m = Material(
        title=data.get('title'),
        subject=data.get('subject'),
        difficulty=data.get('difficulty',1),
        content_url=data.get('content_url'),
        tags=data.get('tags')
    )
    db.session.add(m)
    db.session.commit()
    try:
        build_material_embeddings(db.session, use_cache=True)
    except Exception as e:
        print('Embedding build failed', e)
    return jsonify({'id': m.id, 'title': m.title}), 201

@app.route('/api/admin/materials/<int:mid>', methods=['PUT'])
@admin_required
def edit_material(mid):
    m = Material.query.get_or_404(mid)
    data = request.json or {}
    m.title = data.get('title', m.title)
    m.subject = data.get('subject', m.subject)
    m.difficulty = data.get('difficulty', m.difficulty)
    m.content_url = data.get('content_url', m.content_url)
    m.tags = data.get('tags', m.tags)
    db.session.commit()
    return jsonify({'id': m.id, 'title': m.title})

@app.route('/api/admin/questions', methods=['POST'])
@admin_required
def add_question():
    data = request.json or {}
    q = QuizQuestion(
        subject=data.get('subject'),
        difficulty=data.get('difficulty',2),
        question=data.get('question'),
        choices=data.get('choices'),
        answer=data.get('answer')
    )
    db.session.add(q)
    db.session.commit()
    return jsonify({'id': q.id}), 201

@app.route('/api/admin/questions/<int:qid>', methods=['PUT'])
@admin_required
def edit_question(qid):
    q = QuizQuestion.query.get_or_404(qid)
    data = request.json or {}
    q.question = data.get('question', q.question)
    q.choices = data.get('choices', q.choices)
    q.answer = data.get('answer', q.answer)
    q.difficulty = data.get('difficulty', q.difficulty)
    db.session.commit()
    return jsonify({'id': q.id})

# --- Run app ---
if __name__ == '__main__':
    initialize_app()  # <-- Initialize DB & embeddings
    app.run(host='0.0.0.0', debug=True, port=5000)
