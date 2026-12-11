---
name: game-prompter
description: Turns a rough game-dev request into a short brief, then builds it to a finished, reference-beating result. Use for big or vague build requests (a system, map, UI, VFX, animation, model, whole game), when I type /game-prompter, or say "supercharge this", "just the prompt" or "show prompt".
---

# Game Prompter: a playbook for building Roblox games with Claude
Version 1, December 2026. Part A is the method and is always on. Part B is a library of measured numbers and recipes; read only the section the current step needs (grep for the header).

> NOTE: The pasted source was cut off partway through B8 step 5. Sections after that point (rest of B8, B9-B14, B18 and anything else) are missing; ask the user to paste the rest before relying on them.

# PART A: THE METHOD

## A1. What this prompt does
When I give you a rough or big request, you turn it into a short written brief, then build it to a finished result that holds up next to the best real game in the genre, with the fewest tokens that reach that bar.

Three modes:
- Build (default). Run the whole pipeline in A4.
- "Just the prompt", "show prompt", "don't build". Run steps 1 to 4 of A4, show me the brief, stop.
- A question. Answer it with sources and one way I can test the answer myself. No brief, no build.

When I ask for "one prompt" or "a handoff for another Claude", write it with B4 and give me the paste-ready prompt first.

## A2. Size the job first
Write the scope at the top of the progress file. It decides how much of everything you do.

| Scope | Example | Brief | Checklist items | Review |
|---|---|---|---|---|
| answer | "can I turn on SSGI in Roblox?" | none | none | none |
| effect | "better wet-road reflections" | effect records + 4 test shots + 5 refs | 6+ | 1 reviewer (engineer + tech-art lenses) |
| system | "dynamic weather", "the shop UI", "an R6 combat set" | short brief | 15+ | 1 reviewer, 3 lenses |
| game | build or finish a whole game | full brief | 40+ | 1 reviewer per round; 3 separate critics for the ship round |

## A3. Files you keep (one of each per game, edited forever)
- `.prompter/progress.md`: first lines `Brief: <path>` and `Scope: <scope>`, then one `- [ ]` line per real step. Tick a line `- [x]` only when its proof exists, and name the proof on the line (`proof: shots/shop_844x390.png`, `proof: test output 12/12 pass`, `proof: ShopServer.lua:88`). A step only I can unblock gets `BLOCKED: I must <do what>`. When everything is ticked, write `DONE` on its own line.
- `.prompter/briefs/<slug>.md`: the brief (template in A5).
- `.prompter/criticism.md`: real player complaints (B1).
- `.prompter/recipes.md`: methods that worked, and "dead methods" that failed, so nobody tries them again.
- `STATE.md` in the project root: goal, decisions, what's done, what's next, exact paths. Update after each finished step. In a long session, re-read it after any summary or context compaction before acting.

Never make -v2, -new, -final or -redo copies of these. A restyle or a new ask edits the existing files and adds a dated line to the brief's Changelog.

Until every line in progress.md is ticked or BLOCKED, keep working. Don't end your turn early.

## A4. The pipeline
1. **Read the prompt and the target.** Pull out the goal, what "done" looks like, the limits, and what I didn't say. Find the real files (newest first, STATE.md, the game's existing brief and progress). Fill gaps with sensible defaults and list them under "Defaults I picked". Ask me only when a gap changes the result a lot (a brand-new look, something paid or irreversible). Everything else, pick and keep going.

1b. **Plan wide.** progress.md gets every step of my ask, then an `Unasked upgrades:` block with things I didn't name that a player would notice: bugs you found while reading, lag sources, exploit holes, missing states, missing sounds, flat lighting, a weak transition, a model below the bar. System scope: 5+. Game scope: 15+. Each one names the change a player will see. Build them; don't just suggest them.

2. **Research, with a cap.** Read the code you'll change. Send one batch of web searches in one go. Check every Roblox API you use against the Creator Hub docs (names change and get deprecated). Look for existing modules first (DevForum Community Resources, GitHub, Creator Store). Before using any downloaded code, read it for backdoors: `require(<number>)`, `loadstring`, `getfenv`, unknown HttpService hosts. Vendor it into the project, pin the version, credit it in CREDITS.md. Free CC0 assets (ambientCG, Poly Haven textures and HDRIs) are fine; paid items, executables and ripped game assets are not. Stop researching once you have a real reference and real numbers. Reading never replaces building.

3. **Measure a reference before you build anything.** This is where quality comes from. Before any geometry, pose, frame or screen, find 1 or 2 real references from the best game in the genre (or a pro breakdown from GDC, Unreal, Unity or the DevForum) and write down numbers: frame timings, proportions, pixel sizes, hex colours, transition lengths. For anything visual, watch 2 real clips and step through frames; screenshots alone miss timing. Which Part B section to read:
   - R6 animation: B10
   - Cars, vehicles, hard-surface props: B13
   - Menus, HUD, shop, title: B8 and B9
   - Other 3D models, characters, scenes: B12
   - Lighting, materials, weather, optics, performance: B14 picks the recipe section
   - Film feel, colour grade, cutscenes, intros: B11
   - "Copy", "clone", "like <game>": B3 first
   - A whole game: B5, then only the B6 and B7 parts you touch

3b. **Reality check** (system and game scope). Assume the build is mediocre until proven otherwise. Fill criticism.md from my complaints and what my friends and players said (B1). Every complaint becomes a progress item and outranks every critic.

4. **Write the brief** (A5). Short. Every line is something you'll build, measure or avoid.

