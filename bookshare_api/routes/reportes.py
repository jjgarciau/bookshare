from flask import Blueprint, request
from sqlalchemy import text
from bookshare_api.database import get_conn
from bookshare_api.utils import json_success, row_to_dict, json_error

bp = Blueprint("reportes", __name__)

@bp.get("/top-rated")
def top_rated():
    """
    12) Consulta adicional: Ranking de libros (obras) mejor valorados,
        con al menos :min_resenas reseñas (por ejemplar) sumadas a nivel de libro (id_libro).
        ?min_resenas=2&limit=10
    """
    try:
        min_resenas = int(request.args.get("min_resenas", 2))
        limit = int(request.args.get("limit", 10))
    except ValueError:
        return json_error("Parámetros inválidos", 400)

    conn = get_conn()
    q = text("""
        SELECT l.id_libro, o.titulo, o.autor, o.isbn,
               ROUND(AVG(r.calificacion), 2) AS promedio, COUNT(*) AS total_resenas
        FROM libro l
        JOIN obra o ON o.isbn = l.isbn
        JOIN resena r ON r.id_libro = l.id_libro
        GROUP BY l.id_libro, o.titulo, o.autor, o.isbn
        HAVING COUNT(*) >= :min_resenas
        ORDER BY promedio DESC, total_resenas DESC, o.titulo ASC
        LIMIT :limit;
    """)
    rows = conn.execute(q, {"min_resenas": min_resenas, "limit": limit}).all()
    return json_success([row_to_dict(r) for r in rows])
