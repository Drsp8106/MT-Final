# FridgePlan

FridgePlan is a web application that helps fraternities, student clubs, and roommates plan group grocery trips and track shared food supplies.

> **Status:** Planning (Unit 11). The MVP is due at the end of Unit 12 and the full application at the end of Unit 14.

## The Problem

Without a shared list or a clear budget, groups buy duplicate items, run out of essentials, and spend more than they planned. FridgePlan gives every member one place to see what the group needs, what has been bought, and how much has been spent.

## Target Users

- **Group members** who add items and check what the group needs
- **Shoppers and treasurers** who run grocery trips and manage the budget

## Planned Features

| Feature | Description | Target |
|---|---|---|
| User accounts and groups | Register, log in, create a group, join with an invite code | MVP |
| Shared grocery list | Add items with quantity and estimated price; mark them purchased with the actual price | MVP |
| Budget tracker | Compare estimated and actual spending against a trip budget | Final |
| Pantry inventory | Track supplies on hand and flag low-stock items | Final |
| AI item suggestions | Suggest items from low-stock pantry items and the budget (stretch goal) | Final, if time allows |

## Technology Stack

| Layer | Choice |
|---|---|
| Frontend | React (Vite) |
| Backend | Python, Flask REST API |
| Database | PostgreSQL |
| Containers | Docker and Docker Compose |
| CI/CD | GitHub Actions |
| Hosting | Google Cloud Run, with Cloud SQL for PostgreSQL |
| AI tools | GitHub Copilot and Claude for development assistance |

## Project Management

- **Jira board:** `ADD YOUR JIRA URL HERE`
- **Confluence space:** `ADD YOUR CONFLUENCE URL HERE`

## Getting Started

Setup instructions will be added as the project is built. The goal is a single command to run the whole app locally:

```bash
docker-compose up --build
```

## Roadmap

- [ ] Unit 11: Project plan, Jira backlog, Confluence documentation
- [ ] Unit 12: MVP (accounts, groups, shared grocery list, Docker, CI pipeline)
- [ ] Unit 14: Final deployed application (budget tracker, pantry, polish, documentation)

## Author

Derek Phillips
