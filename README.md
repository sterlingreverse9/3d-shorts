# 3D Shorts (Zack D style, photoreal)

## Workflow (every new short)
1. Script: Claude writes an ElevenLabs-ready script (Hindi in Devanagari) using the format below; decide it together with the user.
2. 3D models: Claude asks the user for .glb models of the main subjects, with exact page links and licence. User sends them in chat or uploads to https://github.com/sterlingreverse9/3d-shorts/upload/main/assets (bigger than 25 MB: send in chat, Claude simplifies). Claude builds only simple things in code.
3. Audio: Claude gives the upload link https://github.com/sterlingreverse9/3d-shorts/upload/main/audio ; user uploads NAME.mp3 there AND attaches it in chat (Claude needs it in chat for timing). Repo is public.
4. Video: Claude plans a shot list (see Graphics playbook), writes scenes/NAME.py timed to the audio and starts the FULL render directly by writing render.txt. No stills step and no approval. A new render cancels the previous one. The full render adds audio/NAME.mp3 itself; user downloads the finished short.mp4 from Actions > Artifacts.
If audio/NAME.speed exists (e.g. 1.25), the final video and audio are sped up by that factor.

## Starting a render
Write one line to render.txt: `SCENE MODE NUMBER`, e.g. `popcorn full 3`. Raise NUMBER every time, or the file does not change and nothing starts.
- full : 20 parallel jobs, then one MP4 with audio (in Artifacts). Default.
- stills : preview frames, only if the user asks
Manual start also works: Actions > Render > Run workflow.

## Realism standard (mandatory; wins over anything below)
The user wants realistic video, not cartoon. Target: looks like real footage.

**What looked cartoon in the landing short (never repeat)**
- Trees made of green balls, flat plain grass, simple sky
- Plane built from smooth shapes in code
- Cockpit as a flat board with gauges, floating with no cabin around it
- Stylized cartoon character; thin line speed streaks and dash airflow

**Assets**
- Every visible object is a detailed PBR model (colour, roughness, normal maps) or a scanned asset. No stylized or low-poly models. No code-built hero objects or props.
- Main subject: one high-detail model with separate moving parts (and real interior if a shot goes inside). Check this before choosing it.
- Sky and light: a real HDRI. Ground, road, grass, rock: photo-scanned PBR textures. Trees and grass: real models, instanced.
- Use Poly Haven (CC0) for HDRIs, textures and props; the render job can download them at run time.
- Humans: realistic models with natural poses. If none is good enough, show hands only, a far figure, or no human.

**Look**
- Cycles with denoising, enough samples that there is no noise or flicker (start at 64, adjust to render time).
- Filmic/AgX view transform for the 3D pass; sun direction matches the HDRI.
- Surfaces get wear: dirt, scratches, oil, tyre marks, panel lines, uneven roughness.
- Real scale in metres, real camera lenses, correct depth of field and motion blur.

**Motion**
- Physics-like weight: acceleration, suspension compression on touchdown, small camera shake as if hand-held or mounted.
- Smoke, dust and tyre smoke as soft volumes or alpha sprites.

**Explanations**
- Labels, arrows and captions stay as a thin clean overlay on top of the realistic picture. Use few at a time.

**Honesty**
- If a shot cannot look real with the available assets or render time, say so before rendering and change the shot.

## Script format
Viewer is doom-scrolling and will swipe if bored. Target length: 40-45 sec.
- **Hook (3-5 sec):** strongest possible attention grab, peak emotion and curiosity.
- **Connector:** right after the hook, buy about 10 sec of time before explaining.
  Example: hook "Blinkit walon se goli mangwayi thi, inhone drugs bhej diye", connector "10 second do, main explain karta hoon".
- **Base:** the main content. Retention keeps falling, so add a new curiosity bump every few seconds.
- **CTA (ending):** no generic "like and subscribe". Give a tempting reason to like/comment/share/subscribe.
- Keep promises made in the hook and CTA; keep facts correct.
- For "how to make X" topics: go basic to advanced, one part at a time. Each new part fixes a visible problem (board crashes -> add wing -> it flips -> add tail).

## Structure
- lib/common.py : reusable setup, lights, camera, captions, model import, render
- scenes/NAME.py : one file per short
- assets/ : .glb models (note each licence below)
- audio/ : NAME.mp3 and optional NAME.speed
- .github/workflows/render.yml : parallel render (Zapier cannot edit it; give the user the text to paste)

