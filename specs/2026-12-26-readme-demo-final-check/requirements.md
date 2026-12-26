# Step 10.5: README, demo and final check: requirements

## Context
Two roadmap steps are left: 10.5 (README, docs and demo) and 10.6 (final requirements check). On 26 Dec you decided to do them as **one step**: one spec, one branch, one commit, one PR. This is allowed because both are Phase 10, and the course only forbids merging two *phases*. The roadmap gets a re-plan note, the old 10.6 is folded into 10.5, and the project now has 33 steps.

## Scope in
1. **README for the professor (your choice: quick links on top, then trim)**
   - A "For the professor" table right after the intro. It gives the live site, the live API with `/api/health` and `/docs`, the database (how to reach it: the tables and migrations, plus the `n8n_rag` role; no connection string), n8n Cloud and its three workflows, the remote MCP server (`/mcp`) and the local one, running the app locally, running the tests, the demo script, and the Obsidian notes. Each row links to its section.
   - The long "Status" paragraph becomes two or three lines. The note "sections marked *coming in step N.M*" goes, and so do any step labels that are out of date. The Roadmap table is updated to 33 steps. The rest of the README stays as it is.
2. **Phone and desktop check:** `/ui-check` on the local app, plus the same pass over the **live** site with Playwright MCP, at desktop (1280×800) and phone (390×844).
3. **Demo script (no recording)**
   - `docs/vault/Demo script.md` is finished through the obsidian MCP tools. For each part it gives the exact clicks, a sample recipe and question, and what to say, about 9–10 minutes in all.
   - On 26 Dec you first chose to record a backup video, then dropped it during the build: the course doesn't ask for a recording. The roadmap line is changed to match.
4. **Final requirements check:** every row of the course's "Requirements and Grading" (technology, minimum requirements, the 10 phases, the grading parts, "before you start") is checked against the live app and the repository. The results go into `final-check.md` in this spec folder, one line per item: the requirement, the evidence (a URL, file, PR or command) and ok or gap. Small gaps are fixed in this step. Anything bigger is reported to you and not built.
5. **Leftovers:**
   - 9.4's live box (11 logins with fake `X-Forwarded-For`): 9.5 checked it on 26 Dec, so it is ticked here, with a pointer to 9.5.
   - 1.2's two open boxes (restarts and `down -v`; the quick start from a fresh clone): run now in a fresh clone under your home folder. It gets its own Compose project and volumes, so your local data is not touched, and the running stack is stopped during the check and started again afterwards.
   - 9.3's "27 Dec 06:00 import" box: that run hasn't happened yet (today is 26 Dec). If the commit is made after 06:00 on 27 Dec, I check it through `n8n-mcp` and tick it. Otherwise it stays open and the hand-over says so.
6. **Notes and roadmap:** a step note `Steps/10.5 README, demo and final check.md` and a line in `Changes to the plan.md` (10.5 and 10.6 merged), both linked from `Home.md`. Roadmap: 10.5 ✅, Phase 10 ✅, 10.6 removed, "34 small steps" changed to 33.

## Scope out
- New features, or bigger fixes the final check finds (reported, not built)
- A full README rewrite, or moving sections into `docs/`
- A recorded demo video

## Decisions
- **You chose:** one merged step; no recorded demo (dropped during the build); quick links on top with a light trim.
- **Evidence over claims:** each line of `final-check.md` points to something the professor can open. In Kotlin terms it works like a test report, not a changelog.
- **No new automated tests** unless the check finds a bug that gets fixed. A fix comes with a test that fails without it.

## Secrets you set
None.
