from datetime import datetime, timezone

from flask import Blueprint, jsonify, request

from .extensions import db
from .models import Meal

meals_bp = Blueprint("meals", __name__)

ALLOWED_FIELDS = {"name", "description", "date_time", "is_diet"}
REQUIRED_FIELDS = ALLOWED_FIELDS


def parse_date_time(value):
    """Lê ISO 8601 e normaliza a data para UTC antes de salvar no SQLite."""
    if not isinstance(value, str) or not value.strip():
        raise ValueError("O campo date_time deve ser uma data/hora no formato ISO 8601.")

    normalized = value.strip()
    if normalized.endswith("Z"):
        normalized = normalized[:-1] + "+00:00"

    try:
        parsed = datetime.fromisoformat(normalized)
    except ValueError as error:
        raise ValueError("Data/hora inválida. Use o formato ISO 8601, por exemplo 2026-12-07T12:30:00-03:00.") from error

    if parsed.tzinfo is None:
        parsed = parsed.replace(tzinfo=timezone.utc)
    else:
        parsed = parsed.astimezone(timezone.utc)

    return parsed.replace(tzinfo=None)


def validate_payload(data, partial=False):
    if not isinstance(data, dict):
        return None, "Envie os dados da refeição em um objeto JSON."

    unknown_fields = set(data) - ALLOWED_FIELDS
    if unknown_fields:
        return None, "Campo(s) não reconhecido(s): " + ", ".join(sorted(unknown_fields)) + "."

    if not partial:
        missing_fields = REQUIRED_FIELDS - set(data)
        if missing_fields:
            return None, "Campo(s) obrigatório(s) ausente(s): " + ", ".join(sorted(missing_fields)) + "."

    if partial and not data:
        return None, "Envie pelo menos um campo para atualizar."

    validated = {}

    if "name" in data:
        if not isinstance(data["name"], str) or not data["name"].strip():
            return None, "O nome da refeição é obrigatório."
        if len(data["name"].strip()) > 120:
            return None, "O nome deve ter no máximo 120 caracteres."
        validated["name"] = data["name"].strip()

    if "description" in data:
        if not isinstance(data["description"], str):
            return None, "A descrição deve ser um texto."
        validated["description"] = data["description"].strip()

    if "date_time" in data:
        try:
            validated["date_time"] = parse_date_time(data["date_time"])
        except ValueError as error:
            return None, str(error)

    if "is_diet" in data:
        if not isinstance(data["is_diet"], bool):
            return None, "O campo is_diet deve ser booleano (true ou false)."
        validated["is_diet"] = data["is_diet"]

    return validated, None


def get_json_body():
    if not request.is_json:
        return None
    return request.get_json(silent=True)


@meals_bp.get("/meals")
def list_meals():
    meals = Meal.query.order_by(Meal.date_time.desc(), Meal.id.desc()).all()
    return jsonify([meal.to_dict() for meal in meals]), 200


@meals_bp.post("/meals")
def create_meal():
    payload, error = validate_payload(get_json_body())
    if error:
        return jsonify({"message": error}), 400

    meal = Meal(**payload)
    db.session.add(meal)
    db.session.commit()

    return jsonify(meal.to_dict()), 201


@meals_bp.get("/meals/<int:meal_id>")
def get_meal(meal_id):
    meal = db.session.get(Meal, meal_id)
    if meal is None:
        return jsonify({"message": "Refeição não encontrada."}), 404

    return jsonify(meal.to_dict()), 200


@meals_bp.put("/meals/<int:meal_id>")
def replace_meal(meal_id):
    meal = db.session.get(Meal, meal_id)
    if meal is None:
        return jsonify({"message": "Refeição não encontrada."}), 404

    payload, error = validate_payload(get_json_body())
    if error:
        return jsonify({"message": error}), 400

    for field, value in payload.items():
        setattr(meal, field, value)

    db.session.commit()
    return jsonify(meal.to_dict()), 200


@meals_bp.patch("/meals/<int:meal_id>")
def update_meal(meal_id):
    meal = db.session.get(Meal, meal_id)
    if meal is None:
        return jsonify({"message": "Refeição não encontrada."}), 404

    payload, error = validate_payload(get_json_body(), partial=True)
    if error:
        return jsonify({"message": error}), 400

    for field, value in payload.items():
        setattr(meal, field, value)

    db.session.commit()
    return jsonify(meal.to_dict()), 200


@meals_bp.delete("/meals/<int:meal_id>")
def delete_meal(meal_id):
    meal = db.session.get(Meal, meal_id)
    if meal is None:
        return jsonify({"message": "Refeição não encontrada."}), 404

    db.session.delete(meal)
    db.session.commit()

    return jsonify({"message": "Refeição removida com sucesso.", "id": meal_id}), 200
