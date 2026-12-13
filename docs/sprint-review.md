# FridgePlan final sprint notes

## Sprint 2 — CI/CD review

**Goal:** Catch broken builds and core grocery workflows before changes reach the deployed app.

**Completed:** Added a GitHub Actions workflow that builds the Docker Compose app, waits for its health check, loads the home page, and runs a PostgreSQL integration flow. The flow checks account registration, invite-code joining, shared purchases, group data isolation, and budget/pantry behavior. Cloud Run is connected to the GitHub repository through Cloud Build and deploys changes from `main`.

**Review:** The first CI run exposed a startup timing issue. The workflow initially tried to request the app before Gunicorn was ready. Adding a Compose health check and waiting for the app fixed the race. The next CI run passed. This showed why the pipeline must wait for readiness before testing an endpoint.

**Retrospective:** Docker Compose provides a repeatable database and application setup for the pipeline. Next improvement would be to make the deploy step explicitly wait for the successful test workflow before Cloud Run receives a new revision.

## Sprint 3 — Feature review

**Goal:** Add useful planning features beyond the MVP while keeping the shared list intact.

**Completed:** Added a group budget with estimated, actual, and remaining totals. Added pantry inventory with quantity updates, low-stock thresholds, and a suggestion list for items that need restocking. The database stores these records by group.

**Review:** Users can now compare grocery trip costs with a budget and see low pantry items before shopping. The suggested list uses a clear low-stock rule, so users can understand why an item appears. The Sprint 3 changes were merged into `main` at `fafaedd3ce7e7966b1ca2c2e69755723f348fab2`.

**Retrospective:** The final Cloud Build run for `fafaedd` succeeded and deployed the production revision. A live smoke check confirmed the homepage, JavaScript bundle, and stylesheet return HTTP 200. A future improvement is to require successful GitHub Actions checks before the separate Cloud Build deployment trigger runs.

## AI development notes

ChatGPT/Codex assisted with the Flask endpoints, React forms, Docker configuration, CI test design, debugging, and README updates. Claude assisted with initial sprint planning. Suggestions were reviewed against the existing application and assignment scope. The PostgreSQL-backed integration workflow checks the primary group grocery flow and the added budget and pantry behavior.

## Final project evidence

- GitHub Actions passed on `main` at commit `fafaedd`.
- Cloud Build successfully deployed the same commit from `main`.
- The live application URL is listed in the repository README.
- Confluence Project Overview now includes the final sprint plan, review, retrospective, AI development notes, and project links.
