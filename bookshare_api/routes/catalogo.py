from flask import Blueprint, request
from sqlalchemy import text
from bookshare_api.database import get_conn
from bookshare_api.utils import json_success, json_error, row_to_dict

bp = Blueprint("catalogo", __name__)

@bp.get("/publicados")
def publicados():
    """
    1) Listar todos los libros publicados en el catálogo ordenados por título (solo activos).
    """
    conn = get_conn()
    q = text("""
        SELECT l.estado_propiedad, o.isbn, o.titulo, o.autor, 
                u.nombre AS vendedor, u.ciudad
        FROM catalogo c
        JOIN libro l ON l.id_libro = c.id_libro
        JOIN obra o  ON o.isbn = l.isbn
        JOIN usuario u ON u.id_usuario = c.id_usuario_publicador
        WHERE c.activo = 1
        ORDER BY o.titulo ASC;
    """)
    rows = conn.execute(q).all()
    return json_success([row_to_dict(row) for row in rows])

@bp.get("/intercambio")
def intercambio_en_ciudad():
    """
    2) Listar todos los libros disponibles para intercambio en una ciudad específica.
    ?ciudad=Medellín
    """
    ciudad = request.args.get("ciudad")
    if not ciudad:
        return json_error("Parámetro 'ciudad' es requerido.", 400)
    conn = get_conn()
    q = text("""
        SELECT l.id_libro, o.titulo, o.autor, o.isbn,
               up.id_usuario AS id_propietario, up.nombre AS propietario, up.ciudad
        FROM catalogo c
        JOIN libro l ON l.id_libro = c.id_libro
        JOIN obra o  ON o.isbn = l.isbn
        JOIN usuario up ON up.id_usuario = l.id_usuario_propietario
        WHERE c.activo = 1
          AND c.modalidad = 'INTERCAMBIO'
          AND up.ciudad = :ciudad
          AND l.estado_propiedad IN ('DISPONIBLE','INTERCAMBIO')
        ORDER BY o.titulo ASC;
    """)
    rows = conn.execute(q, {"ciudad": ciudad}).all()
    return json_success([row_to_dict(r) for r in rows])

@bp.get("/venta")
def venta_rango_precios():
    """
    11) Listar los libros en venta dentro de un rango de precios.
    ?min=50000&max=150000
    """
    try:
        min_p = float(request.args.get("min", 0))
        max_p = float(request.args.get("max", 999999999))
    except ValueError:
        return json_error("Parámetros 'min' y 'max' deben ser numéricos.", 400)

    conn = get_conn()
    q = text("""
        SELECT c.id_catalogo, c.precio, l.id_libro, o.titulo, o.autor, o.isbn,
               u.id_usuario AS id_vendedor, u.nombre AS vendedor, u.ciudad
        FROM catalogo c
        JOIN libro l ON l.id_libro = c.id_libro
        JOIN obra o  ON o.isbn = l.isbn
        JOIN usuario u ON u.id_usuario = c.id_usuario_publicador
        WHERE c.activo = 1
          AND c.modalidad = 'VENTA'
          AND c.precio BETWEEN :min_p AND :max_p
        ORDER BY c.precio ASC, o.titulo ASC;
    """)
    rows = conn.execute(q, {"min_p": min_p, "max_p": max_p}).all()
    return json_success([row_to_dict(r) for r in rows])