## Rules
- 1080x1920, 24 fps
- One clear subject, close-ups, soft blurred background
- Subjects must look like the real thing; a plain sphere is only for setup tests
- Captions in Roman Hinglish
- Only add a scene file; change lib/ only for reusable improvements
- When an improvement or feedback is final, update the repo and add it under Lessons

## Graphics playbook (mandatory; the popcorn short's graphics were rated trash)
Models + captions + audio is not a video. The animation and world must be Claude's own work.

**Plan first:** one row per spoken sentence: shot, camera angle, what MOVES, environment, tiny details. If a row shows only a model standing or spinning, redo it. New shot or angle every 2-3 sec.

**Hook (first 3 sec):** start in the middle of the action (something cracking, bursting, rushing at the camera), never a still object.

**Show the sentence:**
- Heat: flickering flame, glowing pan, popping oil bubbles, rising steam
- Pressure: object swells and shakes (shape keys), glowing cracks spread, camera shake
- Burst: shell splits into flying pieces, flash, shockwave ring, debris, short slow motion
- Inside views: cross-section with moving particles, camera flies from outside to inside

**Environment:** every shot has a floor or surface plus background props with depth (kitchen counter, stove, cinema seats). No empty dark backdrop.

**Tiny details (add several in every shot):**
- Floating dust, crumbs, salt grains, sparks
- Water droplets, oil shine, scratches and stains on surfaces
- Foreground objects slightly out of focus, contact shadows
- Secondary motion: things bounce, wobble, settle; nothing stops dead
- Anticipation before a big action
- Small gags that fit the line (a kernel trembling, a piece flying past the lens)
- Pulsing glow, lens flash on impacts, light flicker from flame

**Look:** PBR textures with bump on every material, subsurface for food and skin, warm key + cool rim light set per shot, natural real-world colours, motion blur on fast action.

**Camera:** macro push-ins, top view, low angle, orbit, whip and zoom transitions between shots, shake on impacts. Not only a slow push.

**Captions:** max 3-4 words at a time, key word in a colour, small pop-in animation.

**Self-check in code before starting:** subject stays inside the frame, captions are not covered, every shot has movement, environment and tiny details. Keep render time reasonable by instancing small particles.

## Quality upgrades (mandatory for every topic)
**Framing**
- Frame 1 shows the main subject large, bright and recognisable. It must read as a thumbnail with the sound off.
- The subject fills 60-80% of the frame width. Compute each camera distance from the subject's bounding box in code, never by guess.

**Everything named must be visible**
- When the voice or a label names a thing, that thing is on screen, unblocked and large. Anything inside another object needs a cut-away, see-through shell or opening.
- Check in code (ray cast from camera to label anchor, on several frames) and fix failures before rendering.

**World**
- No primitive shape may stand in for a real object, in background props too: build irregular forms with detail or use licensed models.
- Three depth layers in every shot: soft foreground, sharp subject, detailed background. No large bare floor or wall.
- Props and surfaces vary in size, rotation and colour. Every set matches its location; no object floats in an unrelated place.

**Effects and materials**
- Dust, smoke, steam and splashes are soft, semi-transparent and fading (volume or alpha sprites), never solid balls.
- Check texture scale on each shape: curved surfaces must not get stretched or speckled patterns. Imported models with no material get one.
- Arrows and outlines are thick, 3D, animated, and never cover the thing they explain.

**Camera and continuity**
- Depth of field and motion blur are required. Draw captions and labels as a separate overlay pass so they stay sharp.
- One subject keeps one design through the whole video. A change of look happens on screen as a transformation, never as a sudden swap.
- Every appearance or disappearance has a transition (fly in, build, morph, wipe). Vary shot type so two neighbouring shots never look alike.
- Humans and hands act (grip, point, react) and never just stand.

**Sound**
- Add a sound effect on each impact, assembly and transition, plus quiet licensed or self-made music under the voice.
- Final mix about -14 LUFS, peaks below -1 dB. Claude mixes it in chat; the user uploads that file as audio/NAME.mp3.

## Reference quality bar (from "15 Parts That Turn a Wooden Board Into an Airplane")
Use these in explainer / build-up shorts.
- **Part labels:** dark box with bold part name + one short line of what it does, thin leader line ending in a dot on the part.
- **Highlight:** yellow glowing outline on the part being talked about.
- **Spotlight:** darken and desaturate the background while one control or part is explained.
- **Motion arrows:** curved or straight arrows showing flip, turn, lift, direction of each control surface.
- **Assembly:** each new part flies or is lowered into place (crane, snap-in), with dust or bounce.
- **Inside views:** cowling opens to show the engine, cut-away body shows frame and cables, windows in wings show fuel tanks.
- **Fail then fix:** show the crash, flip or skid before adding the part that solves it.
- **Outdoor world:** blue sky with realistic clouds, hazy horizon, patchwork fields, trees, dense grass, runway with markings and cracks.
- **Materials:** wood grain; brushed metal with panel lines and rivets; strong accent colour (red) on moving parts; glass windscreen.
- **Life:** pilot who moves the stick, spinning propeller, gauge needles that move, cockpit point-of-view shot.
- **Captions:** 2-3 words in a dark rounded box, key word yellow.
- **Ending:** hero flying shot + end card asking what to build next.

