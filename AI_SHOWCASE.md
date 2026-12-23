# AI showcase: how this was built with JetBrains

> **TODO:** This file is the entry for the Best AI-Powered Workflow Story bonus prize. It must describe what actually happened, with specifics: which IDE, which agent, which prompts, what the agent got wrong, what had to be corrected. Judges can tell a real account from a generic one, and a generic one loses to a specific one. Fill every marked field. Do not describe tooling that was not used.

## Setup

- Tool: Junie CLI 26.12.2 (build 4327.12), headless
- Agent: Junie, pointed at the repository with one scoped task at a time, headless
- Time from empty folder to working app: the research came first; the tests took one session

## The workflow that mattered

wrote tests for series reconstruction in kit/brief_app.py, for the loader, and for the payload build

commit 6d248f7 on branch junie/series-reconstruction-test, authored as him and disclosing that Junie wrote the tests; after the rejection the suite was mutation-tested with 13 single-line mutations and every one was caught

## What the review caught

%s

## What I would do differently

> **TODO:** One specific change, not a generality.

## Prompts worth keeping

> **TODO:** Two or three prompts that did real work, quoted exactly. Short ones.