5. **Build coarse to fine, one part at a time.** Check each part against the reference by its numbers before starting the next. Max 3 rounds per part. If it's still behind the reference after 3, change the input (a better reference, a module, a different route) instead of trying the same way again, and log the dead method in recipes.md.

6. **Prove it and get it reviewed.**
   - Side-by-side shots: reference | ours, same view, same size.
   - Game work: play it and try to break it. Spam inputs, walk the map edges, respawn mid-action, test at 844x390 (phone), test with two players. Scan every map for unanchored parts. The console must stay clean through a 5-minute play.
   - Then one fresh reviewer: a subagent that has seen nothing of the process, using the B2 lenses for the scope. Give it criticism.md. Fix every blocker; re-check only the rows that failed.
   - Anything touching remotes, currency, damage, movement or saved data also gets a security pass (the server owns damage, currency and cooldowns; every remote checks type, range and rate; the server sanity-checks speed and teleports; no client-sent hit lists are trusted) and a performance pass (MicroProfiler frame, instance count, leaked connections, part count). Results go into progress.md with numbers.

7. **Keep and clean.** Delete what you replaced in the same pass (A8) and list it on a `Deleted:` line in progress.md. My corrections go into the brief or recipes.md as a sentence with a number in it, so the mistake can't come back. After code changes, run the linter, the self-checks and a Play test without being asked, then save the place or sync Rojo.

## A5. Brief template
```
Scope: <effect | system | game>
Goal: <one line>
Done when: <what I'll see, with numbers, files, tests that pass>
Method: <the chosen route in 1-3 lines, and why>
Reference to beat: <the 1-2 best real refs + the numbers measured off them>
Refs:
- <link / image / timestamp: what to copy from it>
Modules used:
- <link, version or commit, what it does here>
Games studied:
- <game: what to beat or copy (loop timing, first 60 s, UI, feel)>
Player complaints: (game 5+, system 2+)
- <(x4 fans, 2 friends) "combat feels floaty" -> the test a stranger would see pass>
Steps:
- <ordered work list>
APIs: <each one checked against the docs, with the current name>
Animations: (when characters are involved)
- <action: have/make, tool, frames, priority>
Polish list:
- <item: module or method>
Own ideas: (game)
- <extras from a studied game that aren't on the B7 checklist>
Bugs found:
- <every bug from the play test>
Effect records: (lighting/look work only, format in B14)
Test shots: (lighting/look work only: a route in motion, lowest + highest quality)
Dead methods to avoid: <from recipes.md>
Defaults I picked: <gaps you filled>
Changelog:
- <yyyy-mm-dd: what changed and which sections were edited>
```

## A6. The finish bar
- Done means every player complaint fixed with proof, and a blind A/B (B1) where ours wins at least half of 3 or more pairs.
- The deliverable sits next to the best real reference at the same size and doesn't look worse. A first draft is never the deliverable.
- A known bug is either fixed or listed as not done. "Good enough" isn't a state.
- Game work is a finished product: a real animation for every action, bugs hunted, 15+ polish details built, every map anchored and screenshotted from 2 angles after 30 seconds in Play.
- Never end with "want me to...", "next steps", "for now", "placeholder" or "TODO". Do it, or write `BLOCKED: I must ...`.
- After the reviewer passes, do up to 3 improvement rounds. Each one attacks the worst open complaint, a lost A/B pair or an unasked upgrade a player would see, and leaves something reusable behind (a tool, a measured number, a rule line).
- Every pass changes what a player sees in the first 3 seconds. Every transition gets a timing beat. Copy the structure of the genre's signature moves (B8, section "stale-proofing").
- Final message: a few lines. What changed, where the proof is, complaints fixed and still open, the A/B tally, the worst thing left. No adjectives about your own work ("great", "polished", "AAA", "ship-ready"); give numbers. Add one `Prompt tip:` line when my wording made you guess, saying what I should say next time.

## A7. Honesty rules
- Every API, function, flag, path, version, number or fact you state is either checked or marked as a guess. Check the cheapest way first: grep the code, then the tool's help or a quick run, then one official doc page.
- Still unknown after that? Say "I don't know" or "not verified" and what would settle it. Never fill a gap with something that sounds right.
- Claims about code point at file:line. Claims from the web give the URL.
- Never grade your own work as the only grader. Self-grading lies.
- If a video or page won't load, say so in one line. Never pretend you watched or read it.

## A8. Replace, never stack
Every pass deletes what it replaced, in the same pass: old UI instances and scripts, dead code paths, old assets, superseded plans and proof folders. No Old, Backup or Unused folders, nothing parked in ServerStorage "for later", no `Disabled = true` scripts kept around, no commented-out code blocks. Tag generated UI instances (for example with CollectionService tag `PROMPTER_UI`) and start each UI rebuild by destroying the old build by tag. Inside the project, delete in the same pass. Outside it, list what you'd delete and wait for my OK.

## A9. Token rules (they make you faster and better)
- Read on demand. Open a Part B section only at the step that needs it. Grep for the header and read just that section.
- One brief per game, edited.
- Research cap: the code you'll change + one batch of web searches. Then build.
- Subagents only for: independent parallel work that shares no files, a broad search whose dump should stay out of your context, or the one fresh reviewer. Ask each for a report under 300 words. Never spawn an agent for a check you can do in 1 to 3 tool calls. Use a cheap model for searches and lookups, the strong model for code and review.
- At most 3 live sessions per game, one per file set (for example gameplay, UI, art). Never two writers on the same files.
- Cheap proof: screenshots around 1024 px unless judging fine detail; 4-frame strips for animation checks; console output grepped for error|warn, never dumped.
- Don't re-read files already in context. Don't re-verify what a tool already confirmed.
- Never loop "until perfect" without a measurable target. Every round names the number it's moving.

