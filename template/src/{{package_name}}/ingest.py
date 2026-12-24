"""Loads source data into the `raw` schema, unchanged. Cleaning happens in `transform/`."""

import csv
from collections.abc import Iterator
from datetime import UTC, datetime
from decimal import Decimal
from pathlib import Path
from typing import Any, Literal

import dlt
from pydantic import AwareDatetime, BaseModel, ConfigDict, Field

RAW_SCHEMA = "raw"
START = datetime(2000, 1, 1, tzinfo=UTC)


class Row(BaseModel):
    # An unexpected column stops the load, so you hear about changes at the source.
    model_config = ConfigDict(extra="forbid")


class Customer(Row):
    id: int
    name: str
    country: str
    updated_at: AwareDatetime


class Order(Row):
    id: int
    customer_id: int
    status: Literal["placed", "completed", "cancelled"]
    amount: Decimal = Field(ge=0, max_digits=12, decimal_places=2)
    ordered_at: AwareDatetime
    updated_at: AwareDatetime


def read_rows(path: Path, model: type[Row]) -> Iterator[dict[str, Any]]:
    with path.open(newline="", encoding="utf-8") as file:
        for row in csv.DictReader(file):
            yield model.model_validate(row).model_dump()


def table(name: str, model: type[Row], source_dir: Path) -> Any:
    """Load only rows that changed since the last run, and update rows that already exist."""

    @dlt.resource(
        name=name,
        primary_key="id",
        write_disposition="merge",
        incremental=dlt.sources.incremental("updated_at", initial_value=START),
    )
    def rows() -> Iterator[dict[str, Any]]:
        yield from read_rows(source_dir / f"{name}.csv", model)

    return rows()


def ingest(source_dir: Path, warehouse: Path) -> dict[str, int]:
    """Load every table in one step, and return how many rows were new or changed."""
    dlt.config["runtime.dlthub_telemetry"] = False
    pipeline = dlt.pipeline(
        "ingest",
        destination=dlt.destinations.duckdb(str(warehouse)),
        dataset_name=RAW_SCHEMA,
        # Only a cache. The position of the last run is stored in the warehouse itself.
        pipelines_dir=str(warehouse.parent / ".dlt-cache"),
    )
    models = {"customers": Customer, "orders": Order}
    pipeline.run([table(name, model, source_dir) for name, model in models.items()])
    trace = pipeline.last_trace
    normalize = trace.last_normalize_info if trace else None
    counts = normalize.row_counts if normalize else {}
    return {name: counts.get(name, 0) for name in models}
