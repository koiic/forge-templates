# Add a feature to an API

A feature is one package under `src/<your_package>/`. This recipe adds `tags`, using `notes/` as the
model to copy.

1. Copy `notes/` to `tags/`. Rename the classes and functions, and set `__tablename__ = "tags"`.
   - `models.py`: the table
   - `schemas.py`: what clients send and receive. Give every string a maximum length.
   - `service.py`: the logic. Raise `NotFoundError` or `ConflictError`, never `HTTPException`.
   - `router.py`: the HTTP routes, which only call the service
2. Include the router in `main.py`.
3. Import `tags.models` in `migrations/env.py`, or the migration will be empty.
4. With the database running (`make dev` starts it), create the migration, then read it:

   ```bash
   make migration m="add tags"
   ```

5. Copy `tests/test_notes.py` and adapt it.
6. Run `make format`, then `make check`.

With `--auth jwt`, keep the `owner_id` filter on every query. The test
`test_other_users_cannot_reach_a_note` is the one to copy first.
