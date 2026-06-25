"""
SQLAlchemy models for Question Paper Generator.
All JSON fields stored as Text and serialised manually for SQLite compat.
"""

import json
from datetime import datetime
from extensions import db, bcrypt


# ── Helpers ───────────────────────────────────────────────────────────────

def _json_get(raw):
    if raw is None:
        return []
    if isinstance(raw, (list, dict)):
        return raw
    try:
        return json.loads(raw)
    except Exception:
        return []

def _json_set(val):
    if val is None:
        return "[]"
    if isinstance(val, str):
        return val
    return json.dumps(val)


# ── User ──────────────────────────────────────────────────────────────────

class User(db.Model):
    __tablename__ = "users"

    id          = db.Column(db.String(36), primary_key=True)
    name        = db.Column(db.String(120), nullable=False)
    email       = db.Column(db.String(120), unique=True, nullable=False)
    password    = db.Column(db.String(200), nullable=False)
    role        = db.Column(db.String(20), default="faculty")   # admin | faculty
    department  = db.Column(db.String(100))
    designation = db.Column(db.String(100))
    is_active   = db.Column(db.Boolean, default=True)
    last_login  = db.Column(db.DateTime)
    created_at  = db.Column(db.DateTime, default=datetime.utcnow)

    def set_password(self, plain):
        self.password = bcrypt.generate_password_hash(plain).decode("utf-8")

    def check_password(self, plain):
        return bcrypt.check_password_hash(self.password, plain)

    def to_dict(self):
        return {
            "_id": self.id, "name": self.name, "email": self.email,
            "role": self.role, "department": self.department,
            "designation": self.designation, "isActive": self.is_active,
            "createdAt": self.created_at.isoformat() if self.created_at else None,
        }


# ── Subject ───────────────────────────────────────────────────────────────

class Subject(db.Model):
    __tablename__ = "subjects"

    id          = db.Column(db.String(36), primary_key=True)
    name        = db.Column(db.String(200), nullable=False)
    code        = db.Column(db.String(20), unique=True, nullable=False)
    department  = db.Column(db.String(100), nullable=False)
    semester    = db.Column(db.Integer, nullable=False)
    credits     = db.Column(db.Integer, default=3)
    description = db.Column(db.Text)
    units_json  = db.Column(db.Text, default="[]")   # JSON list of unit objects
    created_by  = db.Column(db.String(36), db.ForeignKey("users.id"))
    is_active   = db.Column(db.Boolean, default=True)
    created_at  = db.Column(db.DateTime, default=datetime.utcnow)

    @property
    def units(self):
        return _json_get(self.units_json)

    @units.setter
    def units(self, val):
        self.units_json = _json_set(val)

    def to_dict(self):
        return {
            "_id": self.id, "name": self.name, "code": self.code,
            "department": self.department, "semester": self.semester,
            "credits": self.credits, "description": self.description,
            "units": self.units, "isActive": self.is_active,
            "createdAt": self.created_at.isoformat() if self.created_at else None,
        }


# ── Question ──────────────────────────────────────────────────────────────

class Question(db.Model):
    __tablename__ = "questions"

    id            = db.Column(db.String(36), primary_key=True)
    subject_id    = db.Column(db.String(36), db.ForeignKey("subjects.id"))
    subject_code  = db.Column(db.String(20), nullable=False)
    unit          = db.Column(db.Integer, nullable=False)
    topic         = db.Column(db.String(200), nullable=False)
    question_text = db.Column(db.Text, nullable=False)
    question_type = db.Column(db.String(30), nullable=False)  # MCQ|SHORT_ANSWER|…
    difficulty    = db.Column(db.String(10), nullable=False)   # EASY|MEDIUM|HARD
    blooms_level  = db.Column(db.String(20), nullable=False)
    marks         = db.Column(db.Integer, nullable=False, default=2)
    options_json  = db.Column(db.Text, default="[]")
    answer        = db.Column(db.Text)
    explanation   = db.Column(db.Text)
    tags_json     = db.Column(db.Text, default="[]")
    is_ai_generated = db.Column(db.Boolean, default=False)
    usage_count   = db.Column(db.Integer, default=0)
    created_by    = db.Column(db.String(36), db.ForeignKey("users.id"))
    is_active     = db.Column(db.Boolean, default=True)
    created_at    = db.Column(db.DateTime, default=datetime.utcnow)

    subject = db.relationship("Subject", backref="questions", lazy=True)

    @property
    def options(self):
        return _json_get(self.options_json)

    @options.setter
    def options(self, val):
        self.options_json = _json_set(val)

    @property
    def tags(self):
        return _json_get(self.tags_json)

    @tags.setter
    def tags(self, val):
        self.tags_json = _json_set(val)

    def to_dict(self):
        return {
            "_id": self.id, "subject": self.subject_id, "subjectCode": self.subject_code,
            "unit": self.unit, "topic": self.topic, "questionText": self.question_text,
            "questionType": self.question_type, "difficulty": self.difficulty,
            "bloomsLevel": self.blooms_level, "marks": self.marks,
            "options": self.options, "answer": self.answer,
            "explanation": self.explanation, "tags": self.tags,
            "isAIGenerated": self.is_ai_generated, "usageCount": self.usage_count,
            "isActive": self.is_active,
            "createdAt": self.created_at.isoformat() if self.created_at else None,
        }


