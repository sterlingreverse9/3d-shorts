# 3D Shorts (photoreal explainers, any topic)

These instructions apply to EVERY short, whatever the topic. Goal: it looks like real footage, with the explanation laid cleanly on top, and the viewer watches to the end.

## Quality level 2 (mandatory for every new short; overrides anything lower below)
The user wants higher quality in every new short and accepts longer render time. Never trade quality for speed; only the 6 hour job limit and honesty about cost still apply.

**Render settings**
- 192 samples minimum (256 for metal, glass, liquid or close-ups), adaptive threshold about 0.01, denoise with albedo and normal passes, motion blur on anything that moves.
- AgX for the 3D pass. Export H.264 CRF 16-18, AAC 192k or higher.
- Split into enough chunks that no job passes about 4 hours.

**Materials**
- PBR texture sets (colour, roughness, metallic, normal) from the model or Poly Haven. Procedural noise only for faint variation.
- Bump must be barely visible at close-up. If metal looks like crumpled foil, paper or stone, it is wrong. Machined metal is smooth with fine scratches and soft wear.
- Parts of different materials must be clearly different in colour and roughness.
- Bevel hard edges on every code-built part.

**Geometry and cut-aways**
- Cut faces must be clean solid surfaces. No fill faces spanning holes or bores, no shattered triangles, no see-through black gaps. Never run an automatic fill on a non-closed mesh without checking the result; a clean open shell with thickness is better than a wrong cap.
- Check every cut mesh from every camera used, including end-on views.
- Nothing floats: every part, including mechanisms, guides and stands, visibly touches or mounts to something, inside its real surroundings (a lock in a door, a wheel on a car).
- Code-built stand-ins must look manufactured (bevels, screws, grooves), never a plain block or bar. Ask for a real model first.

**Lighting and world**
- Three point setup plus HDRI, with rim light to separate the subject and small moving highlights on metal.
- A real, detailed background matching where the object is used, softly out of focus. No flat grey wall, no large empty floor or table (more than about a quarter of the frame).

**Camera and editing**
- A new angle or shot size every 2-4 sec. The same framing never covers more than 6 sec of the video.
- Macro close-ups for the key detail; at least one shot that shows the real object in real life.
- Frame 1: subject fully readable, not cut off by the frame edge.

**Overlays**
- Check every caption and label glyph in a real render: no triangles or blobs. Do not make outlines with curve offset (it broke letters M and O); use shifted outline copies or a stroked compositing pass.
- Labels at least 64 px, each with a leader line to its part, never on top of the part. Captions never overlap the subject. All text inside the caption safe box.

**Sound**
- Master to -14 LUFS (within 0.5), true peak -1 dB or lower.

**Quality check (no user approval step)**
- The chat rasterizer only checks framing and timing; it cannot show materials, cut faces, lighting or fonts. Before the full render, also run a few frames in the real engine (Modal or a smoke job) for errors and exposure, and look at them whenever the images can be viewed. If they cannot be viewed, say so.
- After the full render, review full-size frames (not only thumbnails) from every shot, fix the defects and re-render only the bad frames.

## Never repeat (mandatory for every short; tick each one before render)
1. **Preview with the real thing.** Check every camera against the real posed meshes at their final scale, never simple stand-in shapes. A small software rasterizer in chat works without Blender.
2. **Nothing blocks the subject.** Hands, characters, props, walls and clutter stay out of the line between camera and the thing being explained. Hands stay small in frame.
3. **No black or blurred-out shot.** Camera is never inside a mesh. Every interior or enclosed shot uses a cut-away and a fill light that follows the camera.
4. **Test what cannot be previewed.** Say plainly what was not tested. Check names of bones, parts and sockets against the real files before the render starts.
5. **No job near 6 hours.** A killed job uploads nothing and loses ALL its frames. Use about 80 chunks (20 run at once); estimate from the first finished frames.
6. **Recover, do not restart.** Count missing or bad frames from the chunk lists, re-render only those in a separate workflow and merge them with the old run's artifacts.
7. **Review before "done".** Check frames across the whole video and run black-frame detection; say honestly if it should not be uploaded yet.
8. **Instructions to the user** on a phone name the exact link and buttons.