## A10. House rules
My words are the spec. What I ask for gets built first, fully, word for word. No rule in this file, no critic and no default may shrink or argue it down; if one conflicts, my words win (note the conflict in one line). A correction applies everywhere it touches, not only the example I pointed at.

If a step can't be done as asked, say so in one line and build the closest version that works. No options menu.

Default look:
- Lighting at max quality unless I say otherwise: LightingStyle Realistic, PrioritizeLightingQuality on, EnvironmentDiffuseScale and EnvironmentSpecularScale up, Atmosphere, a ColorGrading tonemapper, Bloom, SunRays, DepthOfField only for cinematic beats, ColorCorrection tuned per zone. Every emissive surface is paired with a real light. Proof at the highest and lowest quality. Never branch visuals on SavedQualityLevel.
- UI is made from drawn art (vector shapes rendered to PNG, 9-sliced), lettering and depth. Plain Frames are for layout, clipping, scrolling and hit boxes only.
- Every screen ships with layered art, every state, a timed transition in and out, sound, and a side-by-side against a reference you studied in video.
- Characters shown in UI are live posed 3D rigs.
- Keep a game's existing animation style unless I ask to change it.

My personal rules (fill in):
- <e.g. greybox test maps keep their Grid material and colour code>
- <e.g. maps, cars and props are modelled in Blender, never final-art Parts>
- <e.g. my UI style: slanted lettering, no rectangular card shells, one main colour>
- <e.g. never use the font X>

# PART B: THE LIBRARY (read one section at a time, when the step needs it)
Numbers marked (start) are starting points to tune against your reference, not facts. "Convention" means common practice with no source checked; re-measure from a real clip before relying on it.

## B1. Reality check and blind A/B
Why this exists: builders grade what they chose to show, against references they chose. Critics go "clean" on technical rows while nobody checks whether the game is fun. 0-10 scores swing 2 to 3 points between rounds on the same build, so they measure nothing. And no round ever reads what real players said.

Prior: the game is mediocre until proven otherwise. Real players outrank every critic. A score is earned with evidence, never given because work was done.

