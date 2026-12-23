# Using Cline with CrispWeb

This guide describes my personal hobby workflow for building CrispWeb with a specific set of tools. It is not a rulebook that contributors must follow.

Readers on another operating system, editor, or terminal, and anyone working without AI assistance, have their own setup. Take what is useful from this guide and adapt the rest to your own environment.

## Example setup

I use VSCodium with the Cline extension. Cline connects to a model provider, and the provider decides which model names and reasoning controls you see. CrispWeb splits the work across two modes: Architect/Plan uses Gemini on the Google AI Studio free tier at High reasoning for planning, visual review, and audits, and Builder/Act uses DeepSeek Flash at Low reasoning for editing code from a handoff, running audits, and syncing.

With DeepSeek API, set the model and reasoning for the mode before you use it. The model remains the same per mode, but the reasoning level can follow the last one used rather than the mode.

Keeping Architect/Plan on the Google AI Studio free tier and Builder/Act on a low-cost model at `Low` reasoning keeps the cost of a hobby project small.

The split is a cost measure, not a restriction. Running a more expensive planning model directly inside Cline, with repository access, is an option when a task needs it or when I prefer it.

Using `Low` rather than `None` on Builder/Act avoids failed file patches, PEP 8 line-length violations, and skipped verification checks.

When using Cline in Plan mode rather than Google AI Studio, preface your opening message with:

`Read docs/ai/system_instructions.md and act as the CrispWeb Architect.`

## Environment

The commands in this workflow assume my Windows setup below.

- Git. The workflow relies heavily on Git: `git diff` to inspect every change, `git -P grep` to locate lines, and clean reverts to the last known good state when an attempt goes wrong.
- Bash (Git Bash on Windows, run in Windows Terminal for my own commands and inside VSCodium for Cline), providing the POSIX utilities (`grep`, `sed`, `awk`, `diff`, `cmp`) that the commands below use.
- VSCodium and Cline. Cline passes escaped double quotes through literally, so commands stay quote-free: repo-relative paths, forward slashes, and short 8.3 paths such as `C:/PROGRA~1/GrampsAIO64-6.0.8` for a location that contains spaces.
- Gramps installed with the GrampsAIO installer, which carries its own frozen runtime for the add-on.
- A separate system `python` on `PATH`, which runs the repository scripts: `tools/audit_source.py`, `tools/audit_output.py`, and `test/build_coverage.py`. That interpreter does not load Gramps modules and never generates the site.

## Planning outside Cline

I run the Architect/Plan role in a Google AI Studio session rather than inside Cline. A separate session costs nothing on the free tier and keeps planning context separate from Builder/Act editing turns.

To initialise and run a session:

1. Open a fresh Google AI Studio session.
2. Paste `docs/ai/system_instructions.md` into System Instructions and set the model and thinking level for the task.
3. Start the chat with your task description and attach relevant files directly.
4. Discuss the proposal with the Architect until agreed, then paste the handoff into Cline in Act mode.

### Context gathering for the Architect

Three tiers, in order of preference:

1. Upfront attachment. When the candidate file is known, attach it in the opening prompt. Large-context planning models consume full modules with negligible token overhead and zero friction.
2. Builder-direct execution. When the architectural pattern is clear, the Architect specifies line search anchors directly in the handoff for Builder to verify via bounded reads or `git -P grep`. Builder inspects, edits, tests, and syncs autonomously in a single turn.
3. Single-batch inspection. When offline repository context is genuinely required to decide architecture, the Architect drafts one comprehensive read-only Git Bash command redirecting output to `scratch/inspect.txt` (ignored by Git). I run it once and attach the file. Single-line inspection commands are never drip-fed across multiple turns.

Every maintainer Git Bash command redirects to `scratch/inspect.txt` so terminal stdout never has to be copied manually.

### File locator

- `addon/CrispWeb.py`: add-on options, dialogs, site generation orchestrator.
- `addon/crisp_base.py`: page base, navigation, footer, shared record cards (notes, sources, citations, media, addresses, attributes).
- `addon/crisp_person.py`: person page, life overview, events timeline, family relations.
- `addon/crisp_family.py`: family page, marriage, parents, children.
- `addon/crisp_directories.py`: place, event, source, surname, address book, tag, and DNA directories and their detail pages.
- `addon/crisp_pages.py`: overview, calendar, heatmap, media, repository, citation, and utility pages.
- `addon/crisp.css`: complete stylesheet, typography, layout, themes.
- `addon/CrispWeb.gpr.py`: plugin registration metadata.
- `addon/README.md`: user documentation.
- Meta and tools: `docs/design.md` (presentation authority), `tools/audit_source.py` and `tools/audit_output.py` (scanners), `test/*` (coverage fixture).