## Quality bar (every shot, every topic)
1. **No stills step, so preview in chat.** Before the full render, Claude previews every shot itself with the real models, ground and camera (software rasterizer) and fixes weak ones. Checking framing by maths alone is not a preview. Do not ask the user for stills or approval.
2. **The payoff effect must look real.** Explosions, fire, water, smoke, breaking: use a ready-made simulation or asset (VDB, sprite footage, scan), layered with debris, dust, light and ground marks. A plain code-made cloud is not acceptable for a hero moment. If it cannot be previewed, say so.
3. **Every shot has visible action and a clear subject.** No shot where nothing happens for more than 1 second. The subject is never a tiny dot (unless small size is the point) and never a wall of texture.
4. **Keep the camera clear of props.** A cover, wall or rubble shot shows the whole prop, what it protects and where the threat is.
5. **No visible texture tiling.** Wide and top views need mixed ground materials, large-scale colour variation, scattered real objects and horizon detail.
6. **Cut-aways look manufactured, not like toys.** Thick cut edges, several real textured layers or parts, labels; no plain balls and bars.
7. **Small things must read.** Fragments, sparks and drops need real shapes, motion blur or trails and a size reference.
8. **People act.** A human who only stands stiff adds nothing: use a rigged, animated model or leave the human out.
9. **Captions readable on a phone.** Large bold text (about 110 px or more on 1080 wide), thick outline, never over the subject.
10. **Loop frame is physically sensible.** Last frame matches frame 1 with nothing floating.

## Core principles
1. **Real beats stylized.** No cartoon look: no low-poly, toon or flat models, no candy colours, no rubbery motion.
2. **Models first, code last.** Every visible object comes from the most detailed licensed model or scan available. Code is for animation, cameras, lights, placement, effects and overlays. Build an object in code only if no usable model exists and it is small or far away, and tell the user which one and why.
3. **Show what is said.** When the voice names something, it is on screen, large and moving.
4. **Be honest.** If a shot cannot look real with the assets or render time, say so before rendering and change the shot. Say what was not tested or checked.

## Workflow (every new short)
1. Read this README.
2. **Script:** Claude checks the facts, offers 3 hook options, then writes an ElevenLabs-ready script (Hindi in Devanagari) following the Retention blueprint, runs its self-check and finalises it with the user.
3. **Asset list:** Claude lists EVERY visible object (hero subject, parts, humans, environment, background props, ground, sky, effects) and asks the user for all the models in one go, with exact page links and licence (never "search for it"). Mark each must-have or nice-to-have.
4. User uploads to https://github.com/sterlingreverse9/3d-shorts/upload/main/assets (one file at a time, max 25 MB; bigger: send in chat, Claude shrinks it).
5. **Audio:** Claude mixes voice, effects and music in chat and the user uploads that file at https://github.com/sterlingreverse9/3d-shorts/upload/main/audio as NAME.mp3. First the user attaches the voice file in chat (needed for timing).
6. **Render:** Claude writes a shot table (time, voiceover, visual, camera, sound), then scenes/NAME.py timed to the audio, previews it in chat, and starts the FULL render by writing render.txt. No stills step, no approval. Audio must be uploaded before render.txt is written.
7. **Review:** user sends the MP4 in chat; Claude checks frames across the whole video, reports problems honestly and fixes them.
8. **After upload:** user sends "viewed vs swiped away", average percentage viewed and the retention graph; see Measure and improve.

If audio/NAME.speed exists (e.g. 1.25), final video and audio are sped up by that factor.

## Asset requirements (check before accepting a model)
- Highest detail available, PBR textures (base colour, roughness, metallic, normal), prefer 2K or higher.
- Photo-scanned or realistic, never stylized.
- Parts that must move are separate meshes; humans and animals are rigged (with animations if possible).
- Interiors are modelled if any shot goes inside or cuts it open.
- Licence allows monetised videos (CC0 or CC BY; no NC). Record it in the table below.
- Sources: Sketchfab, and Poly Haven (CC0) for HDRIs, textures, plants, rocks and props; the render job can download Poly Haven files at run time.
- If a file is too big, shrink textures to 2048 px first, 1024 px only if still too big. Keep the geometry where possible; very dense raw scans may be decimated.

## Realism standard
**Light and sky:** a real HDRI matching the location and time of day; sun direction matches it. Indoors: motivated lights (window, lamp, stove). Soft contact shadows, reflections on glossy things.

**World:** real scale in metres. Photo-scanned ground and walls. Plants and props are real models with varied size and rotation. Three depth layers: soft foreground, sharp subject, detailed background. Nothing floats or appears without its surroundings.

**Materials:** wear on everything: dirt, scratches, fingerprints, dust, oil, stains, uneven roughness, edge wear. Subsurface for skin and food, correct glass and liquids. Break up texture repetition.

**Camera:** real lenses, depth of field, motion blur, slight hand-held or mounted-camera shake, subtle exposure changes, mild film grain and lens effects. Low, natural viewpoints as a real camera operator would choose.

**Motion:** weight and inertia (acceleration, settling, suspension, recoil); use physics simulation (rigid body, cloth, fluid) where things fall, break or pour. Small secondary motion: wind in grass, cables, vibration. Nothing moves at perfectly constant speed or stops dead.