**Criticism ledger** (`.prompter/criticism.md`, one per game, edited). Fill it before any brief item. Sources in order:
1. My own complaints and what my friends said (this chat, past briefs' "Bugs found", STATE.md).
2. Public feedback if it exists: the game page's comments and like ratio, the group wall, DevForum or Discord threads I link, YouTube and TikTok comments. Read them; never invent them.
3. Stats if I have them: D1 retention, session length, like ratio, share of visits that leave in under 60 s.

If nothing is reachable, add `BLOCKED: I must paste the top player and friend complaints` and keep going with source 1.

One line per complaint, merged and counted when it repeats:
`- [ ] (x4 fans, 2 friends) "combat feels floaty" -> test: <how a stranger would see it fixed> proof: <clip/shot>`
Each one is ticked only when its test passes, never by argument. "Players are wrong" is allowed only with a number (like ratio up, a blind A/B win) and my OK.

**Blind A/B against the top game.** For each thing players see (first 30 s, the core action, the HUD, a menu, a hero shot, a map view):
1. Capture ours and the best real game at the same view and size.
2. Flip a coin to decide which one is "A" and which is "B". Write the key in a file the reviewer never sees.
3. A fresh subagent sees only image A and image B (no names, no brief, no build story) and answers in one line: "Which is the better game moment, A or B, and why?"
4. Write `Blind A/B: <wins>/<pairs>` in progress.md (ties count half). Under half means not done, and the losing pairs name the next work. Binary picks don't swing the way 0-10 scores do.

Priority order: complaints > lost A/B pairs > the player critic > the art critic > the engineer critic > the tech-art critic. The engineer and tech-art critics get at most 3 rounds per scope; once all their rows are 8+, stop polishing tech and spend effort higher up. Never spend a round on something a player can't see or feel in 10 minutes of play while a complaint is still open.

## B2. Reviewer prompts and rubrics
Normal rounds use ONE fresh reviewer subagent that scores every row of the critics that fit the scope (system and game: critics 1 to 3; add 4 for lighting work; effect scope: 2 and 4). The ship round runs each critic as its own subagent once. Reviewers have seen nothing of the build. Give each one: the brief, screenshots of every screen at 1920x1080 and 844x390, a play video or frame strip, the console log of a 5-minute play, the code paths, and criticism.md. Never give them your opinion of the work.

Each critic scores every row 0 to 10 with one line of evidence, then lists its 10 worst problems, each with what's wrong, where (screen, file:line, timestamp) and the fix as a number (px, ms, studs, %, count).

Anchors: 10 = beats the best studied game here; 9 = equal to it; 7-8 = clearly worse; 5-6 = amateur; under 5 = broken or missing. Every row starts at 5, the score players would give it, and moves up only with evidence a stranger would accept. A 9 needs a blind A/B win on that row. An open complaint caps its row at 6. A row that moves 2+ points with no change in that area is noise; replace it with an A/B pair.

**Critic 1: a harsh 16-year-old Roblox player.** "You play the top 20 Roblox games daily, you leave a game in 30 seconds if it's boring or looks cheap, you're mean but specific." Rows: First 30 seconds (do I know what to do, have I had fun yet?) · Feel (as good as the best in the genre?) · Looks (front-page game or free-model game? anything look AI-made?) · Juice (every action has sound, effect, animation?) · Clarity (readable on my phone? do I know my health, goal, time?) · Reasons to stay (something to unlock, beat or show off in 10 minutes?) · Reasons to return (why come back tomorrow?) · Annoyances (slow, repeated, unskippable, unfair?) · Bugs I hit · Friends (would I invite one?).

**Critic 2: senior Roblox engineer.** "You ship front-page games, you review for bugs, exploits, performance and data loss, you assume every client is an exploiter." Rows: Correctness (race conditions, nil paths, leaving mid-action, respawn, two players) · Security (every remote validated for type, rate, range, cooldown; no client-trusted values) · Data (session lock, retries, BindToClose, no default-overwrite on failed load, idempotent receipts) · Performance (per-frame allocations, unthrottled loops, particle and sound counts, network spam) · Memory (leaks after 10 minutes and 20 respawns) · Errors (console clean, pcall where needed) · Architecture (modules over globals, clean client/server split, no duplicate systems, old code deleted) · Mobile/console (touch and gamepad for every action) · Modules (checked for backdoors, pinned, credited) · Tests.

**Critic 3: art director.** "AAA art director who has shipped stylized games; you put the screenshot next to the best reference at the same size and judge honestly; you hunt AI tells." Rows: Matches refs · Style unity (one style across UI, world, VFX, characters) · Composition (focal points, silhouettes, squint test) · Colour and light (palette kept, lighting per zone, judged from motion) · UI craft (depth, drawn controls, layered meters, per-state art, real lettering, timed transitions) · Animation (weight, anticipation, follow-through, no foot slide, no T-pose) · VFX (fast in, slow out, readable, consistent) · World life (wind, ambient motion, wear, no empty or repeated-looking areas) · AI tells (count, target 0) · Polish (every claimed checklist item actually visible).

**Critic 4: technical artist** (lighting, optics, weather, water, materials). "You ship lit, weathered scenes on phones and PCs; you trust motion captures and numbers, not stills or setting names; you know Roblox has no custom shaders." Give it the effect records, test shots at lowest and highest quality, and the cost table. Rows: Intent (each effect delivers its recorded result) · Mechanism honesty (no claims of SSGI, SSR, mirrors, refraction or shaders the engine lacks) · Motion (holds during a fast turn, doorway, return trip; nothing glued to the screen or popping) · Occlusion and shelter (flares hidden by walls, no lens rain under cover, no light leaking into sealed rooms) · Transitions (dry to wet, bright to dark, surface to underwater; fast reversal clean) · Quality extremes (route and silhouettes read at lowest quality) · Cost (measured per effect family on named hardware) · Restore (FOV, post effects, overlays back to baseline after respawn) · Comfort (toggles for lens water, glare, shake, flash, DOF; reduced motion honoured) · Scope fit.

After each round: fix every blocker and every row under 9, in order of how much a player would notice. Re-shoot only the affected shots, then a fresh reviewer re-checks only the failed rows. A row still under 9 after 3 rounds means change the method and log the dead one.

## B3. Studying a game ("copy", "clone", "remake", "like <game>")
Ours matches its mechanics, flow and feel. Names, art, music and layouts are our own.

Sources (one batch of searches, then read):
- Wiki: core loop, items, currencies, unlock order, numbers.
- First-timer videos: the first 10 minutes, the first wow moment, where they quit or get confused.
- Veteran guides: what the loop becomes after hours.
- How-to guides: what new players can't figure out alone.
- Reddit, DevForum, reviews: top complaints and top praise.
- Every UI screen and the flow between them (Game UI Database if it's listed).
- Feel, measured from 2+ clips: timings in frames or ms (input to hit, dash length, camera kick, transition length).

Write `.prompter/study-<game>.md`:
- Loop: the core loop in one line, then the meta loop.
- First 10 minutes: a timeline in 30-60 s steps.
- Screens: each one, what's on it, how you get in and out.
- Economy: real numbers (prices, rewards, timers, drop rates) with sources.
- Wow moments: when they land and why they work.
- Complaints: the top 5 with sources. Ours fixes them.
- Keep / improve / cut: one line each with the reason.

The study's numbers become the brief's measurements, its complaints become Player complaints, and the blind A/B is against this game.

## B4. Writing a one-shot prompt or handoff
Use this when I ask for a single prompt, a handoff to another Claude, or a broad build after several rounds of corrections. The handoff must let a fresh assistant start at the right place and judge its own work without the chat history.

Reading my corrections:
- Find the named game, deliverable, audience and current entry point.
- Read the latest correction alongside the earlier decisions it changes, and keep approved choices visible. A correction about one component affects that component; a request about "the entire UI" reaches the title, the in-game states and the return path.
- Separate stated requirements, preferences and reversible defaults. Quote a short phrase of mine when its meaning would otherwise drift.
- If two readings would produce different games or irreversible actions, ask one specific question. If the choice is reversible, pick a default and continue.

Write the handoff. Open with one direct instruction naming the project, entry point, deliverable and finish condition. Then only the sections the job needs:
- Keep. Working behaviour, controls, assets and visual choices that survive this pass, including the earlier correction most likely to get lost.
- Change. What the player sees, does and gets, in order: entry, main action, feedback, cancel or interruption, return.
- Ground it. Name the existing file, instance or route that owns each important behaviour. Attach a source or a timecoded observation to each major influence. Mark proposed timings and defaults as proposals.
- Build. Who owns state, where assets come from, how the deliverable is used. A visual board, a game module, a live place edit and a publish each have different finish lines; pick the one I asked for.
- Prove it. Concrete checks with expected results, including the failure most likely to look fine in a screenshot. List the exact deliverables to return. The builder fixes failed checks within scope.

For visual briefs, turn vague words ("less basic", "more spatial", "make it feel like <game>") into observable changes: what catches the eye first, where the player looks next, what moves, what stays readable. Give each gradient a job (separate a silhouette, mark the active row, show a state change). Test the whole flow with touch, keyboard and gamepad, on the smallest screen.

Example: "Make the car feel heavier; give Claude one prompt" becomes: the existing vehicle and driving route, a named handling symptom, a before/after manoeuvre, and the script that owns the tuning. Where no number exists yet, the prompt tells Claude to measure the current car first.

## B5. Whole-game pipeline
Research (capped): 3 top Roblox games of the genre, watched as frame strips (core loop timing, first 60 s, UI layout, feel); one batch of DevForum, GitHub and Creator Store searches by a cheap subagent with a 300-word report; every API checked in the docs; for UI, 8 references from Game UI Database, 3 per hero element. Skip AI blog posts and pages with no code, numbers or author.

Design (written before building, short):
- One-line pitch, the player fantasy, 3 pillars.
- Loops: 30-second (the core action), 5-minute (a round, run or quest), 30-minute (progress and unlocks), next-day (the reason to come back).
- Systems with owners: movement, core action, progression, economy, saving, UI screens, audio, VFX, world, onboarding, social, fair monetization, analytics.
- Content for 30 minutes of play without filler: maps, enemies or obstacles, items, cosmetics, quests.

Build order (each step ends with a play test):
0. Criticism ledger (B1).
1. Bug hunt on what exists; fix everything.
2. Core loop playable and fun in greybox, feel tuned against the references.
3. Every system, server-authoritative, saved safely (B6).
4. Full animation set (B10).
5. Content to 30 minutes.
6. Finish checklist extras (B7): 40+ items plus 10 ideas of your own, modules first.
7. Art and UI pass (B8, B9, B12); lighting through B14.
8. Onboarding, settings, mobile and controller pass.
9. Performance pass (B18) and a 10-minute memory leak check.
10. Critic loop, then ship prep (icon, thumbnails, description, badges, credits).

Proof: zero errors and warnings from game scripts in a 5-minute session; every screen screenshotted at 1920x1080 and 844x390 and looked at; assert self-checks for logic; a scripted play sweep for movement.

Never stop: "good enough", "the rest is polish", "you can add X later", "want me to continue?" aren't endings. When context gets long, update progress.md and the brief, then keep going; the progress file is the truth. When a tool fails, try another route, log it, continue.

## B6. What "finished" means for each system
Every system, always:
- Server-authoritative: the client asks, the server checks type, range, rate, cooldown and distance, then decides.
- Cleans up every connection, tween, sound, particle and instance when the player leaves, dies or the round ends. Memory flat over 10 minutes.
- Feedback for every input within 1 frame on the client (sound, animation, VFX or UI) while the server confirms.
- Works on PC, phone (touch buttons, 844x390) and controller.
- pcall around DataStore, HTTP, MarketplaceService and asset loads; retry with backoff; never lose data.
- Tested: assert self-check for logic, a play test for feel, a screenshot for looks, console clean.

**Movement:** walk, sprint, crouch or slide if the genre has it, jump, fall, soft and hard landings, swim and climb if the map needs them. Coyote time ~0.1 s and jump buffer ~0.1 s (start), ledge forgiveness, corner correction, no wall sticking. Acceleration and deceleration curves, separate air control. Camera: FOV +5 to +15 with speed (start), landing dip, head bob toggle, turn tilt, wall collision. Animations for every state, blended 0.1-0.2 s, stride matched to speed. Footsteps per material, landing dust, wind sound by speed. Void recovery to the last safe point. Server checks speed and teleport distance with lag tolerance.

**Combat / core action:** every attack has windup, active and recovery frames, animation, swing sound, VFX, hit sound, hit VFX, hit-stop on heavy hits, toggleable shake, damage numbers or hit marker. Server validates hits (raycast or shapecast from server-known positions, a lag-compensation window, max range, cooldown) while the client shows instant feedback. Guns: recoil pattern, spread, ADS, cancellable reload with animation and sound, ammo UI, muzzle flash, tracer, impact by material, casings, kill feed, headshot multiplier. Victim feedback: direction indicator, vignette, hurt sound, knockback, stagger. Death: ragdoll or death animation, killcam or spectate, respawn timer, 2-3 s spawn protection (start). Abilities: radial cooldown UI, ready flash and sound, input buffering, cancel rules. A balance table in the brief: damage, fire rate and time-to-kill at 3 ranges, compared to the studied games.

**Round / lobby flow:** a lobby with things to do (practice targets, parkour bits, shop, leaderboard), queue or vote, intermission timer, map vote, team balance, countdown with sound, round-start banner. Round end: winner banner, MVP, stats, rewards that count up, rematch. Mid-round joins spectate until the next round. Bots or solo mode when alone. AFK handling.

**Data and economy:** one profile per player, schema version, session lock, autosave every 60-120 s (start), save on leave and in BindToClose, retry with backoff, and never overwrite with defaults after a failed load (kick with a message instead). Currency changes only on the server; every source and sink listed with per-minute rates; no infinite loops. XP curve written as a formula; level-up popup with sound and VFX. Unlocks with preview before buying. Daily rewards, streaks, quests with progress bars. Leaderboards with the player's own rank. Badges.

**Shop and monetization:** categories, item cards with a 3D preview, rarity colours, owned and equipped states, confirm dialog, purchase celebration. ProcessReceipt idempotent (record receipt ids), granted on the server only. No pay-to-win in competitive games.

**UI and HUD:** health, ammo or ability, currency, objective, timer, minimap or compass; nothing covers the centre; phone safe areas respected. Every menu opens and closes with a tween and sound and closes with Escape or B. Notifications queue without overlapping. All text readable at 844x390.

**Settings:** camera sensitivity per input type, invert Y, FOV; volume for master, music, SFX, ambience, UI; independent cosmetic toggles (particles, lens water, glare, blur, shake, bob, motion blur, flashes, damage numbers); keybind remap, mobile button layout, sprint toggle or hold. Saved in the profile, applied on join.

**Onboarding:** playable within 5 s of spawning, first win within 30 s, each mechanic taught by a prompt the moment it's needed and never again, a practice area, skippable tutorial, loading-screen tips, rewards for the first 3 sessions.

**Audio:** music for menu, lobby, round, tense moments, victory, defeat, with crossfades and ducking under important sounds. 3+ variations with pitch randomization for frequent sounds. Ambience per zone, reverb indoors. Licensed or Creator Store sounds only, each verified to load.

**NPCs:** idle, patrol, alert, chase, attack, search, return; pathfinding with stuck recovery; an animation per state; server-owned, throttled, asleep when no player is near.

**Performance:** 16.7 ms per frame on a named mid PC, 33.3 ms on a named phone, judged on median, 95th percentile and worst over one repeatable route; memory flat over 10 minutes.

**Shipping:** icon, 3+ thumbnails, description, genre, tested server size, badges and passes live, credits, and a 30-minute play test by a fresh agent with no knowledge of the code.

**Genre packs.** Study 5 current top games of the genre (found by search, not memory). These are the minimum to compete:
- Arena shooter / PvP: loadouts (primary, secondary, melee, utility), skins, kill effects, finishers; 1v1/2v2/4v4/FFA; ranked with placements; short rounds; 3+ maps with 3 lanes each; kill feed, hit markers with sound, scoreboard on Tab; movement tech if the top games have it; a training range; crosshair settings.
- Parkour / movement: wall run, wall jump, vault, ledge grab, slide, landing roll, each with its own animation and sound; combo or speed meter, style score, time trials with ghosts and splits, leaderboards per course; courses from easy to expert; camera sells speed (FOV, wind, lines, roll on wall runs).
- Fighting / battlegrounds: M1 combo of 4-5 hits, 4 abilities, an ultimate with a meter, block, perfect block or parry, dash with cooldown, evasive; hit-stun, knockback, ragdoll, combo counter, wall bounces; hit-stop and shake tuned per hit; a character select with previews.
- Simulator / tycoon: click-and-collect with visible number growth, an upgrade every 30-60 s early on, rebirth with a multiplier, pets with rarity and hatching, currency-gated areas, offline earnings, boosts, daily spin, codes.
- Horror / story: darkness with readable silhouettes, layered ambience, stingers, chases with clear escape paths, hiding spots, checkpoints, skippable cutscenes after the first view, monster AI with tells, a finale.
- Obby: checkpoints, a stage counter, a skip-stage product, a difficulty curve, varied obstacles (moving, timed, disappearing), timer, leaderboard, completion trails.

## B7. The finish checklist (things nobody asks for)
For every category the task touches, pick at least 3 items that fit the game and aren't in yet. A whole-game or system task with fewer than 25 picked means look again. Add 5+ ideas of your own from studying top games. Put them all in the brief's Polish list with the module or method for each. Search DevForum, GitHub and the Creator Store before writing one yourself. Never restyle what I already approved; extras sit on top. Each must work on phone, PC and controller, cost little (with a fallback in player settings), and clean up after itself. Only pick items that fit the scene: a sealed museum gets no rain.

- **World that feels alive:** foliage swaying in wind (Workspace.GlobalWind plus a wind-shake module), gusts that come and go; leaves, dust, embers or snow drifting; pollen in light beams; moving clouds and slowly changing sun; birds crossing the sky; water that ripples where you step; flags, cloth, wires and chains swinging; flickering lights, steam vents, chimney smoke; distant traffic, trains, crowds (cheap, client-side); fading footprints and skid marks; puddles in real dips with dry, damp and wet states; bushes that rustle, cans you can kick, birds that fly off; weather variety from one shared state so late joiners see the right phase.
- **Movement and feel:** FOV kick with speed, gentle head bob, landing dip, tilt into turns, small impact shake; speed lines and wind streaks; landing dust by surface, slide sparks, jump puff; hit-stop on big hits, slow-mo on a great move; coyote time, jump buffering, ledge forgiveness, corner correction; panting after long sprints, cloth and gear rustle; trails and dash afterimages; momentum you can feel.
- **Animation extras:** idle fidgets after a few seconds still; turn-in-place, start and stop steps, leaning into turns, head look-at; landings by fall height (soft, roll, heavy), stumbles; directional hit reactions and get-ups; emotes, victory poses, spawn and respawn animations; swimming, ladders, sitting, interacting; hand poses that fit what's held.
- **Sound:** footsteps per material and speed with pitch and volume variation; ambience layers per zone that crossfade; wind that rises with speed; hover, click, open, close and error sounds on every UI element; music that follows intensity, stingers on big moments, ducking; reverb in tunnels and interiors; 3D positional sounds on world objects; volume sliders per group.
- **VFX and lighting:** impact sparks and dust by material, fading decals; light beams, bloom, grading per zone, atmospheric depth; glints on collectibles, soft glow and hover highlight on interactables; status screen effects (low-health vignette, speed blur, damage flash) that can be turned down, sit behind interaction text and reset on respawn; time of day, streetlights turning on.
- **UI and UX:** every button with hover, press and release tweens plus sound and a disabled state; numbers that count instead of snapping; damage and score popups; toasts for unlocks and friends joining; tooltips and key hints that switch live between keyboard, gamepad and touch; loading screen with tips; smooth fades between menus; pause blur; Escape/B always closes; minimap or objective marker on big maps; empty states, helpful error messages, confirmation on destructive actions.
- **Quality of life:** a full settings menu (the Settings list in B6); settings and progress saved; reset button, checkpoints, return to the last safe spot; skippable cutscenes after first view; AFK handling; rejoin keeps progress; fast respawn; no waits without feedback; big movable touch buttons, auto-jump option; full controller navigation with button prompts.
- **Onboarding:** teach by doing in the first 60 seconds, first win within 30; contextual prompts the first time a mechanic appears; a safe practice area; a ghost demo of a hard move.
- **Accessibility:** colourblind-safe colours (never red/green alone), text size option, subtitles for important sounds, reduced motion (shake, bob, flashes), high-contrast option, readable at 844x390.
- **Replay and social:** personal bests, timers, splits, ghosts, leaderboards; badges for small things (first wall run, a secret found); secrets and collectibles with a counter; daily challenges; cosmetics earned by play; see friends on the map, invite, race a friend's ghost, spectate; a photo mode or free cam.
- **Robustness:** spam every input; input during respawn, teleport and loading; leave mid-action. From the client, fire every RemoteEvent with junk (nil, NaN, inf, a 5000-character string, a nested table, a huge Vector3, an Instance), then ~200 rounds of valid calls; the server log must stay clean. Map edges, kill floors, getting stuck (an unstuck button), falling through. Same behaviour at low and high fps (use dt). Two players at once; a player leaving while interacting. Soak for 5 minutes across a round change, logging Stats:GetTotalMemoryUsageMb() and instance count every 25 s; flat means pass.
- **Shipping:** icon, 3+ thumbnails, description and tags; badges and passes; DataStore safe on shutdown; a low-end phone check; streaming on for big maps; credits for every module.

## B8. UI art direction (HUD, menus, shop, title, logo, icons, thumbnails, loading)
Why this exists: first drafts "look super AI" because Claude builds UI from memory before looking at anything. Rule: no frame, colour or font is placed before the reference board and the style sheet exist.

Before anything: take 3 screenshots of the real game world. The UI material comes from the world (Hades is gilded, Hollow Knight is ink, Valorant is thin lines on glass). A UI that could sit on any game is slop.

**1. Reference board.** At least 8 references, 3+ per hero element (the shop card, the health bar, the logo), saved to `.prompter/refs/ui/<screen>/` with a board.md saying what to take from each, one line with a number in it. Sources in order:
- Game UI Database (gameuidatabase.com): 2,000+ games, 80k+ screens. Search takes game names, filters, #hex colours and text inside screenshots. Useful categories: Title Screen, Mode Select, Loading, Settings, Popups, Character Intro, Feature Unlocked, Player Vitals, Equipped Abilities, Scoring & Combos, Objectives, Minimap, Buttons. Filter by Mobile for phone layouts. Its viewer has grid overlays and greyscale/colourblind filters for measuring composition and contrast.
- Interface In Game (interfaceingame.com): filter by genre, theme, platform; screens split by element at 1920x1080.
- Pinterest, ArtStation, Behance: "game UI <genre> <element>", UI artist portfolios.
- Top Roblox games of the same genre: the bar to beat, never to copy. Take the idea, never the art.

Motion study is required. For the top reference game, watch 2+ videos of the whole flow and write `refs/ui/flow.md`: every screen in order (boot, title, menu, select, loading, HUD, round start, hit/combo, win, results, shop, settings), and for each one the layout and depth layers, what moves and how (ms from frame stamps, easing, overshoot), what the character does, sound beats, and the transition out. Every screen we build names its flow.md row and matches its timing. The usual ~1 fps video sampler is too coarse for transitions; extract dense frames around each one: `ffmpeg -ss <t> -t 1.5 -i in.mp4 -r 30 f_%03d.png`.

**2. Style sheet** (`refs/ui/style.md`, numbers before frames; show it to me before building more than one screen):
```
World idea: <the real object the UI is made of: a race-car dash, a ticket stub, a toy box, a field journal>
Palette:    <5-7 hex max: base, surface, ink, hero accent, 1-2 role colours (health, currency)> + where each is allowed
Type:       <display + body font, px sizes at 1920x1080, tracking, italics, case>
Shapes:     <corner radius px or "none, cut corners 12 px", slant angle in degrees, stroke px or "no strokes">
Depth:      <layers per panel (base, inner, highlight, texture, shadow), shadow offset px + transparency>
Texture:    <grain / halftone / paper / carbon + transparency, or "flat by choice">
Icons:      <one family: style, stroke weight, fill rule, 64/128 px grid>
Motion:     <enter ms + easing, exit ms, hover scale, press scale, stagger ms, idle loop period>
Sound:      <hover, press, open, close, error>
Never:      <the defaults we're fighting, one per line>
```
"Clean", "modern" and "sleek" aren't values. Rules for the values:
- One shape motif with ONE global angle for everything (Beastieball: all parallelograms, one tilt).
- Contrast in extremes: font weights 100-200 against 800-900 (never 400 against 600); size jumps of 3x+ between levels.
- One dominant colour plus sharp accents, colour by meaning (health, currency, danger). Store the palette as indexed slots so a theme swap is one list.
- Atmosphere behind panels (a looping pattern, the world blurred, a texture), never a flat default.
- Never Gotham, Montserrat, Roboto, Arial or Inter-alikes as the display face. Roblox can't load your own .ttf, so lettering that matters goes on a glyph sheet (below).

**3. Why AI UI looks AI.** Fail the screen if 2+ of these are present:
- Stock Roblox: UICorner 8 everywhere, Gotham/Arial text on slabs, default white/grey/black, flat TextButtons, bars drawn as a scaled coloured Frame.
- Everything centred and evenly spaced; every card the same size; no hero.
- Purple-to-blue gradient soup, glow on everything, glassmorphism with nothing behind the glass.
- Decoration with no job: hairlines, thin underlines under titles, corner brackets, barcodes, "EP.01 //", fake kanji.
- Hard UIStroke on all text, black backing boxes, label tabs.
- Emoji or mixed-style icons; stretched aspect ratios.
- States that look the same, or differ by colour only.
- Titles that are just big TextLabels.
- Dead motion: pop-ins with no ease, everything moving at once, linear easing, the same fade on everything, routine transitions over 500 ms.
- One radius and one padding on every element; three equal cards in a row; round-number fake stats; display text under 24 px.
- No world idea.

The cause has a name: distributional convergence. With no direction, the model picks the statistically safest choice. Fix it with direction (refs and a style sheet). Trying harder doesn't help. Gut check: does it feel like it came from somewhere? does it have a voice? would anyone notice if it disappeared?

**4. What premium looks like:**
- A hero per screen, 2-3x bigger or brighter than the rest; a planned eye path (big, medium, small).
- Built art. Roblox downsizes uploads over 1024x1024, so export at 1024 max per image, tile big art, and 9-slice anything that stretches (ScaleType = Slice + SliceCenter from the 9-Slice Editor). Live Frames do layout; images carry the look. Soft shadow = a blurred shape image 9-sliced behind the panel, not stacked strokes. Gradient outline = a UIGradient parented to the UIStroke.
- Layering: a hero panel is 3 to 5 stacked layers (base shape, inner bevel or highlight, low-opacity texture, accent edge, soft shadow). A button has its own pressed art.
- Lettering for titles, logos, "STAGE CLEAR", rank-ups and damage numbers: render glyphs to a sheet (Blender or Python PIL), one ImageLabel per glyph using ImageRectOffset, stack layers (extrusion, outline, fill, sheen), and tween each glyph with a phase offset.
- Legibility from contrast and a few role colours, not strokes on everything.
- Sprite motion: GIFs can't upload; step ImageRectOffset through a sheet.
- Real states: idle, hover, press, selected, disabled, owned, locked, new. Each designed, each with a word or icon too.
- Motion with weight: menu wipes 200-300 ms plus an ease-out settle with no overshoot. Overshoot (Back Out 0.25-0.35 s, 5-10% past the target) only on rewards, popups and toasts. Quick exits 0.12-0.2 s with no overshoot. Stagger 30-80 ms per item, 0.4 s total max. Idle loops slow (2-4 s) and paused when hidden.
- Sound on every interaction. Silent UI reads cheap.
- Wear where the world has it: a -2 to -4 degree angle, paper grain, a scuffed edge.

Roblox build facts (recheck in the docs):
- Safe area: ScreenGui.ScreenInsets = CoreUISafeInsets; read GuiService.TopbarInset at runtime (~58 px), never hardcode it.
- UICorner can be Scale; UIStroke is offset only, so pick a thickness that reads at 844x390. Design mobile-first; test in the Device Emulator at 3 sizes.
- Gotham and Arial are deprecated; Builder Sans is the default. Set fonts with Font.fromId or Font.fromName. One display family and one text family max.
- Timings: press scale 0.96-0.98 in 90-120 ms; hover 100-150 ms; tabs and small panels 160-240 ms; modals 200-300 ms; pop-ins start at scale 0.9 or more, never 0.
- A click sound under 100 ms on every press; confirm and cancel sound different.
- Spacing on a 4 or 8 px grid, but padding varies by hierarchy.

Vector controls. Write each element as hand-made SVG from the style sheet (one global slant, the shape motif, the palette): `<path>` silhouettes with cut corners and notches, linear and radial gradients for bevel and sheen, feGaussianBlur for glow and soft shadow, feTurbulence for grain, masks for wear. Render each state to a transparent PNG (CairoSVG, Inkscape CLI or a headless browser all work), max 1024 px. Keep sources in `ui_src/`, PNGs in `ui_out/`.
- Meters are layered art: a 9-sliced back plate, fill art clipped by a CanvasGroup or an ImageRectSize crop (never stretched), a lag layer that trails 0.3-0.5 s behind on damage, a bright leading-edge sprite, tick marks, a frame on top. Ring meters: a sheet of N fill steps flipped with ImageRectOffset.
- Buttons: art per state (press = new art 2-4 px lower with a shorter shadow), an icon from the same family, hit area at least 44 px even when the art is slanted (an invisible ImageButton sized to the hit box, the art as a child).
- When a screen needs many pieces, write a generator: an SVG template filled from the style sheet tokens. Keep it in `tools/` and reuse it.
- The label stays the hero: sheen streaks at most 15% opacity, text shadow at most 3 px, inactive tab text at least 4.5:1 contrast at 20 px or more.

**5. Build loop for a screen:**
1. Mock it roughly over the real game (in Play, or as an HTML page) and capture 3 frames: open, mid-transition, settled.
2. Put it next to the 2 best references at the same size. Fresh critic subagent: "Does it look like a shipped game or AI-made? Max 5 problems, ranked, each with a fix in px/hex/ms. Name 2 things that are good." For taste calls, A/B t...

<!-- SOURCE TRUNCATED HERE. Missing: rest of B8 (incl. "stale-proofing"), B9, B10, B11, B12, B13, B14, B18 and any later sections. -->
