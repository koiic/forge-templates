# Add a source to a data pipeline

This recipe adds `payments` from an HTTP API.

1. In `ingest.py`, describe a row with a Pydantic model. Forbid unknown fields and use `Decimal` for
   money.
2. Write a function that yields rows. For an API, dlt's own client handles paging and retries:

   ```python
   from dlt.sources.helpers.rest_client import RESTClient

   client = RESTClient(base_url="https://api.example.com")
   for page in client.paginate("/payments", params={"since": since.isoformat()}):
       for row in page:
           yield Payment.model_validate(row).model_dump()
   ```

   Read the key from `Settings` as a `SecretStr`. Never put it in the code or in `profiles.yml`.
3. Give the table a primary key and an `updated_at` column, as the others have. Without them, a second
   run would add every row again.
4. Add the table to the `specs` in `definitions.py`, and to `sources` in
   `transform/models/staging/staging.yml`.
5. Add a staging model that renames and cleans, and nothing else. Give it `unique` and `not_null` tests.
6. Test three things in `tests/test_ingest.py`: a second run adds nothing, a changed row is updated, and
   a bad row stops the load.
7. Run `make format`, then `make check`.

If the source cannot say what changed, use `write_disposition="replace"` and load the whole table.
