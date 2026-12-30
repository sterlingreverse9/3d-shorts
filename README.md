# 3D Shorts (Zack D style)

## Workflow (every new short)
1. Script: Claude writes an ElevenLabs-ready script (Hindi in Devanagari) using the format below; decide it together with the user.
2. Audio: user gives the audio to Claude in chat. Audio is NOT uploaded to GitHub.
3. Video: Claude writes scenes/NAME.py timed to the audio, then starts renders itself by writing render.txt. User approves stills. After the full render, user downloads short.mp4 from Actions > Artifacts and sends it in chat; Claude adds the audio with ffmpeg and returns the final short.
If the audio is not in that chat, ask the user to attach it again.

## Starting a render
Write one line to render.txt: `SCENE MODE NUMBER`, e.g. `popcorn stills 2` or `popcorn full 3`. Raise NUMBER every time, or the file does not change and nothing starts.
- stills : 3 frames for approval
- full : 20 parallel jobs, then one silent MP4 (in Artifacts)
Manual start also works: Actions > Render > Run workflow.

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
- .github/workflows/render.yml : parallel render (Zapier cannot edit it; give the user the text to paste)

## Rules
- 1080x1920, 24 fps
- One clear subject, close-ups, slow camera push, soft blurred background
- Subjects must look like the real thing; a plain sphere is only for setup tests
- Captions in Roman Hinglish
- Approve stills before a full render
- Only add a scene file; change lib/ only for reusable improvements
- When an improvement or feedback is final, update the repo and add it under Lessons

## Model licences (must allow monetised videos)
| file | source link | licence |
|---|---|---|
| assets/popcornsmall.glb (simplified copy) | https://sketchfab.com/3d-models/popcorn-c2612dddc7034e1b9b590c8cd85a92b5 | CC BY 4.0, credit in description: "Popcorn" by majdsalman (simplified) |

## Lessons
- Script for ElevenLabs: give plain spoken text only, with no Hook/Connector/Base/CTA labels or headings.
- GitHub web upload takes max 25 MB: send bigger .glb models in chat, Claude simplifies them, user uploads the small file.