## Model licences (must allow monetised videos)
| file | source link | licence |
|---|---|---|
| assets/popcornsmall.glb (simplified copy) | https://sketchfab.com/3d-models/popcorn-c2612dddc7034e1b9b590c8cd85a92b5 | CC BY 4.0, credit in description: "Popcorn" by majdsalman (simplified) |
| assets/corn_kernel.glb | https://sketchfab.com/3d-models/corn-kernel-a68693ef745547bc82a6cce024b648a2 | CC BY 4.0, credit: "corn kernel" by JJJimmyJam |
| assets/popcorn_box.glb | https://sketchfab.com/3d-models/popcorn-box-ba3aa6fe93b143f693ffd8e463cc61e0 | CC BY 4.0, credit: "Popcorn box" by adLucem |
| assets/plane.glb | https://sketchfab.com/3d-models/ryan-spirit-of-st-louis-a6f46bc2c5dc4b23b964c4519acda401 | CC Attribution, credit: "Ryan Spirit of St. Louis" by helijah |
| assets/engine.glb | https://sketchfab.com/3d-models/radial-7-cyl-diesel-engine-f5e004dd0ef54ac580b27f04c22b9f40 | CC Attribution, credit: "Radial 7-cyl Diesel Engine" by jxstnxlll |
| assets/pilot.glb | https://sketchfab.com/3d-models/pilot-world-war-1-018dba3dd728483cbfd76b1a6fa5ab52 | CC Attribution, credit: "Pilot - World War 1" by JohnyxTR |
| assets/girl.glb (smaller textures) | https://sketchfab.com/3d-models/free-stylized-cartoon-girl-rigged-character-dcaa822909ae4e04ad7eb85bc371a8c4 | CC BY 4.0, credit: "Free Stylized Cartoon Girl Rigged Character" by Canino3d |
| assets/hangar.glb (smaller textures, runway removed) | https://sketchfab.com/3d-models/runway-and-hangar-cf6a8925f591421a9b82c28c61ad4c47 | CC BY 4.0, credit: "Runway and Hangar" by Derek.Dziedzic |
| assets/cockpit.glb (smaller textures, used as parked Spitfire) | https://sketchfab.com/3d-models/spitfire-with-cockpit-v3-ffc34b5d88554d9c8f637ea8feed12ad | CC BY 4.0, credit: "Spitfire with cockpit V3" by TonyWony |

## Lessons
- Script for ElevenLabs: give plain spoken text only, with no Hook/Connector/Base/CTA labels or headings.
- GitHub web upload takes max 25 MB: send bigger .glb models in chat, Claude simplifies them, user uploads the small file.
- For every new short: ask for 3D models first, give the mp3 upload link, and deliver the full short with audio.
- Ask the user if more models would help before the full render; they want the best-looking video.
- Run the full render directly; no stills step, no approval.
- Exit code 139 after the last saved frame = bpy crashing on shutdown; render() now ends with os._exit(0).
- Graphics feedback on the popcorn short: just placing models with captions looks bad. Follow the Graphics playbook, including tiny details.
- User wants higher graphics quality: follow the Reference quality bar (labels, highlights, arrows, assembly, inside views, detailed outdoor world).
- Time captions and shots by detecting pauses in the mp3 (ffmpeg silencedetect) and matching script lines to them.
- A written rule that the scene code skips does not count: check every Quality upgrades point against the code before starting a render.
- Script tone the user liked (landing short): rude roast-style hook to the viewer, explain the why of each step, show the viewer making mistakes, end with a punchline plus subscribe threat. A longer length (57 sec) was accepted for it.
- Give exact model page links, never "search for it".
- Upload the final audio BEFORE render.txt is written: the video job checks out the commit that started the run.
- Phone uploads failed for large GLBs: shrink textures to 1024 px first (20 MB -> 5 MB).
- Landing short was rated good, but the user wants future videos realistic, not cartoon: follow the Realism standard.
