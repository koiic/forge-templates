# Start a customer project

From first call to handover, with a `fde` project.

1. **Before the first meeting:** create the project and check the demo. It needs no API key.

   ```bash
   forge new fde acme-assistant
   ```

   ```bash
   make demo
   ```

2. **In the meeting:** go through `docs/customer/discovery.md`. Ask for 30 real questions and a folder of
   documents that everyone may read.
3. **Make it theirs:** set the name in `web/src/config.ts` and the colours in `web/src/index.css`. Put
   their documents in `evals/corpus/` and their questions in `evals/cases.yaml`.
   **Never commit confidential documents to a repository they have not approved.**
4. **Measure:** run `make eval`, and then `make eval-answers`, which costs money. Show the customer the
   numbers, including the failures.
5. **Connect their source:** copy `connectors/helpdesk.py`, change the address and fields, and add it to
   `configured()`. Test pages, rate limits and a failure halfway, as `tests/test_connectors.py` does.
6. **Connect sign-in:** ask their IT to register an app with the redirect address
   `https://THEIR-ADDRESS/api/auth/sso/callback`. Set `PUBLIC_URL` and the three `OIDC_` settings.
7. **Pass the security review:** fill in `docs/customer/security.md`. Say what is not included.
8. **Improve every week:** `make feedback` prints the questions with unhelpful answers as eval cases. Fix,
   measure and report the change.
9. **Hand over:** go through `docs/customer/handover.md` on their system.
