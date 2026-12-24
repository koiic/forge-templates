# Add a metric and an alert

This recipe alerts when saving notes starts to fail, in a `devops` project.

1. Decide what you would do when it fires. If the answer is "nothing", do not add it.
2. Count the event in the service, not in the router:

   ```python
   from prometheus_client import Counter

   NOTES = Counter("notes_saved_total", "Notes saved, by result.", ["result"])
   NOTES.labels("ok").inc()
   ```

   Every label value creates its own series, so never use IDs, emails or addresses as labels.
3. Add the rule to `deploy/chart/alerts.yaml`. Use `for:` so that a short blip does not wake anyone, and
   `severity: page` only for problems that cannot wait until morning.
4. Add two cases to `deploy/alerts_test.yaml`: one where the alert fires, and one where it stays quiet.
5. Add a section to `docs/runbook.md` with the first things to check, and link to it from the alert.
6. Run `make check check-deploy`.
