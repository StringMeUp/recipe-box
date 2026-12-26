# Step 10.5: README, demo and final check: validation

Before the commit:
- [x] `final-check.md` has a line for every item in "Requirements and Grading", each with evidence; no gap found. One README problem (a second clone shares the first one's Docker data) was fixed
- [x] Any fix has a test that fails without it: the only fix is a README line, so there's no code and no test. `pytest` (303) and `npm test` (83) pass in the fresh clone of `main`, and this step changes no code
- [x] `/ui-check` locally: home (tag, search, "Load more"), recipe page with video, missing recipe ("Recipe not found"), register, login, new recipe, my recipes, favorites, Ask, log out; desktop and phone. No console errors except the two expected `404`s on the missing-recipe page; no content wider than the phone screen
- [x] The live site at 1280×800 and 390×844: list, login, Ask with a "Sources" list, recipe page with its video, my recipes, favorites; no console errors, every API call `200`. Live API end to end: register, `401` without a login, `422`, create, update, favorite, `403` on an imported recipe, ask, delete, `404`
- [x] Every link in the README's "For the professor" table opens: live URLs `200`, `/mcp` answers `tools/list`, every `#anchor` and file exists (script)
- [x] Fresh clone (under its own project, `-p rb-fresh-clone`): the README quick start works; both restarts end healthy; after `down -v` the databases are `recipes` and `recipes_test` (1.2's boxes ticked)
- [x] 9.4's live box ticked, pointing to 9.5; 9.3's 06:00 box can't be checked before 27 Dec 06:00 and is reported open
- [x] No secret in the diff (`gitleaks dir` on README, `docs/vault`, `specs`: only the 2 known false positives, a `$TOKEN` variable and the local example key; `gitleaks git` on all 100 commits: the same local key twice)
- [x] The README links the demo script (the recording was dropped, see `requirements.md`)
- [x] Step note, demo script and "Changes to the plan" written through the obsidian MCP; every `[[link]]` in the vault resolves (51 notes, none broken)
- [x] Roadmap: 10.6 folded into 10.5, 33 steps, 10.5 ✅, Phase 10 ✅
