from datetime import timezone

from .extensions import db


def serialize_datetime(value):
    """Converte um datetime armazenado em UTC para o formato ISO 8601 com Z."""
    if value.tzinfo is None:
        value = value.replace(tzinfo=timezone.utc)
    else:
        value = value.astimezone(timezone.utc)

    return value.isoformat(timespec="seconds").replace("+00:00", "Z")


class Meal(db.Model):
    __tablename__ = "meals"

    id = db.Column(db.Integer, primary_key=True)
    name = db.Column(db.String(120), nullable=False)
    description = db.Column(db.Text, nullable=False, default="")
    date_time = db.Column(db.DateTime, nullable=False, index=True)
    is_diet = db.Column(db.Boolean, nullable=False, default=False)
    created_at = db.Column(db.DateTime, nullable=False, server_default=db.func.current_timestamp())

    def to_dict(self):
        return {
            "id": self.id,
            "name": self.name,
            "description": self.description,
            "date_time": serialize_datetime(self.date_time),
            "is_diet": self.is_diet,
            "created_at": serialize_datetime(self.created_at),
        }
