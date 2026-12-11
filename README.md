# FridgePlan

FridgePlan helps roommates and student organizations share a grocery list. A shopper can check what another member requested, record what they bought, and enter the actual total price.

## Unit 12 status

Implemented on the MVP feature branch: registration, login, creating a group, joining by invite code, adding groceries with quantity and estimated total, and recording a purchase. Each account belongs to one group. Use **Refresh list** to see changes from another shopper. Pantry, budget comparison and member removal are scheduled for Sprint 2. Public Cloud Run availability remains unverified.

## Run locally

Install Docker with Compose. Clone the repository, open its directory, and run:

```sh
docker compose up --build
```

Open http://localhost:8080. Create an account and group. Copy the invite code. Open a private window, create a second account, and join with that code. Add two cartons of eggs at an estimated **total** of $6.50. Refresh the other member’s list and mark the eggs purchased for an actual total of $6.00. A named PostgreSQL volume retains the list across restarts. Run `docker compose down` to stop.

## Implementation and checks

React and Vite build the client. Flask serves both the built client and the JSON API from the same origin. PostgreSQL stores accounts, memberships, grocery lists, and prices. The session cookie identifies the signed-in member. Purchase requests are scoped to that member’s group.

GitHub Actions builds the container and runs a two-member shopping scenario against PostgreSQL on every push and pull request. The check also verifies another group cannot mark the purchase. To repeat with the local stack running:

```sh
docker compose exec -T app python -m unittest -v test_flow
```

## Manual Google Cloud deployment

The root Dockerfile runs on Cloud Run and honors PORT. Use a dedicated Cloud Run service for FridgePlan. In the Cloud Run service configuration, connect a PostgreSQL Cloud SQL instance, grant the runtime service account Cloud SQL Client access, and supply SECRET_KEY (a random secret) and DATABASE_URL through Secret Manager. Use a database URL of the form `postgresql+psycopg://USER:ENCODED_PASSWORD@/DB?host=/cloudsql/INSTANCE_CONNECTION_NAME`. The local Compose credentials are only for development. For a manual build from the repository directory with the intended project and region selected, run:

```sh
gcloud run deploy fridgeplan --source . --region REGION --project PROJECT_ID --add-cloudsql-instances INSTANCE_CONNECTION_NAME --set-secrets SECRET_KEY=SESSION_SECRET_NAME:latest,DATABASE_URL=DATABASE_URL_SECRET_NAME:latest --allow-unauthenticated
```

Replace all capitalized placeholders with project values. Copy the service URL displayed by Cloud Run and open it from a signed-out browser. A successful local build alone does not establish cloud availability.

## AI assistance and project tracking

ChatGPT/Codex assisted with the Flask routes, invite flow, React interface, Docker Compose setup, integration check, and README. Claude assisted with sprint planning. Record manual run results and deployment issues in the project overview as they occur.

- [Jira backlog](https://drsphillips81.atlassian.net/jira/software/c/projects/FP/boards/2/backlog)
- [Confluence project overview](https://drsphillips81.atlassian.net/wiki/spaces/FRIDGE/pages/688131/Project+Overview)