The agent instructions direct Builder to take technical questions to Architect and requirement questions to the maintainer, and forbid either agent from guessing when a requirement is unclear.

## Rule integrity

`.clinerules`, the root `README.md`, `docs/roadmap.md`, and `docs/ai/system_instructions.md` may be updated when a task calls for it. Neither agent edits them to circumvent constraints, task blockages, or failing checks, and roadmap completion status remains under my oversight: no agent marks an item completed in `docs/roadmap.md` until I confirm it.

## What I found works

After months of trial and error, these are the habits I try to follow.

### Work on one thing at a time

Keep each chat focused on one change. Asking for several unrelated targets in one prompt invites a fix in one place and an accidental change in another.

With low reasoning enabled, giving Builder multiple tasks in a single handoff will cause it to drop tasks, skip items quietly, or omit verification checklist gates. Give Builder one concrete task, verify the report and diff, and only then proceed to the next.

### Keep sessions short

Start a fresh Architect session and a fresh Cline Builder task for each task, and delete finished Cline tasks. Short chats keep context relevant, limit token burn, and prevent context drift.

One session does not mean one prompt. A task still takes several prompts within the session while you review output and ask for adjustments or corrections.

### Give the big picture, not examples

State the overall intent and the underlying design or architectural principle without giving narrow examples. When you give an AI specific examples, it tends to fixate on those exact cases, miss the broader goal, or invent workarounds around them.

### Never let the AI assume or guess

The AI tends to guess user intent or extrapolate missing details, almost always missing subtle nuances. Require the AI to stop and ask for clarification whenever an instruction or layout choice is ambiguous.

### Ask whether before how

A prompt that asks how to build something gets a builder, and the faults in the idea arrive later as cost. The agent runs an Idea Check before any research or plan, and these five lines say what it does:

1. The first reply is yes, yes with a limit, or no.
2. Every reason points at something real: a record, a line of code, the fixture, a written rule, or upstream behaviour.
3. Only reasons that change the answer are raised.
4. If a small check settles it, the check happens before the plan.
5. If you overrule a point, the agent says once whether the point survived, then drops it.

### Diagnose and agree before building

When something is wrong, tell the AI what happens versus what you expect and ask why. Have it explain the cause until you understand it, then ask for a fix and discuss its interpretation until you both agree on what is wanted. Only then let Architect write the handoff for Builder.

### Do not repeat a failing prompt

If a prompt fails or the AI repeats a mistake, never send the same prompt again. The AI may have made a hidden assumption that no amount of steering will override, or your own instruction files and rules may be blocking the right result. Ask why it did not follow the instruction and what prevented it, fix the underlying assumption, missing context, or conflicting rule, and revise the prompt.

### Fix root causes, not symptoms

Do not let the AI patch over symptoms or layer another patch onto a broken change. Return to the last known good Git state, find the underlying cause, and fix it at the source. If generated markup is wrong, fix the Python generator rather than hiding or reshaping it with CSS workarounds.

### Diff every change

Inspect the diff (in VSCodium's Source Control view or via `git diff`) after every change. An AI will often do something subtly wrong or modify more than intended even when automated checks pass.

### Check the output in a browser

AI agents cannot see the rendered page. After Builder runs `tools/audit_source.py` and syncs the plugin files to Gramps, close and reopen Gramps after the sync: a running Gramps window keeps the report module it loaded in memory, so the dialog and the generated pages keep the previous code until restart. Then rebuild a test site, run `tools/audit_output.py`, and check the page across:

- at least two browser engines (for example, Chromium and Firefox)
- light mode and OS dark mode
- narrow (mobile) and wide viewports
- print preview

Checking occasionally on another device or operating system (such as iOS Safari or Android) is also helpful to verify touch behaviour and system font rendering.

When a change affects generated output, generate the site from `test/coverage.gramps` as well, because that tree exercises edge cases that the example tree does not. `python test/build_coverage.py` rebuilds it from `test/coverage.ged` when its data changes, and `test/README.md` states the review checklist.

### Commit frequently

Commit working states to Git frequently after verification passes. When an AI agent takes a wrong turn or layers unwanted changes, an immediate `git reset --hard` back to the last known good commit is much faster and cleaner than trying to prompt the AI to undo its mistakes.