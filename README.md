# 3D Shorts (Zack D style)

## Workflow (every new short)
1. Claude writes an ElevenLabs-ready script (Hindi in Devanagari) using the format below.
2. User generates the audio and sends it to Claude.
3. Claude makes the full short: scene file timed to the audio, stills approval, full render, audio added.

## Script format
Viewer is doom-scrolling and will swipe if bored. Target length: 40-45 sec.
- **Hook (3-5 sec):** strongest possible attention grab, peak emotion and curiosity.
- **Connector:** right after the hook, buy about 10 sec of time before explaining.
  Example: hook "Blinkit walon se goli mangwayi thi, inhone drugs bhej diye", connector "10 second do, main explain karta hoon".
- **Base:** the main content. Retention keeps falling, so add a new curiosity bump every few seconds.
- **CTA (ending):** no generic "like and subscribe". Give a tempting reason to like/comment/share/subscribe.
- Keep promises made in the hook and CTA; keep facts correct.

## Structure
- lib/common.py : reusable setup, lights, camera, captions, model import, render
- scenes/NAME.py : one file per short
- assets/ : .glb models (note each licence below)
- .github/workflows/render.yml : parallel render

## Render
Actions tab > Render > Run workflow > scene name > mode
- stills : 3 frames for approval
- full : 5 parallel jobs, then one MP4 (in Artifacts)

The workflow does not add audio yet (to do with the first real short).

## Rules
- 1080x1920, 24 fps
- One clear subject, close-ups, slow camera push, soft blurred background
- Approve stills before a full render
- Only add a scene file; change lib/ only for reusable improvements

## Model licences (must allow monetised videos)
| file | source link | licence |
|---|---|---|

## Lessons
