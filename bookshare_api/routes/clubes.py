from flask import Blueprint
from sqlalchemy import text
from bookshare_api.database import get_conn
from bookshare_api.utils import json_success, row_to_dict

bp = Blueprint("clubes", __name__)

@bp.get("/activos")
def clubes_activos_con_miembros():
    """
    6) Listar los clubes de lectura activos y sus miembros.
       Devuelve una lista de clubes con arreglo de miembros.
    """
    conn = get_conn()
    q = text("""
        SELECT c.id_club, c.nombre AS club, c.fecha_creacion, c.estado,
               u.id_usuario, u.nombre AS miembro, u.ciudad
        FROM club_lectura c
        LEFT JOIN club_miembro cm ON cm.id_club = c.id_club
        LEFT JOIN usuario u ON u.id_usuario = cm.id_usuario
        WHERE c.estado = 'ACTIVO'
        ORDER BY c.nombre ASC, u.nombre ASC;
    """)
    rows = [row_to_dict(row) for row in conn.execute(q).all()]

    # Agrupar por club
    clubes = {}
    for row in rows:
        print(row)
        cid = row["id_club"]
        if cid not in clubes:
            clubes[cid] = {
                "id_club": cid,
                "nombre": row["club"],
                "fecha_creacion": row["fecha_creacion"],
                "estado": row["estado"],
                "miembros": []
            }
        if row["id_usuario"] is not None:
            clubes[cid]["miembros"].append({
                "id_usuario": row["id_usuario"],
                "nombre": row["miembro"],
                "ciudad": row["ciudad"]
            })

    return json_success(list(clubes.values()))
