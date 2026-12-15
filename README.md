# NexusFlow

Keep personal tasks organized by progress, owner and priority.

## Overview and existing setup

Local Kanban task manager with owners, priorities, status changes, search and JSON export.

## Run locally
Serve the repository with a static HTTP server, or open index.html for basic functionality. 

## Deploy on Vercel
Import this repository, select Other as the framework preset, leave build and install commands empty, and serve the repository root. No dependencies or environment variables are required.

## Scope
Browser-only prototype. No server, account system, shared database or cloud synchronization. Browser end-to-end tests and live deployment have not been performed.

## Technology stack

HTML, CSS, JavaScript and localStorage.

## System architecture

```mermaid
flowchart TD
    N0["Task form and search"] --> N1
    N1["JavaScript task state"] --> N2
    N2["Backlog / In progress / Done"] --> N3
    N3["Browser localStorage"] --> N4
    N4["Kanban board and JSON export"]
```

## Application workflow

```mermaid
flowchart LR
    N0["Create a task with owner and priority"] --> N1
    N1["View task in backlog"] --> N2
    N2["Move to in progress"] --> N3
    N3["Move to done"] --> N4
    N4["Search or export tasks"]
```

## How to use

1. Create a task with owner and priority.
2. View task in backlog.
3. Move to in progress.
4. Move to done.
5. Search or export tasks.

## Project structure

```text
nexusflow/
├── README.md
└── index.html
```

## Suggested verification checklist

- [ ] Create and move a task between each status.
- [ ] Refresh to confirm persistence.
- [ ] Search by task information.
- [ ] Export and inspect JSON.

This is a reproducible checklist for local verification; the documentation update does not claim that these tests were executed.

## Repository and portfolio

[Source code](https://github.com/Harsh496-rajput/nexusflow) · [Harsh Raj portfolio](https://www.harshrajportfolio.in/)