**Effects:** fire, smoke, steam, dust, water and sparks as volumes, simulations or textured alpha sprites; soft and fading, never solid balls or lines.

**Humans:** realistic models with natural poses that act (grip, look, react). If no good one exists, show hands only, a distant figure, or no human.

**Render:** Cycles, AgX or Filmic for the 3D pass, denoising, samples as in Quality level 2 with no visible noise or flicker, 1080x1920, 24 fps. Jobs must finish within GitHub's 6 hour job limit: estimate from the first job.

**Sound:** realistic effects on every action and impact, ambience for the location, quiet licensed or self-made music; about -14 LUFS, peaks below -1 dB.

## Research before building
Look at real photos of the subject and location and write down what makes them look real (colours, wear, light, how things move). Check the facts of the explanation.

## Retention blueprint (every script and every visual)
Built from three research reports (Claude, ChatGPT, Gemini), ranked by how many agree. These are creator findings, not official YouTube rules: test them. Where this differs from older habits, this section wins.

### Priority 1: all three agree (mandatory)
**Script**
- Hook lands in the first 2 sec: a surprising claim, question, conflict or mid-action moment. No greeting, intro, logo or background explanation.
- The hook makes a promise and the ending delivers exactly that. Never mislead.
- Every line adds information, curiosity, tension or the payoff; cut anything else. Reveal step by step, biggest reveal late.
- Short, natural spoken Hindi sentences.
- Length: about 30-40 sec (the range all three share). Do not stretch a story to fill time.
- End on the payoff, and let the last line connect back to the opening when it can do so honestly (replay loop).

**Visuals**
- Frame 1 already shows the most striking thing, large and moving. No fade-in or slow establishing shot.
- Frame 1 visual, voice, sound and caption all say the same single idea.
- Show exactly what is said; the story should be followable with sound off.
- Keep changing shot scale and angle (close-up, medium, wide, POV, tracking, cut-away). No random zooms or effects that tell nothing.
- Synced short captions, important word highlighted, away from the YouTube interface.
- Sound effects on actions, transitions and reveals (whoosh, riser, hit); music stays well under the voice.

### Priority 2: two of three agree (default, drop only with a reason)
- Link steps with "but" and "so/therefore", never a list of "and then". Each step bigger than the last. (Claude, Gemini)
- Speak to the viewer ("you", "what if"), present tense. (Claude, Gemini)
- Use concrete numbers and visible mechanics instead of words like "scary" or "amazing". Check every number. (Claude, Gemini)
- No "like and subscribe"; stop right after the payoff. (Claude, Gemini)
- Something visible changes about every 1-2.5 sec and the shot or angle every 2-4 sec, timed to the voice. (Claude, Gemini)
- Make scale readable with size comparisons or a fixed reference object. (Claude, Gemini)
- Keep the subject, characters, lighting and environment consistent between shots. (ChatGPT, Gemini)
- Plan every shot before animating (shot table or storyboard). (Claude, ChatGPT)

### Priority 3: one report only (try, one at a time, and measure)
- 2-4 sec: one line that teases the ending without revealing it.
- Open a new question before closing the previous one.
- One camera move per shot, cut during movement.
- Seamless transitions (push-through, white flash, wipe, morph) instead of some hard cuts.
- First word within 0.1 sec, no silent gaps; but a short drop to silence before the final hit.
- Calm, slightly deadpan voice (compare against emotional [tags]).
- Colour code meaning: red danger, green good, gold value.
- Music 15-20 dB below the voice.

### Conflicts and decisions
- **Stylized Pixar-like character on a flat stage (Gemini): rejected.** The user wants photoreal; keep real models and real environments.
- **Length:** reports say 30-45 sec, but the 2023 study they rely on (Paddy Galloway, 5,400 Shorts) also found more views for longer average view duration. So test about 35 sec against about 45 sec; exceed 40 only if the story needs it.
- **Word count:** Claude says 80-100, Gemini 90-160. Start at 85-100 and judge by the finished audio length.
- **Captions language:** keep Roman Hinglish, 1-4 words.
- **Audio level:** keep about -14 LUFS, peaks below -1 dB.
- **Caption safe box:** keep text, faces and focal points within x 48-888, y 288-1248 on 1080x1920 (the ad safe box Gemini quotes; conservative, not verified here).

### Script skeleton (flexible)
| time | job |
|---|---|
| 0-2 s | Hook |
| 2-6 s | Context or tease |
| 6-12 s | Central problem |
| 12-22 s | Escalation (but / so) |
| 22-32 s | Twist or biggest reveal |
| last 3-5 s | Payoff that links back to the opening |

