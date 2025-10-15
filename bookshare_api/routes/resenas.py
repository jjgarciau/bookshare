from flask import Blueprint, request
from sqlalchemy import text
from bookshare_api.database import get_conn
from bookshare_api.utils import json_success, row_to_dict

bp = Blueprint("resenas", __name__)

@bp.get("/top-usuarios")
def top_usuarios_resenas():
    """
    9) Listar los usuarios que han hecho más reseñas en el catálogo.
       Incluye reseñas raíz y respuestas.
       ?limit=10
    """
    limit = int(request.args.get("limit", 10))
    conn = get_conn()
    q = text("""
        SELECT u.id_usuario, u.nombre, u.ciudad, COUNT(*) AS total_resenas
        FROM resena r
        JOIN usuario u ON u.id_usuario = r.id_usuario
        GROUP BY u.id_usuario, u.nombre, u.ciudad
        ORDER BY total_resenas DESC, u.nombre ASC
        LIMIT :limit;
    """)
    rows = conn.execute(q, {"limit": limit}).all()
    return json_success([row_to_dict(r) for r in rows])
