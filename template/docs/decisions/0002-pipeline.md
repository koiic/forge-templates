# 2. How the pipeline works

**Load first, transform after.** `ingest.py` copies source data into the `raw` schema without changing
it. All business rules live in SQL under `transform/`. When a rule changes, you rebuild from `raw`
instead of asking the source again.

**dlt loads data.** It remembers where the last run stopped, updates changed rows and retries safely.
The position is stored in the warehouse, so containers can be thrown away. Pydantic models check every
row on the way in: an unknown status or a new column stops the load instead of spreading.

**dbt transforms it.** Models are plain SQL with tests next to them. `dbt build` tests each model before
building the ones that depend on it, so bad data does not reach the marts. This uses dbt Core 1.12.
**Revisit when** dbt 2 can read DuckDB 2 files. In December 2026 its driver could not.

**DuckDB is the warehouse.** It is one file with no server, and it is fast on a single machine. It allows
one writer at a time, so runs are queued. **Revisit if** several teams need to write, or the data
outgrows one machine: dlt and dbt both support Postgres, Snowflake, BigQuery and Databricks.

**Dagster runs it.** It shows what each table depends on, when it was last built and which checks failed.
**Revisit if** you only need a nightly run: the container runs the job once and exits, so any scheduler
such as cron or a Kubernetes CronJob can start it.

**Limits to know about**

- Rows deleted at the source stay in the warehouse, because only changes are loaded.
- Nobody is notified when a run fails. Add a Dagster run-failure sensor for your chat tool or email.
- Dagster's web page has no sign-in. Keep it on a private network.
