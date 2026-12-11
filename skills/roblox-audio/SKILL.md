---
name: roblox-audio
description: Sound design and audio systems for Roblox — choosing, sourcing, synthesising and layering sound effects, music and ambience; Sound and SoundGroup setup, 3D rolloff, variation, mixing and ducking, reverb and other sound effects, footsteps and material sounds, UI sounds, a client sound module, replication, preloading, and audio asset permissions. Includes a script that generates placeholder SFX as WAV files. Use this whenever the user asks for sounds, SFX, music, ambience, footsteps, a sound manager, volume settings, or says the game is silent, sounds are too loud/quiet/repetitive/cut off, sounds don't play, or only some players hear them.
---

# Roblox audio

Sound is half of how a game feels and the half most Roblox games neglect. roblox-game-feel says which actions need a sound; this skill is about getting good sounds and making them play correctly, at the right level, for the right players.

## What needs sound

Walk through the game and list sounds by category before adding any — gaps become obvious:

| Category | Examples | Notes |
|---|---|---|
| UI | Hover, click, open/close, error, purchase, notification | Short (under 0.2 s), quiet, consistent family |
| Player actions | Jump, land, footsteps, dash, swing, shoot, reload, equip | Must start instantly; vary every play |
| Impacts and results | Hit, hurt, death, break, explosion | Weight scales with importance |
| Rewards | Coin, pickup, level up, rare drop, quest complete | Pitched and pleasant; bigger rewards get longer, richer sounds |
| World | Doors, machines, water, fire, portals | 3D, looped where continuous |
| Ambience | Wind, birds, room tone, crowd | Looped, low, per area |
| Music | Menu, gameplay, combat, victory | Lowest in the mix |

## Getting the sounds

1. **Roblox audio library** — use `search_asset` (audio) when Studio tools are available. Confirm the sound actually loads and plays in this experience: audio has permission rules, and a sound the experience isn't allowed to use fails silently with a console warning. Check the console after testing.
2. **Synthesised placeholders** — `scripts/synth_sfx.py` in this skill generates retro/arcade-style effects (UI, coin, pickup, power-up, level up, jump, land, dash, footstep, swing, hit, hurt, death, laser, shoot, explosion, magic, heal, teleport, door, countdown) as WAV, with `--pitch`, `--length` and `--seed` to make variations:

   ```
   python scripts/synth_sfx.py --list
   python scripts/synth_sfx.py coin --out sfx/coin.wav --pitch 1.2
   python scripts/synth_sfx.py all --out sfx/
   ```

   It only needs the standard library. With no system Python, run it with Blender's bundled interpreter or `blender --background --python scripts/synth_sfx.py -- coin --out coin.wav`. These suit stylised and arcade games and work as stand-ins elsewhere; say plainly that realistic sounds, voices and music need recorded or licensed audio.
3. **The user's own files or licensed packs.** Uploading audio to Roblox happens through the Creator Dashboard or Studio's Asset Manager under the user's account (mp3/ogg/wav/flac; there are length limits and monthly upload quotas). You may not have a tool that uploads local audio — check; if not, hand over the files with clear names and ask for the asset IDs back. Only use audio the user has the rights to.

Whatever the source, sounds in one game should feel like a family: similar character (all chiptune, all realistic, all soft), similar loudness, no long silent lead-in (a 50 ms gap at the start of a file makes an action feel laggy).

## Playing sounds

- **2D (UI, personal feedback, music)**: Sound parented to `SoundService` or the GUI; play from a LocalScript. `SoundService:PlayLocalSound(sound)` plays one without needing a parent in the world.
- **3D (world)**: parent the Sound to a Part or Attachment at the source. Set `RollOffMode` (`InverseTapered` is a good default), `RollOffMinDistance` (full volume inside this) and `RollOffMaxDistance` (inaudible beyond). Small sounds: about 5 / 40 studs; big ones like explosions: 20 / 200+. Default max distance is far too large for most effects — everything audible everywhere is mud.
- **Variation**: never play the identical sound twice in a row. Randomise `PlaybackSpeed` within ±5–10 %, slightly randomise `Volume`, and for frequent sounds (footsteps, hits, gunshots) rotate between 3–5 different samples, avoiding the one just played.
- **Overlap**: calling `:Play()` on a playing Sound restarts it and cuts the tail. For sounds that overlap themselves, clone the template, play, and destroy on `Ended` (or set `PlayOnRemove` and destroy), or use a small pool.
- **Loops** (`Looped = true`): the file must loop seamlessly; fade in and out with a `Volume` tween rather than starting and stopping hard. Stop loops when their source is gone — orphaned loops are a classic bug.
- **Preload** sounds that must be instant with `ContentProvider:PreloadAsync` during loading; the first play of an unloaded sound is delayed or dropped.
- **Layering**: big moments are 2–3 sounds at once — a low thump for weight, a mid body, a bright transient for snap. Stagger by a few tens of milliseconds if they blur.

