from flask import Blueprint, request
from sqlalchemy import text
from bookshare_api.database import get_conn
from bookshare_api.utils import json_success, json_error, row_to_dict

bp = Blueprint("libros", __name__)

@bp.get("/buscar")
def buscar_libros():
    """
    3) Buscar libros por título, autores, resumen, etc.
       Usa FULLTEXT de 'obra' si hay término q, con fallback a LIKE.
       También acepta filtros opcionales por autor y titulo exactos.
       Ej: /api/libros/buscar?q=Sherlock
    """
    qterm = request.args.get("q", "").strip()
    autor = request.args.get("autor")
    titulo = request.args.get("titulo")

    conn = get_conn()

    if qterm:
        sql = text("""
          SELECT o.isbn, o.titulo, o.autor, o.resumen,
                 COUNT(DISTINCT l.id_libro) AS ejemplares_disponibles
          FROM obra o
          LEFT JOIN libro l ON l.isbn = o.isbn AND l.estado_propiedad IN ('DISPONIBLE','INTERCAMBIO')
          WHERE MATCH(o.titulo, o.autor, o.resumen) AGAINST (:qterm IN BOOLEAN MODE)
          GROUP BY o.isbn, o.titulo, o.autor, o.resumen
          ORDER BY o.titulo ASC;
        """)
        rows = conn.execute(sql, {"qterm": qterm}).all()
    else:
        # Fallback simple: si no hay q, use autor/titulo si presentes
        sql = """
          SELECT o.isbn, o.titulo, o.autor, o.resumen,
                 COUNT(DISTINCT l.id_libro) AS ejemplares_disponibles
          FROM obra o
          LEFT JOIN libro l ON l.isbn = o.isbn AND l.estado_propiedad IN ('DISPONIBLE','INTERCAMBIO')
        """
        where = []
        params = {}
        if autor:
            where.append("o.autor LIKE :autor")
            params["autor"] = f"%{autor}%"
        if titulo:
            where.append("o.titulo LIKE :titulo")
            params["titulo"] = f"%{titulo}%"
        if where:
            sql += " WHERE " + " AND ".join(where)
        sql += " GROUP BY o.isbn, o.titulo, o.autor, o.resumen ORDER BY o.titulo ASC;"
        rows = conn.execute(text(sql), params).all()

    return json_success([row_to_dict(r) for r in rows])

@bp.get("/<int:id_libro>/resenas/buscar")
def buscar_resenas_en_libro(id_libro: int):
    """
    4) Buscar reseñas dentro de un libro (FULLTEXT en comentario).
       Ej: /api/libros/2/resenas/buscar?q=maestra
    """
    qterm = request.args.get("q", "").strip()
    if not qterm:
        return json_error("Parámetro 'q' es requerido.", 400)

    conn = get_conn()
    sql = text("""
        SELECT r.id_resena, r.id_usuario, u.nombre as usuario, r.calificacion, r.comentario, r.fecha
        FROM resena r
        JOIN usuario u ON u.id_usuario = r.id_usuario
        WHERE r.id_libro = :id_libro
          AND MATCH(r.comentario) AGAINST (:qterm IN BOOLEAN MODE)
        ORDER BY r.fecha DESC;
    """)
    rows = conn.execute(sql, {"id_libro": id_libro, "qterm": qterm}).all()
    return json_success([row_to_dict(r) for r in rows])

@bp.get("/<int:id_libro>/resenas")
def listar_resenas_de_libro(id_libro: int):
    """
    5) Listar todas las reseñas de un libro dado con su calificación promedio.
       Devuelve: { promedio, cantidad, reseñas: [...] }
    """
    conn = get_conn()
    # Datos de reseñas
    q_reviews = text("""
        SELECT r.id_resena, r.id_resena_padre, r.id_usuario, u.nombre AS usuario,
               r.calificacion, r.comentario, r.fecha
        FROM resena r
        JOIN usuario u ON u.id_usuario = r.id_usuario
        WHERE r.id_libro = :id_libro
        ORDER BY r.fecha DESC, r.id_resena DESC;
    """)
    rows = conn.execute(q_reviews, {"id_libro": id_libro}).all()

    # Promedio
    q_avg = text("""
        SELECT AVG(r.calificacion) AS promedio, COUNT(*) AS cantidad
        FROM resena r
        WHERE r.id_libro = :id_libro;
    """)
    avg_row = conn.execute(q_avg, {"id_libro": id_libro}).one()
    meta = row_to_dict(avg_row)

    return json_success({
        "promedio": meta.get("promedio"),
        "cantidad": meta.get("cantidad"),
        "reseñas": [row_to_dict(r) for r in rows]
    })
