from flask import jsonify
from datetime import datetime, date
from decimal import Decimal
from typing import Any

def _coerce(obj: Any):
    if isinstance(obj, (datetime, date)):
        return obj.isoformat()
    if isinstance(obj, Decimal):
        return float(obj)
    return obj

def json_success(data, **meta):
    payload = {"ok": True, "data": data}
    if meta:
        payload["meta"] = meta
    return jsonify(payload)

def json_error(message, status=400, **meta):
    payload = {"ok": False, "error": {"message": message}}
    if meta:
        payload["error"].update(meta)
    resp = jsonify(payload)
    resp.status_code = status
    return resp

def row_to_dict(row):
    # row is a sqlalchemy RowMapping
    return {k: _coerce(v) for k, v in row._mapping.items()}
