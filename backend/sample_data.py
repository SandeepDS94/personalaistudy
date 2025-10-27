from models import db, User, Material, QuizQuestion
from auth_utils import hash_password

def populate(db_session):
    admin = User(name='Admin', email='admin@example.com', password_hash=hash_password('adminpass'), is_admin=True)
    u = User(name='Sandeep', email='sandeep@example.com', password_hash=hash_password('password'), learning_style='visual')
    db_session.add(admin); db_session.add(u)
    mats = [
        Material(title='Intro to DBMS - Video', subject='DBMS', difficulty=2, content_url='https://youtu.be/xyz', tags='video,dbms,slides'),
        Material(title='Normalization - Notes', subject='DBMS', difficulty=3, content_url='https://example.com/notes.pdf', tags='notes,dbms,article'),
        Material(title='SQL Practice Problems', subject='DBMS', difficulty=3, content_url='https://example.com/sql-practice', tags='exercise,project,sql'),
    ]
    for m in mats: db_session.add(m)
    q1 = QuizQuestion(subject='DBMS', difficulty=2, question='What does DBMS stand for?', choices='["Database Management System","Data Base Management Service","Database Management Service","DataBase Main System"]', answer='["Database Management System"]')
    q2 = QuizQuestion(subject='DBMS', difficulty=3, question='Which normal form removes transitive dependency?', choices='["1NF","2NF","3NF","BCNF"]', answer='["3NF"]')
    db.session.add(q1); db.session.add(q2)
    db.session.commit()