## Who hears it

- A sound played by a **server** script replicates to everyone — correct for shared world events, but it arrives with network delay.
- A sound played from a **LocalScript** is heard only by that player — correct for UI, the player's own action feedback, and anything personal.
- Typical pattern: the acting client plays its own sound immediately; the server tells other clients (remote, or as part of the same effect message used for VFX), and they play it in 3D at the source. Don't have the server also play it, or the actor hears it twice.

## Mixing

- Create `SoundGroup`s under SoundService — `Master` containing `Music`, `SFX`, `UI`, `Ambience` — and assign every Sound's `SoundGroup`. Volume sliders in settings then change one property per group; save the choices with player data.
- Starting levels (per-sound `Volume`): music 0.2–0.35, ambience 0.15–0.3, UI 0.3–0.5, ordinary SFX 0.5–0.8, key impacts up to 1. Then balance by ear: effects must be clearly audible over music.
- Loudness should track importance. A frequent sound must be quieter and shorter than a rare one, or it becomes fatiguing within minutes.
- **Ducking**: lower the Music group briefly (tween to ~40 % for a second) under big stingers, dialogue or victory fanfares, or use a `CompressorSoundEffect` with its sidechain set to the group that should push the music down.
- Limit how many of the same sound play at once (e.g. at most 3–4 coin sounds within 100 ms); thirty simultaneous copies are just loud noise.

## Effects and spaces

Sound effect instances go inside a Sound (affects that sound) or a SoundGroup (affects the whole group):

- `ReverbSoundEffect` — caves, halls, interiors; `SoundService.AmbientReverb` sets a global preset. Switch by zone.
- `EqualizerSoundEffect` — cut highs for "underwater", "behind a wall" or paused/menu states (apply to the group and tween the gains).
- `PitchShiftSoundEffect`, `DistortionSoundEffect`, `EchoSoundEffect`, `ChorusSoundEffect`, `FlangeSoundEffect`, `TremoloSoundEffect`, `CompressorSoundEffect` for character.
- Slow-motion: tween `PlaybackSpeed` down on the SFX group's sounds together with the gameplay.

Roblox also has a newer modular audio API (`AudioPlayer`, `AudioEmitter`, `AudioListener`, `Wire` and effect nodes). Check which system the place already uses and stay consistent; `Sound`/`SoundGroup` remains the simplest for most games.

## Music and ambience

- One controller on the client owns music. Crossfade between tracks over 1–2 s by tweening `Volume`; never cut hard or let two tracks play at full volume.
- Change music with game state (lobby, round, boss, victory) and region. A short stinger on the transition hides the join.
- Keep a playlist and shuffle so a single loop doesn't repeat for an hour.
- Ambience is a quiet loop per area plus occasional random one-shots (a bird, a creak) at random intervals and positions — this is what makes a map feel alive.

## Footsteps and materials

The default character scripts play one footstep sound for everything. For material-based footsteps: on the client, read `Humanoid.FloorMaterial`, map materials to sample sets (grass, wood, metal, stone, sand, water), and trigger steps from animation markers or a timer scaled to `Humanoid.WalkSpeed` while moving and grounded. Disable or replace the default running sound so they don't double. Other players' footsteps should be 3D and quieter, with a short rolloff.

## A sound module

Put sound templates in a folder (`ReplicatedStorage.Sounds`, sub-folders per category, variations as children of a folder named for the sound) and play by name from one client module — `Sounds.play("CoinCollect")`, `Sounds.playAt("Explosion", position)` — which handles cloning, variation, group assignment, concurrency limits and cleanup. Systems then never touch Sound instances directly, and retuning happens in one place.

## When sounds don't work

| Symptom | Check |
|---|---|
| Silent | Console warning about failed load/permissions; `Volume`; SoundGroup volume; sound parented somewhere it can't play from; 3D sound too far away |
| Only the actor (or nobody else) hears it | Played locally with no message to other clients |
| Heard twice | Played both locally and by the server |
| Cut off | Restarted by another `:Play()`, or parent destroyed before it finished |
| Delayed first time | Not preloaded, or silence at the start of the file |
| Heard across the whole map | Rolloff max distance left at default |
| Keeps looping after its source is gone | Loop never stopped/destroyed |

## Verify

You cannot hear the game. What you can check: sounds exist with valid IDs, `IsLoaded` becomes true, the console shows no audio errors during a playtest, sounds fire once per action (log or count), groups and volumes are set, and instances are cleaned up. Then tell the user exactly what to listen for — balance, repetition and timing — because only they can judge it.
