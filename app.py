"""
AI-Powered Question Paper Generator — Flask Backend
Run:  python app.py
API:  eXcLh2od80OuSWkLOr_n1u6Y6iKCpDAadqBw293z6NHQ
"""

import os
from dotenv import load_dotenv
load_dotenv()

from flask import Flask
from flask_cors import CORS
from flask_jwt_extended import JWTManager

from extensions import db, bcrypt
from routes.auth     import auth_bp
from routes.subjects import subjects_bp
from routes.questions import questions_bp
from routes.papers   import papers_bp
from routes.generate import generate_bp
from routes.export_routes import export_bp
from routes.dashboard import dashboard_bp
from routes.users    import users_bp

def create_app():
    app = Flask(__name__)
    
    @app.route("/")
    def home():
        return """
        <h1>AI-Powered Question Paper Generator</h1>
        <p>Welcome to the Dashboard</p>
        """
    # ── Config ────────────────────────────────────────────────────────────
    app.config["SECRET_KEY"]               = os.getenv("JWT_SECRET", "dev-secret-change-me")
    app.config["JWT_SECRET_KEY"]           = os.getenv("JWT_SECRET", "dev-secret-change-me")
    app.config["JWT_ACCESS_TOKEN_EXPIRES"] = False          # use 7-day in prod
    app.config["SQLALCHEMY_DATABASE_URI"]  = os.getenv(
        "DATABASE_URL", "sqlite:///qpgenerator.db"
    )
    app.config["SQLALCHEMY_TRACK_MODIFICATIONS"] = False

    # ── Extensions ────────────────────────────────────────────────────────
    db.init_app(app)
    bcrypt.init_app(app)
    JWTManager(app)
    CORS(app, origins=[os.getenv("CLIENT_URL", "http://localhost:3000")],
         supports_credentials=True)

    # ── Ensure export dirs ────────────────────────────────────────────────
    for d in ("exports", "uploads"):
        os.makedirs(d, exist_ok=True)

    # ── Static exports ────────────────────────────────────────────────────
    from flask import send_from_directory
    @app.route("/exports/<path:filename>")
    def serve_export(filename):
        return send_from_directory("exports", filename)

    # ── Register blueprints ───────────────────────────────────────────────
    app.register_blueprint(auth_bp,      url_prefix="/api/auth")
    app.register_blueprint(users_bp,     url_prefix="/api/users")
    app.register_blueprint(subjects_bp,  url_prefix="/api/subjects")
    app.register_blueprint(questions_bp, url_prefix="/api/questions")
    app.register_blueprint(papers_bp,    url_prefix="/api/papers")
    app.register_blueprint(generate_bp,  url_prefix="/api/generate")
    app.register_blueprint(export_bp,    url_prefix="/api/export")
    app.register_blueprint(dashboard_bp, url_prefix="/api/dashboard")

    # ── Error handlers ────────────────────────────────────────────────────
    @app.errorhandler(404)
    def not_found(e):
        return {"success": False, "message": "Not found"}, 404

    @app.errorhandler(500)
    def server_error(e):
        return {"success": False, "message": str(e)}, 500

    # ── Create tables + seed demo data ────────────────────────────────────
    with app.app_context():
        db.create_all()
        from seed import seed_demo_data
        seed_demo_data()
@app.route("/")
def home():
    return """
    <h1>AI-Powered Question Paper Generator</h1>
    <p>Backend API is running.</p>
    """
    return app
    # ── Config ────────────────────────────────────────────────────────────
    app.config["SECRET_KEY"]               = os.getenv("JWT_SECRET", "dev-secret-change-me")
    app.config["JWT_SECRET_KEY"]           = os.getenv("JWT_SECRET", "dev-secret-change-me")
    app.config["JWT_ACCESS_TOKEN_EXPIRES"] = False          # use 7-day in prod
    app.config["SQLALCHEMY_DATABASE_URI"]  = os.getenv(
        "DATABASE_URL", "sqlite:///qpgenerator.db"
    )
    app.config["SQLALCHEMY_TRACK_MODIFICATIONS"] = False

    # ── Extensions ────────────────────────────────────────────────────────
    db.init_app(app)
    bcrypt.init_app(app)
    JWTManager(app)
    CORS(app, origins=[os.getenv("CLIENT_URL", "http://localhost:3000")],
         supports_credentials=True)

    # ── Ensure export dirs ────────────────────────────────────────────────
    for d in ("exports", "uploads"):
        os.makedirs(d, exist_ok=True)

    # ── Static exports ────────────────────────────────────────────────────
    from flask import send_from_directory
    @app.route("/exports/<path:filename>")
    def serve_export(filename):
        return send_from_directory("exports", filename)

    # ── Register blueprints ───────────────────────────────────────────────
    app.register_blueprint(auth_bp,      url_prefix="/api/auth")
    app.register_blueprint(users_bp,     url_prefix="/api/users")
    app.register_blueprint(subjects_bp,  url_prefix="/api/subjects")
    app.register_blueprint(questions_bp, url_prefix="/api/questions")
    app.register_blueprint(papers_bp,    url_prefix="/api/papers")
    app.register_blueprint(generate_bp,  url_prefix="/api/generate")
    app.register_blueprint(export_bp,    url_prefix="/api/export")
    app.register_blueprint(dashboard_bp, url_prefix="/api/dashboard")

    # ── Error handlers ────────────────────────────────────────────────────
    @app.errorhandler(404)
    def not_found(e):
        return {"success": False, "message": "Not found"}, 404

    @app.errorhandler(500)
    def server_error(e):
        return {"success": False, "message": str(e)}, 500

    # ── Create tables + seed demo data ────────────────────────────────────
    with app.app_context():
        db.create_all()
        from seed import seed_demo_data
        seed_demo_data()

    return app


if __name__ == "__main__":
    app = create_app()
    port = int(os.getenv("PORT", 5000))
    print(f"🚀 Flask server running on http://localhost:{port}")
    print(f"📖 React frontend: http://localhost:3000  (run: cd client && npm start)")
    app.run(host="0.0.0.0", port=port, debug=os.getenv("NODE_ENV") != "production")
