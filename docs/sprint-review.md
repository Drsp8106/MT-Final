# FridgePlan final sprint notes

## Sprint 2 — CI/CD review

**Goal:** Catch broken builds and core grocery workflows before changes reach the deployed app.

**Completed:** Added a GitHub Actions workflow that builds the Docker Compose app, waits for its health check, loads the home page, and runs a PostgreSQL integration flow. The flow checks account registration, invite-code joining, shared purchases, group data isolation, and budget/pantry behavior. Cloud Run is connected to the GitHub repository through Cloud Build and deploys changes from `main`.

**Review:** The first CI run exposed a startup timing issue. The workflow initially tried to request the app before Gunicorn was ready. Adding a Compose health check and waiting for the app fixed the race. The next CI run passed. This showed why the pipeline must wait for readiness before testing an endpoint.

**Retrospective:** Docker Compose provides a repeatable database and application setup for the pipeline. Next improvement would be to make the deploy step explicitly wait for the successful test workflow before Cloud Run receives a new revision.

## Sprint 3 — Feature review

**Goal:** Add useful planning features beyond the MVP while keeping the shared list intact.

**Completed:** Added a group budget with estimated, actual, and remaining totals. Added pantry inventory with quantity updates, low-stock thresholds, and a suggestion list for items that need restocking. The database stores these records by group.

**Review:** Users can now compare grocery trip costs with a budget and see low pantry items before shopping. The suggested list uses a clear low-stock rule, so users can understand why an item appears.

**Retrospective:** The next improvement is to collect a user acceptance pass on desktop and phone layouts and verify the latest production revision after the feature branch is merged.

## AI development notes

ChatGPT/Codex assisted with the Flask endpoints, React forms, Docker configuration, CI test design, debugging, and README updates. Claude assisted with initial sprint planning. Suggestions were reviewed against the existing application and assignment scope. The PostgreSQL-backed integration workflow checks the primary group grocery flow and the added budget and pantry behavior.

## Remaining manual evidence

- Record final story status and time spent in Jira.
- Add this sprint review and retrospective to the Confluence Project Overview or a linked sprint page.
- Capture the latest green GitHub Actions run and confirm the Cloud Run URL after merging.
