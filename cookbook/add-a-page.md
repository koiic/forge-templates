# Add a page to a full-stack app

This recipe adds a page for `tags`, using `web/src/notes/` as the model to copy.

1. Add the API side first: [Add a feature to an API](add-an-api-feature.md). In a full-stack app,
   include the router with `prefix="/api"`, as the others are.
2. Regenerate the typed client:

   ```bash
   make client
   ```

3. Copy `web/src/notes/` to `web/src/tags/`.
   - `queries.ts`: one hook per API call. Start every query key with `"tags"`, so that saving a tag can
     refresh all of them.
   - `TagsPage.tsx`: show the loading, error and empty states, not only the list.
4. Add the route in `web/src/App.tsx`, and a link to it.
5. Add a test to `web/src/App.test.tsx` that scripts the API replies. Add a browser test in `web/e2e/`
   only for a journey you cannot afford to break.
6. Run `make format`, `make check` and `make e2e`.

Find elements in tests by their label or role, as a person would. If a test cannot find a button that
way, a screen reader cannot either.