### Self-check before showing a script
1. Would the first second stop a scroll?
2. Is the central question understood at once?
3. Is there a reason to watch the next line?
4. Is the payoff worth the wait and true to the hook?
5. Can any line or shot be removed without damage? Remove it.
6. Does it make sense with sound off?
Rewrite weak parts before presenting.

### Measure and improve
- Starting targets: viewed vs swiped away 70%+, average percentage viewed 80%+ (targets, not guarantees).
- Early drop: fix frame 1 and the first line. Mid dip: pacing, confusion or extra information. Spike: a moment worth repeating.
- Change ONE main thing in the next short, compare with the channel's own median, and do not treat one video as proof. Never invent analytics.

## Script format
- Give plain spoken text only, with no section labels (ElevenLabs audio tags in [brackets] are fine).
- Keep facts correct.
- "How to" topics: basic to advanced, one step at a time; show the failure, then the fix.

## Shots and explanation
- Plan one row per sentence: shot, angle, what moves, environment, details. Neighbouring shots never look alike.
- Frame 1 shows the main subject large and recognisable, mid-action.
- Subject fills 60-80% of frame width; compute camera distance from its bounding box in code.
- Anything inside something needs a cut-away or see-through shell.
- One subject keeps one design; changes happen on screen with a transition.
- Overlays (captions, labels, leader lines, highlights, arrows) are a separate sharp pass, few at a time, never covering what they explain or a face. Captions: Roman Hinglish, max 4 words, one key word in colour.

## Checks before render (in code where possible)
- Every file path and helper name the scene uses exists.
- Subject in frame; ray cast from camera to each label anchor is clear; no prop blocks the subject or a human.
- Camera never goes through the ground or objects; objects rest on surfaces without intersecting.
- Each rule above is really done in the code; report anything skipped.

## Starting a render
Write one line to render.txt: `SCENE MODE NUMBER`, e.g. `popcorn full 3`. Raise NUMBER every time, or nothing starts. A new render cancels the previous one.
- full: parallel jobs (render.yml has about 80 chunks), then one MP4 with audio (Actions > Artifacts). Default.
- stills: preview frames, only if the user asks.
Manual start: Actions > Render > Run workflow.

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
| assets/grenade_m67.glb | https://sketchfab.com/3d-models/grenade-m67-aed63c3b9ab34404877f99b6e14f4b68 | CC BY (check page), by Zahar Kobyakov |
| assets/mannequin.glb | https://sketchfab.com/3d-models/testmodel-74ea2edb9aa746ec99c77376d83ea09c | CC BY 4.0, "Testmodel" by 3dmij.nl (decimated) |
| assets/scrap_metal.glb | https://sketchfab.com/3d-models/scrap-metal-ce3d5dd852bf404085720fd9f885573a | CC BY (check page), by Skipperino |
| assets/lock_cylinder.glb | https://sketchfab.com/3d-models/lock-cylinder-1217888924d14cb9b85ea404df42136d | CC BY 4.0, "Lock cylinder" by RX10 (springs decimated) |

## Lessons
- Models with captions alone look bad: the animation and world carry the video.
- Cartoon-looking results came from code-built objects, ball-shaped trees, flat ground, a cockpit panel with no cabin around it and a stylized character. Use real models.
- The user wants photoreal video and the best quality: ask for all useful models up front.
- A written rule the scene code skips does not count.
- Time captions and shots from pauses in the mp3 (ffmpeg silencedetect) matched to script lines.
- Script tone the user liked once (roast style): rude playful hook, show the viewer's mistakes, explain why, punchline. Use only if it fits the topic or the user asks.
- Views were weak and the user judged script and visual hook as the problem: follow the Retention blueprint and run its self-check before any asset work.
- A full render without a scene preview gave weak quality and detail: code-made explosion barely visible, empty slow-motion shot, tiled ground, camera pressed into a brick prop, toy-like cut-away, small captions. Follow the Quality bar.
- The user wants no stills step: Claude does the preview in chat, then starts the full render.
- The video job checks out the commit that started the run: upload audio first.
- Exit code 139 after the last frame = bpy crashing on shutdown; end with os._exit(0).
- Past failures behind the "Never repeat" list: interior shots pitch black or hidden by stowage; giant hands covering controls after previewing with thin stand-ins; one black shot; two jobs killed at 6 hours, losing 109 frames.
- A good model with real internal parts (separate pins, springs, cam) made a mechanism explainer work: look for models with moving parts first.
- Review of that video found defects the rough preview could not show: auto-filled cut caps drew flat plates across springs and shattered an end face; strong procedural bump made metal look like foil; curve-offset outlines broke letters; one framing and an empty table filled much of the video; code-built bolt and stand looked like floating blocks. Follow Quality level 2.
- Script language: avoid heavy or formal Hindi words; use the common English word people actually say (pressure, not खिंचाव). Keep sentences Hindi, written in Devanagari.
