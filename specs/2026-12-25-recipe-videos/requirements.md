# Step 10.2: Recipe videos: requirements

## Context
TheMealDB gives most meals a YouTube video (`strYoutube`) and the page the recipe came from (`strSource`), but the import drops both. This step stores them, lets a user add them to their own recipe, and plays the video on the recipe page. The rules are already in `tech-stack.md` (data model, API details, n8n daily import). Runs before Phase 9 (see the roadmap), so only the local database needs new data.

## Scope in
- **Database:** migration `0004` adds `video_url` and `source_url` (`text`, nullable) to `recipes`. The model gets both columns.
- **API** (as in `tech-stack.md`):
  - `RecipeOut` has `video_url` and `source_url`; `POST`/`PUT /api/recipes` and `POST /api/recipes/import` accept them, both optional. A blank value becomes null.
  - `source_url`: `http` or `https` only, like `image_url`.
  - `video_url`: only `https://www.youtube.com/watch?v=<id>`, the same without `www.`, or `https://youtu.be/<id>`, `<id>` being 11 letters, digits, `-` or `_`. Otherwise `422` on `POST`/`PUT`; on import it's saved as null and the recipe is still saved.
  - `PUT` replaces both links like every other field.
- **Import workflow:** the "To import body" Code node in `n8n/import-recipes.json` maps `strYoutube` → `video_url` and `strSource` → `source_url`; an empty value becomes null. Then "Check video" (an HTTP Request node) asks YouTube's oEmbed endpoint about each video, and "Keep playable video" (a Code node) keeps it only on a `200`, so a video that can't play on our page is never saved. *Added in review.*
- **Form:** two optional fields, "YouTube video" and "Original recipe URL", under "Image URL", checked in the browser with the same rules, and filled in when editing.
- **Recipe page:**
  - Order, top to bottom: the title and description; the video, when there is one, full width as the page's main element; one bar ("About this recipe") with tags, time, servings, "View original recipe", the heart, and Edit and Delete for your own recipe; then the photo above the ingredients on the left and the steps on the right (stacked on a phone). Without a video there is simply no player. *Changed in review; see the decisions.*
  - The video: a 16:9 `<iframe>` from `https://www.youtube-nocookie.com/embed/<id>` with a `title`, lazy loading and `allowfullscreen`.
  - The source link: "View original recipe", opening in a new tab (`rel="noopener noreferrer"`).
  - Without them: nothing of either shows.
- **Cards:** a "▶ Video" badge on the photo of a recipe whose video the page can play. *Added in review.*
- **Local data reset** (Claude runs it during validation): after `alembic upgrade head`, `DELETE FROM recipes` in the local `recipes` database, then the import webhook called in a loop until there are at least 50 recipes (50–52: a call adds up to 3 random meals, and TheMealDB sometimes repeats one, so about 17–20 calls; at most 30); "Embed recipes" embeds them as usual. The list shows 12 recipes at a time, so 50 take four clicks on "Load more", and scrolling gets a real test. The README gives the same loop.
- **Tests:**
  - Backend: each valid video form accepted, invalid ones (another site, `http`, a wrong id length, a playlist link) give `422`; a bad `source_url` gives `422`; `PUT` saves and clears both; import saves both and turns a bad video link into null, still `201`; the existing model-versus-migration test covers the new columns.
  - Vitest: the import's Code node, read from `n8n/import-recipes.json` and run on a sample meal (links mapped, empty strings → null), and the "Keep playable video" node (only a `200` keeps the video); the recipe page with a video (iframe with the nocookie address, title then video then photo, link and heart in the bar) and without (no iframe, no link); the badge only on a card with a video; the form's video error and the links sent in the body.
- **README:** the two links in the API and data model sections, and the local reset steps.

## Scope out
- Videos from sites other than YouTube; uploading videos
- Changing the MCP tools (the links are optional, and `get_recipe` returns them already, through the API)
- Search or embedding over the links; anything live (Phase 9)

## Decisions
- **The user chose:** the video full width on the recipe page; the n8n mapping tested by Vitest running the exported Code node; Claude runs the local reset, with 50 recipes so the list has real scrolling; at first no badge on cards (changed in review).
- **One function finds the video id** (`youtube_id` in `schemas/recipe.py`, `youtubeId` in the frontend), used both to check a link and to build the embed address. In Kotlin terms: a pure function that returns `String?`, null meaning "not a valid video link".
- **Import is lenient, the form is strict:** a user gets a `422` and can fix a link; n8n can't, so a strange link from TheMealDB becomes null rather than losing the recipe. A bad `strSource` still gives `422`, as `tech-stack.md` says for `source_url`, the same as `image_url` today.
- **The Code node is tested by running it:** the test takes `jsCode` from the JSON and runs it with `new Function('$input', code)` and a fake `$input.all()`, so the test checks the very code n8n runs.
- **`youtube-nocookie.com`** sets no cookie until the video is played. The iframe sends `referrerpolicy="strict-origin-when-cross-origin"`, because YouTube refuses embeds that send no referrer.
- *Found during the build:* the local n8n workflow wasn't published, and Claude may not read the webhook secret from `.env`, so the reset ran the same workflow through its "Run by hand" trigger (once through the n8n MCP server, then `n8n execute` in the container, in a loop that stopped at 50) instead of the webhook. The workflow in n8n got the new Code node first. The README loop uses the webhook, as before.
- *Found during the build:* after a change of Wi-Fi, Colima's DNS stopped answering IPv6 lookups, and n8n couldn't reach TheMealDB. Switching back to the earlier network fixed it; nothing in the project changed.
- *Found during the build:* 2 of the 24 imported meals without a video had a link that the strict rule refuses: a YouTube Shorts link and a `watch?v=` link with `&ab_channel=…` after the id. Both are saved as null, as `tech-stack.md` says. Accepting them would change the rule in `tech-stack.md`, so it's left for the user to decide.
- *Found during the build:* the break-on-purpose check showed that no test refused a `?v=` link on another host. A test case for `youtube.com.evil.example` was added.
- *Found during the build:* in Playwright's test browser on a Retina Mac, the YouTube player inside the frame is laid out at twice its size, so the play button sits in the corner. A bare `<iframe>` without the app's CSS does the same, and with the Mac's real pixel ratio (2) the player fits and plays. It's the test browser, not the page.
- *Found in review:* with the video under the photo block, the page's hierarchy was off. The user asked for the video on top and prominent, then the photo and one element with tags, the original link and the heart, and a badge on cards. The first try (photo beside an info card) left the card floating in empty space beside a large photo, so the info became a full-width bar under the video, and the photo moved above the ingredients. Without a video the photo is smaller than before (the ingredients' width), so both kinds of recipe share one layout.
- *Found in review:* some imported videos showed YouTube's "Playback on other websites has been disabled by the video owner". The user chose to drop such videos. YouTube's oEmbed endpoint tells without a key: of the 33 local videos, 29 answered `200`, 3 answered `401` (embedding off) and 1 `404` (removed). The import now checks each video before saving it, and the 4 local ones were set to null by hand with one `UPDATE`. The check is in n8n, not the backend, so the backend still calls no outside website, and a user's own link isn't checked; a user sees the problem on their page and can remove the link.
- *Found in review:* the photo was tried in the video's place for recipes without one (a 16:9 box at the top), but the user found it too prominent. Without a video the page now simply has no player, and the photo stays small above the ingredients, as with a video.
