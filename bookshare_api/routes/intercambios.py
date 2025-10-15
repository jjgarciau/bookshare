from flask import Blueprint, request
from sqlalchemy import text
from bookshare_api.database import get_conn
from bookshare_api.utils import json_success, json_error, row_to_dict

bp = Blueprint("intercambios", __name__)

@bp.get("/pendientes")
def pendientes_recibidos():
    """
    7) Listar las propuestas de intercambio pendientes que ha recibido un usuario.
       ?usuario_receptor_id=3
    """
    try:
        uid = int(request.args.get("usuario_receptor_id", ""))
    except ValueError:
        return json_error("Parámetro 'usuario_receptor_id' inválido.", 400)

    conn = get_conn()
    q = text("""
        SELECT i.id_intercambio, i.fecha_solicitud, i.estado, i.comentario,
               ofre.id_libro AS id_libro_ofrecido, o1.titulo AS titulo_ofrecido, o1.autor AS autor_ofrecido,
               soli.id_libro AS id_libro_solicitado, o2.titulo AS titulo_solicitado, o2.autor AS autor_solicitado,
               usol.id_usuario AS solicitante_id, usol.nombre AS solicitante,
               urec.id_usuario AS receptor_id, urec.nombre AS receptor
        FROM intercambio i
        JOIN libro ofre ON ofre.id_libro = i.id_libro_ofrecido
        JOIN obra  o1   ON o1.isbn = ofre.isbn
        JOIN libro soli ON soli.id_libro = i.id_libro_solicitado
        JOIN obra  o2   ON o2.isbn = soli.isbn
        JOIN usuario usol ON usol.id_usuario = i.id_usuario_solicitante
        JOIN usuario urec ON urec.id_usuario = i.id_usuario_receptor
        WHERE i.estado = 'PENDIENTE' AND i.id_usuario_receptor = :uid
        ORDER BY i.fecha_solicitud DESC;
    """)
    rows = conn.execute(q, {"uid": uid}).all()
    return json_success([row_to_dict(r) for r in rows])

@bp.get("/top-libros")
def top_libros_intercambiados():
    """
    10) Listar los libros más intercambiados en un rango de fechas.
        Cuenta intercambios ACEPTADOS entre :desde y :hasta (inclusive).
        ?desde=2025-09-01&hasta=2025-10-31&limit=10
    """
    desde = request.args.get("desde")
    hasta = request.args.get("hasta")
    limit = int(request.args.get("limit", 10))

    if not (desde and hasta):
        return json_error("Parámetros 'desde' y 'hasta' son requeridos (YYYY-MM-DD).", 400)

    conn = get_conn()
    q = text("""
        WITH participaciones AS (
          SELECT i.id_intercambio, i.fecha_solicitud, lo.id_libro, o.titulo, o.autor
          FROM intercambio i
          JOIN libro lo ON lo.id_libro = i.id_libro_ofrecido
          JOIN obra  o  ON o.isbn = lo.isbn
          WHERE i.estado = 'ACEPTADO'
            AND DATE(i.fecha_solicitud) BETWEEN :desde AND :hasta
          UNION ALL
          SELECT i.id_intercambio, i.fecha_solicitud, ls.id_libro, o.titulo, o.autor
          FROM intercambio i
          JOIN libro ls ON ls.id_libro = i.id_libro_solicitado
          JOIN obra  o  ON o.isbn = ls.isbn
          WHERE i.estado = 'ACEPTADO'
            AND DATE(i.fecha_solicitud) BETWEEN :desde AND :hasta
        )
        SELECT p.id_libro, p.titulo, p.autor, COUNT(*) AS veces
        FROM participaciones p
        GROUP BY p.id_libro, p.titulo, p.autor
        ORDER BY veces DESC, p.titulo ASC
        LIMIT :limit;
    """)
    rows = conn.execute(q, {"desde": desde, "hasta": hasta, "limit": limit}).all()
    return json_success([row_to_dict(r) for r in rows])