# ── Paper ─────────────────────────────────────────────────────────────────

class Paper(db.Model):
    __tablename__ = "papers"

    id                   = db.Column(db.String(36), primary_key=True)
    title                = db.Column(db.String(300), nullable=False)
    subject_id           = db.Column(db.String(36), db.ForeignKey("subjects.id"))
    subject_code         = db.Column(db.String(20))
    exam_type            = db.Column(db.String(30), default="END_TERM")
    duration             = db.Column(db.Integer, default=180)
    total_marks          = db.Column(db.Integer, default=100)
    passing_marks        = db.Column(db.Integer)
    semester             = db.Column(db.Integer)
    year                 = db.Column(db.Integer, default=datetime.utcnow().year)
    instructions_json    = db.Column(db.Text, default="[]")
    sections_json        = db.Column(db.Text, default="[]")
    marks_distribution_json   = db.Column(db.Text, default="{}")
    blooms_distribution_json  = db.Column(db.Text, default="{}")
    generation_criteria_json  = db.Column(db.Text, default="{}")
    status               = db.Column(db.String(20), default="DRAFT")
    is_ai_generated      = db.Column(db.Boolean, default=False)
    created_by           = db.Column(db.String(36), db.ForeignKey("users.id"))
    approved_by          = db.Column(db.String(36), db.ForeignKey("users.id"))
    created_at           = db.Column(db.DateTime, default=datetime.utcnow)

    subject = db.relationship("Subject", backref="papers", lazy=True)

    @property
    def instructions(self):
        return _json_get(self.instructions_json)

    @instructions.setter
    def instructions(self, val):
        self.instructions_json = _json_set(val)

    @property
    def sections(self):
        return _json_get(self.sections_json)

    @sections.setter
    def sections(self, val):
        self.sections_json = _json_set(val)

    @property
    def marks_distribution(self):
        return _json_get(self.marks_distribution_json)

    @marks_distribution.setter
    def marks_distribution(self, val):
        self.marks_distribution_json = _json_set(val)

    @property
    def blooms_distribution(self):
        return _json_get(self.blooms_distribution_json)

    @blooms_distribution.setter
    def blooms_distribution(self, val):
        self.blooms_distribution_json = _json_set(val)

    def to_dict(self, hydrate_questions=False):
        sections = self.sections
        if hydrate_questions:
            for sec in sections:
                hydrated_qs = []
                for qi in sec.get("questions", []):
                    qid = qi.get("question") if isinstance(qi.get("question"), str) else qi.get("question", {}).get("_id", "")
                    q_obj = Question.query.get(qid) if qid else None
                    hydrated_qs.append({
                        **qi,
                        "question": q_obj.to_dict() if q_obj else qi.get("question"),
                    })
                sec["questions"] = hydrated_qs

        subject_info = None
        if self.subject:
            subject_info = {"_id": self.subject.id, "name": self.subject.name, "code": self.subject.code}

        return {
            "_id": self.id, "title": self.title,
            "subject": subject_info or self.subject_id,
            "subjectCode": self.subject_code,
            "subjectInfo": subject_info,
            "examType": self.exam_type, "duration": self.duration,
            "totalMarks": self.total_marks, "passingMarks": self.passing_marks,
            "semester": self.semester, "year": self.year,
            "instructions": self.instructions, "sections": sections,
            "marksDistribution": self.marks_distribution,
            "bloomsDistribution": self.blooms_distribution,
            "status": self.status, "isAIGenerated": self.is_ai_generated,
            "createdAt": self.created_at.isoformat() if self.created_at else None,
        }
