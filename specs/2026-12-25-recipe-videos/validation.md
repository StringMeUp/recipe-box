# Step 10.2: Recipe videos: validation

Run with `docker compose up -d --wait`, the backend and the frontend running.

```bash
cd backend && alembic upgrade head && alembic downgrade -1 && alembic upgrade head && pytest
cd frontend && npm test && npm run lint && npm run build
```

- [x] The migration upgrades, downgrades and upgrades again (before the local reset: the downgrade drops the links)
- [x] `pytest`, `npm test`, `npm run lint` and `npm run build` pass, the new tests included
- [x] Each of these makes a test fail when broken on purpose (then put back): `youtube_id` accepting any host, the import keeping a bad video link (or giving `422`), the Code node dropping `strYoutube`, the page embedding from `youtube.com` instead of `youtube-nocookie.com`
- [x] Local reset: `DELETE FROM recipes`, the import webhook in a loop until at least 50 recipes; the count of recipes (50–52), how many have a video and a source link, and every recipe embedded after "Embed recipes" runs
- [x] By hand: an imported recipe plays its video in the page; "View original recipe" opens the source in a new tab; a recipe of my own with a `youtu.be` link plays, a Vimeo link shows the form error
- [x] `/ui-check` runs clean at desktop and phone width, a recipe page with a video included (no console errors but the expected ones, nothing wider than the screen)

The migration went up, down and up again. `pytest`: 265 pass (19 new: 3 valid video links, blank links saved as null, 9 bad links refused, `PUT` setting and clearing both, and 5 import cases: both links saved, 3 strange video links saved as null, a bad source link refused). `npm test`: 78 pass (9 new: 3 for the import's Code nodes, 2 for the form, 3 for the recipe page, 1 for the card badge; the form's exact-body test now includes both links). `npm run lint` and `npm run build` are clean. Each broken rule made tests fail. `youtube_id` accepting any host first failed nothing, because no bad link had a `?v=` on another host; that case was added, and the check then failed. The import keeping a bad link failed 3 tests, the Code node dropping `strYoutube` 1, and embedding from `youtube.com` 1. After the review changes: the video moved below the photo failed 1 test, and the badge shown on every card failed 1; "Keep playable video" keeping every video failed 1, and the photo moved above the bar without a video failed 1.

Local reset: the first run gave 50 recipes in 17 calls, but the migration check ran after it and the downgrade dropped their links, so the reset ran again: 52 recipes in 18 calls, 33 with a video, 48 with a source link, all 52 embedded. Of the first run's 24 meals without a video, TheMealDB had none for 22. The other 2 had a Shorts link and a `watch?v=…&ab_channel=…` link, which the rule saves as null (see the decisions in `requirements.md`). The reset ran the workflow's "Run by hand" trigger, not the webhook (see the decisions).

`/ui-check` at 1280×800 and 390×844:

| Page | Desktop | Phone | Console/network | Result |
|---|---|---|---|---|
| Home, tag, search, "Load more" | ✓ | ✓ | clean | ok: "50 recipes", 12 then 24 cards; `/?tag=Dessert` plus "chicken" shows "No recipes match your filters." |
| Recipe with a video (Sushi) | ✓ | ✓ | clean | ok: `youtube-nocookie.com/embed/ub68OxEypaY`, 1120×630 (358×201 on a phone); "View original recipe" opens bbcgoodfood.com in a new tab with `noopener noreferrer`. With the Mac's real pixel ratio, pressing play started the video (1.5 s played). In the test browser at pixel ratio 1, YouTube lays the player out at twice its size, so the play button sits in the corner; a bare iframe does the same (`recipe-video-player-desktop.png`, `experiment-bare.png`) |
| Recipe without a video | ✓ | ✓ | clean | ok: no video section; the source link shows (TheMealDB had one) |
| After review: recipe with and without a video, cards | ✓ | ✓ | clean | ok: title, video, the bar, then photo and ingredients beside the steps (`recipe-video-v3-*.png`, `recipe-novideo-v3-*.png`); Edit and Delete in the bar for your own recipe (`own-recipe-bar-desktop.png`); "▶ Video" on cards with a video (`home-badge-desktop.png`) |
| `/recipes/999999` | ✓ | ✓ | 2 expected `404`s | ok: "Recipe not found" |
| Register, login, logout, phone menu | ✓ | ✓ | clean | ok |
| My recipes, My favorites, Ask | ✓ | ✓ | clean | ok |
| New recipe: Vimeo link | ✓ | ✓ | clean | ok: "Use a YouTube video link: …" under the field, nothing sent (`form-video-error-viewport-desktop.png`) |
| New recipe: `youtu.be` link | ✓ | ✓ | clean | ok: the page plays it from `youtube-nocookie.com`; Edit shows both links |

**UI clean.** Nothing is wider than the screen. The check user and their recipe were deleted.

After the second review: "Check video" and "Keep playable video" were put into the local n8n workflow too. A real run imported 3 recipes; all 3 videos answered `200` and were kept. The `401` and `404` cases were checked with curl against oEmbed for all 33 local videos (29 `200`, 3 `401`, 1 `404`) and by the unit test, not by a live run. The 4 videos that failed were set to null: 55 recipes, 32 with a video. In the browser after the last review: without a video there's no player and the photo sits above the ingredients, once (`recipe-novideo-v5-*.png`); with a video, the video is on top and the photo above the ingredients (`recipe-video-v5-*.png`); no console errors, nothing wider than the screen.
