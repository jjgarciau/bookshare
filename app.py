from flask import Flask
from dotenv import load_dotenv
import os

from bookshare_api.database import init_engine, db_session_middleware
from bookshare_api.routes.catalogo import bp as catalogo_bp
from bookshare_api.routes.libros import bp as libros_bp
from bookshare_api.routes.resenas import bp as resenas_bp
from bookshare_api.routes.clubes import bp as clubes_bp
from bookshare_api.routes.intercambios import bp as intercambios_bp
from bookshare_api.routes.ordenes import bp as ordenes_bp
from bookshare_api.routes.reportes import bp as reportes_bp
from bookshare_api.utils import json_success

def create_app():
    load_dotenv()
    app = Flask(__name__)

    # Database engine (SQLAlchemy Core)
    init_engine(
        host=os.getenv("DB_HOST", "localhost"),
        port=int(os.getenv("DB_PORT", "3306")),
        user=os.getenv("DB_USER", "root"),
        password=os.getenv("DB_PASSWORD", "root"),
        db=os.getenv("DB_NAME", "bookshare"),
    )

    # Attach DB session middleware (opens connection per request)
    app.before_request(db_session_middleware)
    app.after_request(db_session_middleware)

    # Blueprints
    app.register_blueprint(catalogo_bp, url_prefix="/api/catalogo")
    app.register_blueprint(libros_bp, url_prefix="/api/libros")
    app.register_blueprint(resenas_bp, url_prefix="/api/resenas")
    app.register_blueprint(clubes_bp, url_prefix="/api/clubes")
    app.register_blueprint(intercambios_bp, url_prefix="/api/intercambios")
    app.register_blueprint(ordenes_bp, url_prefix="/api/ordenes")
    app.register_blueprint(reportes_bp, url_prefix="/api/reportes")

    @app.get("/api/health")
    def health():
        return json_success({"status": "ok"})

    return app

if __name__ == "__main__":
    app = create_app()
    port = int(os.getenv("PORT", "8000"))
    app.run(host="0.0.0.0", port=port)
