# FridgePlan

FridgePlan helps fraternities, student clubs, roommates, and other groups plan shared grocery trips. Members can maintain one grocery list, record purchases, track pantry stock, and compare grocery spending with a group budget.

## Live application

https://fridgeplan-778017970770.us-central1.run.app

## Current features

- Register and sign in with a password-protected account.
- Create a group or join using its invite code.
- Add grocery items with quantities and estimated totals. Mark purchases with the actual total.
- Set a group budget and compare it with estimated and actual shopping totals.
- Track pantry quantities, restock or use supplies, and see low-stock reminders.
- See low-stock pantry items suggested for the next grocery trip.

## Technology

- **Frontend:** React and Vite
- **Backend:** Python and Flask JSON API
- **Database:** PostgreSQL, using Cloud SQL in production
- **Containers:** Docker and Docker Compose
- **Checks:** GitHub Actions builds the container, checks the homepage, and runs an integration flow against PostgreSQL for each push and pull request.
- **Deployment:** Google Cloud Run. A connected Cloud Build trigger builds and deploys commits pushed to `main`.
- **Development assistance:** ChatGPT/Codex helped implement the application, tests, and documentation. Claude helped plan the project backlog. AI generated suggestions were reviewed and checked before being included.

## Run locally

Install Docker with Compose, clone the repository, and run this from the repository root:

```sh
docker compose up --build
```

Open http://localhost:8080. Create an account and a group, then create a second account in another browser profile and join with the invite code. Add an item to the grocery list, set a budget, add pantry supplies, and record a purchase. The PostgreSQL volume retains data across container restarts. Stop the app with `docker compose down`.

## Automated checks

GitHub Actions runs the full stack in containers. Its integration test creates multiple users, verifies group membership boundaries, shares and purchases a grocery item, checks budget arithmetic, and updates low-stock pantry inventory. View runs in the repository’s **Actions** tab.

To run the test in a local Compose environment after starting the app:

```sh
docker compose exec -T app python -m unittest -v test_flow
```

The final GitHub Actions run on `main` passed for commit `fafaedd`. The corresponding Cloud Build deployment also succeeded. The live homepage and its bundled JavaScript and stylesheet returned HTTP 200 after deployment.

## Project tracking

- [Jira project board](https://drsphillips81.atlassian.net/jira/software/c/projects/FP/boards/2/backlog)
- [Confluence Project Overview](https://drsphillips81.atlassian.net/wiki/spaces/FRIDGE/pages/688131/Project+Overview)

## Sprint review notes

Sprint 2 added automated checks for the shared grocery workflow and confirmed container builds on GitHub Actions. Sprint 3 added budget comparison, pantry inventory, and low-stock suggestions. The final source commit is `fafaedd3ce7e7966b1ca2c2e69755723f348fab2`; Cloud Build deployed it to the live Cloud Run service. See [sprint review notes](docs/sprint-review.md) for the review and retrospective.
