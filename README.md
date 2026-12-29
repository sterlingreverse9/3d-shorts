# 3D Shorts (Zack D style)

## Structure
- lib/common.py : reusable setup, lights, camera, captions, model import, render
- scenes/NAME.py : one file per short
- assets/ : .glb models (note each licence below)
- .github/workflows/render.yml : parallel render

## Render
Actions tab > Render > Run workflow > scene name > mode
- stills : 3 frames for approval
- full : 5 parallel jobs, then one MP4 (in Artifacts)

## Rules
- 1080x1920, 24 fps
- One clear subject, close-ups, slow camera push, soft blurred background
- Approve stills before a full render
- Only add a scene file; change lib/ only for reusable improvements

## Model licences (must allow monetised videos)
| file | source link | licence |
|---|---|---|

## Lessons
