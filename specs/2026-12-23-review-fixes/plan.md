# Step 1.6: Review fixes: plan

1. Add this spec, and add step 1.6 to the roadmap with CI renumbered to 1.7 and 22 steps. Commit: `Add review fixes spec and step`
2. Rename the two spec folders dated 2026-12-24 to 2026-12-23. Commit: `Date spec folders by the day they were written`
3. Fix the step numbers in the README and the header comment in `.env.example`. Commit: `Update README for the new step numbers`
4. Reword CLAUDE.md's attribution rule so it covers commits only. Commit: `Clarify that no AI attribution applies to commits`
5. Add `backend/tests/test_config.py` and run `pytest`. Commit: `Add tests for database URL and CORS settings`
6. Rerun the command-line checks of 1.1–1.4 and tick those that pass; report the rest for the user to confirm. Commit: `Tick validation checks for steps 1.1 to 1.4`
7. After review: run [validation.md](validation.md) and add ✅ to step 1.6. Commit: `Mark step 1.6 done in roadmap`
