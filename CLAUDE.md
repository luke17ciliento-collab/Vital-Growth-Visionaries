# Vital Growth Visionaries: video editing standing orders

Applies to every ad creative and social video edited in this repo. Tooling lives in `video-pipeline/`.

## Default style (owner's rule, 2026-10-23)
Simple, clean, TikTok/Instagram-native editing. Nothing flashy, because simple converts.
A reference video overrides this default only where it clearly shows something different.

In practice:
- Speaker on camera the whole time. Hard cuts only: no transitions, whooshes, spins or zoom ramps.
- Jump cuts: face-locked, one size change (wide ↔ tight). Never shift the eyes' position.
- Captions: small, white, sentence case, thin black outline, no plates, no word-by-word color highlights.
- On-screen text: at most one card at a time (white box, black sentence-case text), placed in empty space, never over the face.
- One graphic per idea. Use real proof (screenshots, numbers) over decoration. No emoji, no stickers, no animated badges.
- Sound effects: only a soft tick or pop when something appears. Nothing on every word.
- Color: natural. Convert iPhone HLG to BT.709 properly, then a light grade. Never oversaturated or crushed.

## Exception: VSLs (owner's rule, 2026-10-26)
VSLs are premium and flashy on purpose: Vox-style motion graphics and animated statistics charts.
- Look: paper texture, film grain, collage cutouts with white borders, highlighter swipes, and documents and sources shown on screen.
- Charts animate in and are built from real, cited data only. Every stat card shows its source.
- The talking head stays the backbone. Full-screen graphic scenes cut in on the key lines while the voice continues underneath.
- Everything else in this file still applies: plan first, wait for the OK, real proof, quality floor, one action at the end.

## Exception: trial reels (owner's rule, 2026-10-29)
Trial reels get animated word-by-word captions: the word being spoken turns pop yellow #FFD60A with a small scale pop (`video-pipeline/kcap.py`).
They're bigger and bolder than the default captions, with a black outline and one line at a time. Long-form versions keep the default captions.

## Playbook (owner's rule, 2026-11-04)
Read `video-pipeline/PLAYBOOK.md` before planning any video. It holds the retention, hook, on-screen-graphic, sound and funnel teachings from the owner's study reels. Where it and this file disagree, this file wins.

## Editing rules
1. One action, at the end.
2. Sound off: people know what it is in 2 seconds.
3. Copy how a reference moves, never what's in it.
4. Every scene proves its line. If it fits another video, it's in the wrong scene.
5. The point is the biggest thing on screen.
6. Real assets first. Text goes in during the edit, never inside AI images.
7. End on the line, and cut within half a second.

## Process
Plan first: a beat table (every moment, its timing, what's on screen) plus a contact sheet (one still per moment, all on one page). **Wait for the OK before rendering.**

## Quality floor (learned from the warning reel)
- Default delivery is 9:16 1080×1920 for Reels/TikTok. Make 16:9 only when asked.
- Never upscale. Every crop into the 4K source must be at least 1080 px wide (`video-pipeline/render_hq.py`, zoom ≤ 2.0).
- Apply light temporal denoise to foliage-heavy footage.
- Master: x264 CRF ≤ 14. Deliver the master itself (H.264, 1080×1920, 30fps, AAC 48k) as the upload file, named `*_IG.mp4`. Never send a squeezed HEVC copy for posting: Instagram re-encodes it again and it looks soft (owner's rule, 2026-11-02).
- Every upload file goes through `video-pipeline/ig_finish.sh` (owner's rule, 2026-11-09): H.264 High@4.2, BT.709 colour tags, 30 fps CFR, 1 s keyframes, ~16 Mbps capped at 20, AAC 320k. Untagged colour and level 5.0 were found on earlier deliveries.
- Trial reels must not read as duplicates (owner's rule, 2026-11-09, from the "10 hacks to pass the trial-reels duplicate detector" reference): besides a different hook and cover, each version gets a different variant. A is as cut. B is 1.05x speed (pitch kept), +3% brightness and a 3% punch-in. C is 1.08x speed, a warmer grade, a 5% punch-in and a trimmed start. Other options when a video allows: mirror the footage (before overlays), different caption font, different B-roll or overlay, a sticker, or a different opening shot.
- Instagram safe area (owner's rule, 2026-11-12, after text got cut off on a trial reel): on tall phones Instagram trims about 60 px off each side, its top bar covers about 250 px, the side buttons cover x > 910 from y 1150 down, and the caption and username cover below y 1600. Keep every caption, hook, tag and prop inside x 80–1000 (80–900 beside the buttons), y 260–1590. Apply trial-variant punch-ins to the footage before the overlays, never to the finished frame (`NOCROP=1 ig_finish.sh`). Covers keep their text inside the 3:4 grid crop (y 240–1680).
- Audio at -14 LUFS.
- Before sending, scan one frame per second, check frame count matches audio length, and confirm the cut lands within 0.5 s of the last word.

## Owner preferences on record
- Red and green flag graphics sit on the side the speaker points to.
- Keep the countdown and the big closing line on agency-review content.
- Blur client and lead names, business names and service details in any screenshot.
- Hooks are tested as three trial reels (warning, result, curiosity). The winner so far is warning ("If your agency does this, fire them").
- Hook text and covers (owner's rule, 2026-11-06): 3 hooks per video, warning red / result green / curiosity yellow, styled after the devinjatho "125x more views" trial-reel reference. Small white kicker line, one big extra-wide line in the color with a neon glow, white line under it, Archivo Black at 125% width (`video-pipeline/neon.py`). Covers use the same block, larger, over the finished board or frame.
- Brand colors: deep teal #0A8E89, bright teal #18BBA6, leaf green #53A853. Logo is in `video-pipeline/brand/`.
- Clone/two-person videos (owner's rule, 2026-11-11): both people stay in frame while either one answers, and whoever isn't talking is shown with his mouth shut and still (never a clip of him speaking).
