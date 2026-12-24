---
name: new-project
description: Start a new project from the user's own maintained templates with the `forge` command. Use whenever the user wants to create, scaffold, bootstrap or start a new command-line tool, API, backend, service, Kubernetes or AWS deployment, RAG / document question-answering app, data pipeline (ETL/ELT), customer or client project or proof of concept, or web app with a user interface, even if they do not mention templates or forge. Not for adding to an existing project, or for one-off scripts.
---

# Start a new project with forge

`forge` creates a tested project with uv, Ruff, ty, pytest, Docker and CI. Use it instead of writing
that setup by hand.

1. Choose the type:

   | They want | Command |
   |---|---|
   | A command-line tool | `forge new cli NAME` (`--publish` for PyPI releases) |
   | An API, backend or service | `forge new api NAME` (`--db postgres\|sqlite`, `--auth jwt\|none`) |
   | A web app with pages people use (React and FastAPI) | `forge new fullstack NAME` (`--auth jwt\|none`) |
   | An API plus its deployment: Kubernetes, AWS, monitoring | `forge new devops NAME` |
   | A customer or client project, a proof of concept, or a company document assistant with sign-in | `forge new fde NAME` |
   | A data pipeline: load, transform and check data on a schedule | `forge new data NAME` |
   | Answers or chat based on documents (RAG) | `forge new rag NAME` (`--auth jwt\|none`) |

   Use the defaults (Postgres, JWT) unless the request points elsewhere, and say which options you
   chose. Ask only if the type itself is unclear.

2. Run it with `--into PARENT` and `--description "..."`. PARENT is the folder that will contain the
   project: forge creates `PARENT/NAME` itself, so do not include the name. Names are lowercase with
   hyphens. Never write into a folder that already exists.

3. In the new project, read `CLAUDE.md` and follow it. Run `make setup`, then `make check` to confirm
   a clean start before you change anything.

4. Build what the user asked for. `notes/` (API, and `web/src/notes/` in a web app) and `count` (CLI) are examples: copy their shape for
   the real feature, then remove the example along with its tests, and its migration if nothing has
   been deployed. For data, `customers` and `orders` are the examples. For RAG, keep the structure and replace the example documents and questions in
   `evals/` with the user's own.

If `forge` is not installed, say so and point to `make install` in the templates repository. If no
type fits, such as a mobile app, say that forge has no template for it yet. Offer
`forge new api` as a base where a backend would help.
