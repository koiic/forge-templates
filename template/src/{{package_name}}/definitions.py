"""What Dagster runs: load the raw tables, then build and test the dbt models on top."""

import os
from collections.abc import Iterator
from typing import Any

import dagster as dg
from dagster_dbt import DbtCliResource, DbtProject, dbt_assets

from .ingest import RAW_SCHEMA, ingest
from .settings import Settings

settings = Settings()
os.environ["WAREHOUSE_PATH"] = str(settings.warehouse_path)  # Read by transform/profiles.yml.

project = DbtProject(settings.transform_dir, profiles_dir=settings.transform_dir)
project.prepare_if_dev()


@dg.multi_asset(
    specs=[dg.AssetSpec([RAW_SCHEMA, name]) for name in ("customers", "orders")],
    retry_policy=dg.RetryPolicy(max_retries=2, delay=30, backoff=dg.Backoff.EXPONENTIAL),
)
def raw_tables() -> Iterator[dg.MaterializeResult]:
    counts = ingest(settings.source_dir, settings.warehouse_path)
    for name, rows in counts.items():
        yield dg.MaterializeResult(
            asset_key=[RAW_SCHEMA, name], metadata={"new_or_changed_rows": rows}
        )


@dbt_assets(manifest=project.manifest_path, project=project)
def models(context: dg.AssetExecutionContext, dbt: DbtCliResource) -> Iterator[Any]:
    # `build` tests each model before the models that depend on it, and stops there on failure.
    yield from dbt.cli(["build"], context=context).stream()


daily = dg.define_asset_job("daily", selection="*")

defs = dg.Definitions(
    assets=[raw_tables, models],
    jobs=[daily],
    schedules=[
        dg.ScheduleDefinition(
            job=daily,
            cron_schedule="0 5 * * *",
            execution_timezone="UTC",
            default_status=dg.DefaultScheduleStatus.RUNNING,
        )
    ],
    resources={"dbt": DbtCliResource(project_dir=project)},
    executor=dg.in_process_executor,  # DuckDB allows one writing process at a time.
)
