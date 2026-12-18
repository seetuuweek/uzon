---
name: countryball-video-byxmz
description: Build vertical (1080x1920, ~23 s) "What If X Ate 5 Neighbours" countryball map Shorts/Reels for the What If ByXMZ channel (YouTube + @seetuuweek1 Instagram) — satellite map, countryball eats neighbours, dopamine mechanics, TTS, IG dance mix, cover, vidIQ upload. Use when asked to prepare daily videos ("N декабрь учун иккита видео тайёрла").
---

# countryball-video-byxmz

Pipeline that produced the Dec 15–21 videos. Everything is code; no Blender needed.

## Setup (once per container)
`sh tools/setup.sh` — installs libs, Natural Earth polygons (/tmp/ne_data), Kokoro TTS models (/tmp/kokoro_models). `/tmp/sat/bmng.jpg` (NASA Blue Marble, 21 MB) is not stored here; copy it from an earlier scratchpad or download it.
Pick a work dir (scratchpad) and `export CB_WORK=<dir>`.

## Make a video
1. Copy an example from `examples/mk2_run3.py` (Luxembourg/Italy) and edit a spec dict: `main`, `players` (6 ISO3), `home` (lon,lat of each ball), `area`, `pop`, `order` (5 victims; the last one is "dessert" and the biggest), `lines` (8 short lines, hook <= 2 s, last line = binary vote question), `beats` (headline/emoji/stat/key words), `ct` (lon0,lon1,lat0,lat1 of the map crop), `center`, `ub` (flag-fill bbox), `cam` (per beat `(t, lon, lat, zoom)`; bigger zoom = closer; tiny country ~160-260, single country 60-120, wide shot 25-40).
2. `cd $CB_WORK && python3 <skill>/examples/mk2_runN.py` → writes DIR/ with config. It wipes DIR/vo each time.
3. TTS: `cd DIR && SPEED=1.05 python3 <skill>/tools/tts_lines.py .` (voice am_michael).
4. Preview: `python3 DIR/build_eat.py DIR 1,3.5,6,9,12,15,18,21` → DIR/grid.png. Look at it. Common fixes: headline of 3 lines (shorten), last-beat colour unreadable (rblu=(230,50,50)), chip text vs counter mismatch.
5. Render: `sh <skill>/tools/render.sh "DIR outname"` (outname WITHOUT .mp4; must equal spec `out` minus .mp4). Produces DIR/outname.mp4 (YouTube) and ig/DIR_dance.mp4 (Instagram, music snip2 at 0.7). Wait for ALLDONE (~4 min per video).
6. Cover: edit the J list in `tools/make_cover.py` (name, video path, frame t, 2 text lines) → covers/up_NAME.jpg (720x1280, <2 MB). Do not claim a victim the video does not show.

## Content rules (from the channel analysis)
- Only rivalry audiences break 10K (Balkans/E. Europe, Nepal-India, Kazakhstan). Flag/history/science videos die (0.1–2.5K). Sequels decay (Bulgaria 36→28→13K).
- Hook: contrast ("tiny X ate Y"), one big number, binary vote question at the end. Avoid Ukraine/war topics and "revenge" on friendly pairs. Check borders (Romania video once showed Slovakia as a neighbour).
- Never publish the same topic twice. Two videos/day: 14:00 and 18:00 Asia/Tashkent.
- Viral references in the niche (Gosudarst "X be like" 6–7M, "Question for Luxembourgers" 1.4M, "Whose time is it" 1.9M) are different genres (animated balls, single-number gimmicks); this engine only does the map-conquest genre.

## Publish (vidIQ, never Metricool)
cover: Higgsfield media_upload → curl PUT (Content-Type image/jpeg, If-None-Match: *) → media_confirm → vidiq_upload_image. Video: vidiq_video_upload localFile → `sh tools/vup.sh FILE SIZE 'URL' video/mp4 UPLOADID` (decode the %-escapes from the printf command) → vidiq_video_upload {uploadId} until ready. Then vidiq_social_post_draft_create (YouTube public + publishAt +05:00, thumbnailImageId; Instagram publishAt Z with the dance file), SHOW the draft, publish only after the user approves. YouTube via vidIQ: 3 uploads/day, resets 08:00Z. YouTube `scheduledFor: null` after publish is cosmetic; the video still goes public on time. Instagram has no cover via API.

## 3D version (Blender, bpy via pip)
`blender/b3d_scene.py` renders the same story in 3D with Cycles CPU (no GPU/EEVEE here): satellite ground, countries extruded with their flags underneath and white borders, 3D countryballs with eyes, billboard name labels, camera path from the spec `cam`. Env: `SPEC` (spec dict name from examples), `STARTS` (beat start times printed by build_eat preview), `TOTAL`, `MODE=anim|frames`, `TIMES`. ~3 s/frame at 720x1280 (~30 min per 23 s video). `blender/b3d_overlay.py` adds headline, NEXT pill, pips, km² counter, caption and the 2D mix.wav audio. Paths inside both scripts point to /tmp/b3d and the old scratchpad: adjust before reuse. Flags PNGs must be exported to /tmp/b3d/flags/ISO.png first (see engine/flags_*.py).

## Music
`music/snip2.wav` is a song excerpt and is git-ignored on purpose (copyright). render.sh needs a licensed track at music/snip2.wav.
