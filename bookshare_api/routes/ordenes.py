from flask import Blueprint, request
from sqlalchemy import text, bindparam
from bookshare_api.database import get_conn
from bookshare_api.utils import json_success, json_error, row_to_dict

bp = Blueprint("ordenes", __name__)

@bp.get("")
def listar_ordenes_usuario():
    """
    8) Listar las órdenes de compra de un usuario (comprador), indicando estado y líneas.
       ?usuario_id=3
    """
    try:
        usuario_id = int(request.args.get("usuario_id", ""))
    except ValueError:
        return json_error("Parámetro 'usuario_id' inválido.", 400)

    conn = get_conn()
    # Traer encabezados
    qh = text("""
        SELECT o.id_orden, o.fecha, o.estado, o.total,
               u.id_usuario AS comprador_id, u.nombre AS comprador
        FROM orden_compra o
        JOIN usuario u ON u.id_usuario = o.id_usuario_comprador
        WHERE o.id_usuario_comprador = :uid
        ORDER BY o.fecha DESC, o.id_orden DESC;
    """)
    headers = [row_to_dict(r) for r in conn.execute(qh, {"uid": usuario_id}).all()]

    if not headers:
        return json_success([])

    # Detalles
    qd = text("""
        SELECT d.id_orden, d.id_libro, d.id_usuario_vendedor AS vendedor_id,
               v.nombre AS vendedor,
               o2.titulo, o2.autor, o2.isbn,
               d.cantidad, d.precio_unitario
        FROM orden_detalle d
        JOIN usuario v ON v.id_usuario = d.id_usuario_vendedor
        JOIN libro l ON l.id_libro = d.id_libro
        JOIN obra o2 ON o2.isbn = l.isbn
        WHERE d.id_orden IN :ordenes
        ORDER BY d.id_orden ASC, o2.titulo ASC;
    """).bindparams(bindparam("ordenes", expanding=True))
    orden_ids = tuple(h["id_orden"] for h in headers)
    details = [row_to_dict(r) for r in conn.execute(qd, {"ordenes": orden_ids}).all()]

    # Agrupar
    by_order = {h["id_orden"]: {**h, "items": []} for h in headers}
    for d in details:
        by_order[d["id_orden"]]["items"].append({
            "id_libro": d["id_libro"],
            "isbn": d["isbn"],
            "titulo": d["titulo"],
            "autor": d["autor"],
            "vendedor_id": d["vendedor_id"],
            "vendedor": d["vendedor"],
            "cantidad": d["cantidad"],
            "precio_unitario": d["precio_unitario"]
        })

    return json_success(list(by_order.values()))
