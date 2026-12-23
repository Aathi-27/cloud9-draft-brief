# Build evidence: how the JetBrains requirement gets satisfied

The rules make this pass/fail before scoring even starts: the project must reasonably apply at least
one JetBrains tool, the text description must demonstrate it, and committing the `.idea` (or `.junie`,
or `.air`) folder is the supporting evidence they name. This file is the checklist so none of it is
improvised on 12 January.

Nothing here may be written up until it has actually happened. A fabricated `.idea` folder or a
description of tooling that was not used is worse than an empty section, because it is the one thing
in the submission a judge can check.

## 1. Get the tools (blocked until the codes arrive)

Registration entitles the entrant to an All Products Pack code and an AI Ultimate code, sent by email
within five business days of registering. Codes arrive in the registering inbox. When they land:

- Install PyCharm (or IntelliJ IDEA) and activate with the All Products Pack code.
- Activate AI Ultimate with the second code.
- Do not paste either code into a chat, a commit, or this repository.

## 2. Produce real evidence in the session

Open the repository in the IDE and do real work in it, so the evidence is a by-product:

1. Let the IDE create `.idea/` and commit it. This is the folder the rules name.
2. Use JetBrains Air to point the coding agent at the code, with a task that is actually part of the
   build. Good candidates, in order of usefulness: add a test for series reconstruction; make
   `brief_app.py` fail loudly on a malformed CSV row instead of silently skipping it; add a patch
   filter to the app.
3. Review every diff. Accept some, reject some. The rejections are the evidence that a human was
   driving, and they are what the bonus write-up needs.
4. Note, as they happen, two things: what the agent got wrong, and what caught it.

## 3. Record it

- Screenshots of the agent's chat with a diff open, one before and one after a correction.
- The commit hashes the agent touched, and whether each was accepted or rewritten.
- Time from empty folder to working app, if it is honest to state it.

## 4. Fill the three places that need it

| Where | What goes in |
|---|---|
| `kit/build.json` | the machine-readable record; the app's BUILT WITH panel appears when this file exists |
| `README.md` | the "Built with JetBrains" section |
| `AI_SHOWCASE.md` | the bonus entry, which must name a specific moment the agent was wrong |

`kit/build.json` shape:

```json
{
  "ide": "PyCharm 2026.1",
  "agent": "Junie",
  "note": "One sentence on what the agent actually did in this build.",
  "steps": [
    {"tool": "Junie", "what": "Wrote the series reconstruction and its test; the first version mis-split the match id and the test caught it."}
  ]
}
```

Until that file exists the panel stays hidden, so the demo cut cannot show a claim that is not yet
true.
