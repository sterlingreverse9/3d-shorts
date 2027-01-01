# 3D Shorts (photoreal explainers, any topic)

These instructions apply to EVERY short, whatever the topic. Goal: it looks like real footage, with the explanation laid cleanly on top.

## Never repeat (mandatory for every short; tick each one before render)
1. **Preview with the real thing.** Check every camera against the real posed meshes at their final scale, never simple stand-in shapes. A small software rasterizer in chat works without Blender.
2. **Nothing blocks the subject.** Hands, characters, props, walls and clutter stay out of the line between camera and the thing being explained. Hands stay small in frame.
3. **No black or blurred-out shot.** Camera is never inside a mesh. Every interior or enclosed shot uses a cut-away and a fill light that follows the camera.
4. **Test what cannot be previewed.** Say plainly what was not tested. Check names of bones, parts and sockets against the real files before the render starts.
5. **No job near 6 hours.** A killed job uploads nothing and loses ALL its frames. Use about 80 chunks (20 run at once); estimate from the first finished frames.
6. **Recover, do not restart.** Count missing or bad frames from the chunk lists, re-render only those in a separate workflow and merge them with the old run's artifacts.
7. **Review before "done".** Check frames across the whole video and run black-frame detection; say honestly if it should not be uploaded yet.
8. **Instructions to the user** on a phone name the exact link and buttons.

## Core principles
1. **Real beats stylized.** No cartoon look: no low-poly, toon or flat models, no candy colours, no rubbery motion.
2. **Models first, code last.** Every visible object comes from the most detailed licensed model or scan available. Code is for animation, cameras, lights, placement, effects and overlays. Build an object in code only if no usable model exists and it is small or far away, and tell the user which one and why.
3. **Show what is said.** When the voice names something, it is on screen, large and moving.
4. **Be honest.** If a shot cannot look real with the assets or render time, say so before rendering and change the shot. Say what was not tested or checked.

## Workflow (every new short)
1. Read this README.
2. **Script:** Claude writes an ElevenLabs-ready script (Hindi in Devanagari, format below) and finalises it with the user.
3. **Asset list:** Claude lists EVERY visible object (hero subject, parts, humans, environment, background props, ground, sky, effects) and asks the user for all the models in one go, with exact page links and licence (never "search for it"). Mark each must-have or nice-to-have.
4. User uploads to https://github.com/sterlingreverse9/3d-shorts/upload/main/assets (one file at a time, max 25 MB; bigger: send in chat, Claude shrinks it).
5. **Audio:** Claude mixes voice, effects and music in chat and the user uploads that file at https://github.com/sterlingreverse9/3d-shorts/upload/main/audio as NAME.mp3. First the user attaches the voice file in chat (needed for timing).
6. **Render:** Claude writes a shot list, then scenes/NAME.py timed to the audio, and starts the FULL render by writing render.txt. No stills step, no approval. Audio must be uploaded before render.txt is written.
7. **Review:** user sends the MP4 in chat; Claude checks frames across the whole video, reports problems honestly and fixes them.

If audio/NAME.speed exists (e.g. 1.25), final video and audio are sped up by that factor.

## Asset requirements (check before accepting a model)
- Highest detail available, PBR textures (base colour, roughness, metallic, normal), prefer 2K or higher.
- Photo-scanned or realistic, never stylized.
- Parts that must move are separate meshes; humans and animals are rigged (with animations if possible).
- Interiors are modelled if any shot goes inside or cuts it open.
- Licence allows monetised videos (CC0 or CC BY; no NC). Record it in the table below.
- Sources: Sketchfab, and Poly Haven (CC0) for HDRIs, textures, plants, rocks and props; the render job can download Poly Haven files at run time.
- If a file is too big, shrink textures to 2048 px first, 1024 px only if still too big. Keep the geometry.

## Realism standard
**Light and sky:** a real HDRI matching the location and time of day; sun direction matches it. Indoors: motivated lights (window, lamp, stove). Soft contact shadows, reflections on glossy things.

**World:** real scale in metres. Photo-scanned ground and walls. Plants and props are real models with varied size and rotation. Three depth layers: soft foreground, sharp subject, detailed background. Nothing floats or appears without its surroundings.

**Materials:** wear on everything: dirt, scratches, fingerprints, dust, oil, stains, uneven roughness, edge wear. Subsurface for skin and food, correct glass and liquids. Break up texture repetition.

