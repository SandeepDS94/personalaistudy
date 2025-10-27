from models import QuizQuestion, Progress, UserQuestionExposure
import json
from sqlalchemy import func
from datetime import datetime

def get_user_avg_score(db_session, user_id):
    rows = db_session.query(Progress).filter(Progress.user_id == user_id).all()
    scores = [r.score for r in rows if r.score is not None]
    return sum(scores)/len(scores) if scores else None

def select_quiz_questions(db_session, user_id, subject=None, n=5, exposure_limit=2):
    avg = get_user_avg_score(db_session, user_id)
    if avg is None: target_diff = 2
    elif avg >= 80: target_diff = 4
    elif avg >= 60: target_diff = 3
    elif avg >= 40: target_diff = 2
    else: target_diff = 1
    diffs = [target_diff]*3 + [max(1,target_diff-1), min(5,target_diff+1)]
    questions = []
    for d in diffs:
        query = db_session.query(QuizQuestion)
        if subject:
            query = query.filter(QuizQuestion.subject==subject)
        candidates = query.filter(QuizQuestion.difficulty==d).all()
        selected = None
        for q in candidates:
            uq = db_session.query(UserQuestionExposure).filter_by(user_id=user_id, question_id=q.id).first()
            if not uq or uq.times_shown < exposure_limit:
                selected = q
                break
        if selected:
            questions.append(selected)
    for q in questions:
        uq = db_session.query(UserQuestionExposure).filter_by(user_id=user_id, question_id=q.id).first()
        if not uq:
            uq = UserQuestionExposure(user_id=user_id, question_id=q.id, times_shown=1)
            db_session.add(uq)
        else:
            uq.times_shown += 1
        q.exposure_count = (q.exposure_count or 0) + 1
    db_session.commit()
    unique = {q.id:q for q in questions}
    return list(unique.values())[:n]

def grade_quiz(submissions):
    from models import QuizQuestion, Progress
    correct_total = 0.0
    total_weight = 0.0
    for s in submissions:
        q = QuizQuestion.query.get(s['question_id'])
        if not q: continue
        try:
            correct = json.loads(q.answer)
        except Exception:
            correct = [q.answer]
        if not isinstance(correct, list):
            correct = [correct]
        try:
            selected = s['selected']
            if isinstance(selected, str):
                selected = [selected]
        except Exception:
            selected = []
        try:
            choices = json.loads(q.choices)
        except Exception:
            choices = []
        num_correct_selected = sum(1 for x in selected if x in correct)
        num_incorrect_selected = sum(1 for x in selected if x not in correct)
        credit = 0.0
        if correct:
            credit = num_correct_selected / len(correct)
        if choices:
            credit -= (num_incorrect_selected / len(choices))
        credit = max(0.0, credit)
        correct_total += credit
        total_weight += 1.0
    score_pct = (correct_total / total_weight) * 100 if total_weight else 0
    return score_pct
