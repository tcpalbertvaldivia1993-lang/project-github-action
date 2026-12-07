"""Convierte la respuesta JSON de la API en filas listas para la base de datos."""

from dataclasses import dataclass
from datetime import date, datetime


@dataclass(frozen=True)
class ModelRow:
    model_id: str
    author: str | None
    pipeline_tag: str | None
    library_name: str | None
    created_at: datetime | None
    last_modified: datetime | None


@dataclass(frozen=True)
class SnapshotRow:
    snapshot_date: date
    model_id: str
    rank: int
    downloads: int
    likes: int


def _parse_ts(value: str | None) -> datetime | None:
    if not value:
        return None
    return datetime.fromisoformat(value.replace("Z", "+00:00"))


def to_rows(models: list[dict], snapshot_date: date) -> tuple[list[ModelRow], list[SnapshotRow]]:
    """Normaliza los modelos. Ignora entradas sin `id` y duplicados (se queda con el primero)."""
    model_rows: list[ModelRow] = []
    snapshot_rows: list[SnapshotRow] = []
    seen: set[str] = set()
    for item in models:
        model_id = item.get("id") or item.get("modelId")
        if not model_id or model_id in seen:
            continue
        seen.add(model_id)
        model_rows.append(
            ModelRow(
                model_id=model_id,
                author=item.get("author") or (model_id.split("/")[0] if "/" in model_id else None),
                pipeline_tag=item.get("pipeline_tag"),
                library_name=item.get("library_name"),
                created_at=_parse_ts(item.get("createdAt")),
                last_modified=_parse_ts(item.get("lastModified")),
            )
        )
        snapshot_rows.append(
            SnapshotRow(
                snapshot_date=snapshot_date,
                model_id=model_id,
                rank=len(snapshot_rows) + 1,
                downloads=int(item.get("downloads") or 0),
                likes=int(item.get("likes") or 0),
            )
        )
    return model_rows, snapshot_rows