**Camera:** real lenses, depth of field, motion blur, slight hand-held or mounted-camera shake, subtle exposure changes, mild film grain and lens effects. Low, natural viewpoints as a real camera operator would choose.

**Motion:** weight and inertia (acceleration, settling, suspension, recoil); use physics simulation (rigid body, cloth, fluid) where things fall, break or pour. Small secondary motion: wind in grass, cables, vibration. Nothing moves at perfectly constant speed or stops dead.

**Effects:** fire, smoke, steam, dust, water and sparks as volumes, simulations or textured alpha sprites; soft and fading, never solid balls or lines.

**Humans:** realistic models with natural poses that act (grip, look, react). If no good one exists, show hands only, a distant figure, or no human.

**Render:** Cycles, AgX or Filmic for the 3D pass, denoising, start at 64 samples with no visible noise or flicker, 1080x1920, 24 fps. Jobs must finish within GitHub's 6 hour job limit: estimate from the first job.

**Sound:** realistic effects on every action and impact, ambience for the location, quiet licensed or self-made music; about -14 LUFS, peaks below -1 dB.

## Research before building
Look at real photos of the subject and location and write down what makes them look real (colours, wear, light, how things move). Check the facts of the explanation.

## Script format
Viewer is doom-scrolling and will swipe if bored. Target length: 40-45 sec (longer is fine if the user accepts).
- **Hook (3-5 sec):** strongest possible attention grab, peak emotion and curiosity.
- **Connector:** right after the hook, buy about 10 sec before explaining.
- **Base:** the main content, with a new curiosity bump every few seconds; explain the why.
- **CTA:** no generic "like and subscribe"; give a tempting reason.
- Keep promises made in the hook and CTA; keep facts correct.
- "How to" topics: basic to advanced, one step at a time; show the failure, then the fix.
- Give plain spoken text only, with no section labels.

## Shots and explanation
- Plan one row per sentence: shot, angle, what moves, environment, details. New shot or angle every 2-3 sec; neighbouring shots never look alike.
- Frame 1 shows the main subject large and recognisable, mid-action.
- Subject fills 60-80% of frame width; compute camera distance from its bounding box in code.
- Anything inside something needs a cut-away or see-through shell.
- One subject keeps one design; changes happen on screen with a transition.
- Overlays (captions, labels, leader lines, highlights, arrows) are a separate sharp pass, few at a time, never covering what they explain or a face. Captions: Roman Hinglish, max 3-4 words, one key word in colour.

## Checks before render (in code where possible)
- Every file path and helper name the scene uses exists.
- Subject in frame; ray cast from camera to each label anchor is clear; no prop blocks the subject or a human.
- Camera never goes through the ground or objects; objects rest on surfaces without intersecting.
- Each rule above is really done in the code; report anything skipped.

## Starting a render
Write one line to render.txt: `SCENE MODE NUMBER`, e.g. `popcorn full 3`. Raise NUMBER every time, or nothing starts. A new render cancels the previous one.
- full: 20 parallel jobs, then one MP4 with audio (Actions > Artifacts). Default.
- stills: preview frames, only if the user asks.
Manual start: Actions > Render > Run workflow.
Before the next full render, change render.yml to about 80 chunks (rule 5 above).

## Structure
- lib/common.py: reusable setup, lights, camera, captions, model import, render
- scenes/NAME.py: one file per short (change lib/ only for reusable improvements)
- assets/: models; audio/: NAME.mp3 and optional NAME.speed
- .github/workflows/render.yml: parallel render (Zapier cannot edit it; give the user the text to paste)

When an improvement or feedback is final, update the repo and add it under Lessons. Write lessons so they apply to any topic.

## Model licences (credit in the video description)
| file | source link | licence and credit |
|---|---|---|
| assets/popcornsmall.glb | https://sketchfab.com/3d-models/popcorn-c2612dddc7034e1b9b590c8cd85a92b5 | CC BY 4.0, "Popcorn" by majdsalman (simplified) |
| assets/corn_kernel.glb | https://sketchfab.com/3d-models/corn-kernel-a68693ef745547bc82a6cce024b648a2 | CC BY 4.0, "corn kernel" by JJJimmyJam |
| assets/popcorn_box.glb | https://sketchfab.com/3d-models/popcorn-box-ba3aa6fe93b143f693ffd8e463cc61e0 | CC BY 4.0, "Popcorn box" by adLucem |
| assets/plane.glb | https://sketchfab.com/3d-models/ryan-spirit-of-st-louis-a6f46bc2c5dc4b23b964c4519acda401 | CC Attribution, "Ryan Spirit of St. Louis" by helijah |
| assets/engine.glb | https://sketchfab.com/3d-models/radial-7-cyl-diesel-engine-f5e004dd0ef54ac580b27f04c22b9f40 | CC Attribution, "Radial 7-cyl Diesel Engine" by jxstnxlll |
| assets/pilot.glb | https://sketchfab.com/3d-models/pilot-world-war-1-018dba3dd728483cbfd76b1a6fa5ab52 | CC Attribution, "Pilot - World War 1" by JohnyxTR |
| assets/girl.glb | https://sketchfab.com/3d-models/free-stylized-cartoon-girl-rigged-character-dcaa822909ae4e04ad7eb85bc371a8c4 | CC BY 4.0, "Free Stylized Cartoon Girl Rigged Character" by Canino3d (stylized: do not reuse) |
| assets/hangar.glb | https://sketchfab.com/3d-models/runway-and-hangar-cf6a8925f591421a9b82c28c61ad4c47 | CC BY 4.0, "Runway and Hangar" by Derek.Dziedzic |
| assets/cockpit.glb | https://sketchfab.com/3d-models/spitfire-with-cockpit-v3-ffc34b5d88554d9c8f637ea8feed12ad | CC BY 4.0, "Spitfire with cockpit V3" by TonyWony |
| assets/panzer_iv (1).glb | https://sketchfab.com/3d-models/panzer-iv-098195c920b645e3af7ae7a744caeda2 | CC BY, "Panzer IV" by Greg McKechnie (textures recompressed) |
| assets/panzer_iv_tank_with_interior_rigged.glb | https://sketchfab.com/3d-models/panzer-iv-tank-with-interior-rigged-b9d3e6fecae24d3d9f68cc806ec8d2fc | NON-COMMERCIAL free use, by LuiWolff: needs the author's permission for monetised video (user handles) |
| assets/hand_with_gloves.glb | https://sketchfab.com/3d-models/hand-with-gloves-5a6a434b8ec943ffacc581358781eecb | listed as CC BY (check page), by JUST |
| assets/forest_house_ruin (1).glb | https://sketchfab.com/3d-models/forest-house-ruin-d19549af2c6c45638cedaa70f805414b | listed as CC BY (check page), by matousekfoto (geometry data compacted) |
| assets/set_of_4_concrete_rubble_chunks.glb | https://sketchfab.com/3d-models/set-of-4-concrete-rubble-chunks-0d654a6e33624665ad20c5191f5d9d95 | listed as CC BY (check page), by matousekfoto |
| assets/pile_of_brick_3d_scan.glb | https://sketchfab.com/3d-models/pile-of-brick-3d-scan-d2bf6fa937e6452c87c7b56ce51901a5 | listed as CC BY (check page), by grafi |
| assets/a_pile_of_sand.glb | https://sketchfab.com/3d-models/a-pile-of-sand-107f6a1f6aa74449bcd32ef136311d86 | listed as CC BY (check page), by 3dhdscan |

## Lessons
- Models with captions alone look bad: the animation and world carry the video.
- Cartoon-looking results came from code-built objects, ball-shaped trees, flat ground, a cockpit panel with no cabin around it and a stylized character. Use real models.
- The user wants photoreal video and the best quality: ask for all useful models up front.
- A written rule the scene code skips does not count.
- Time captions and shots from pauses in the mp3 (ffmpeg silencedetect) matched to script lines.
- Script tone the user liked once (roast style): rude playful hook, show the viewer's mistakes, explain why, punchline plus subscribe threat. Use only if it fits the topic or the user asks.
- The video job checks out the commit that started the run: upload audio first.
- Exit code 139 after the last frame = bpy crashing on shutdown; end with os._exit(0).
- Past failures behind the "Never repeat" list: interior shots pitch black or hidden by stowage; giant hands covering controls after previewing with thin stand-ins; one black shot; two jobs killed at 6 hours, losing 109 frames.
