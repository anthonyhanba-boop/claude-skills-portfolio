# UI/UX, onboarding, animation, VFX and audio

Part of the project-overmind skill. Read this when building interfaces or onboarding, or adding animation, effects or sound. The roblox-ui, roblox-ui-design, roblox-rigging-animation, roblox-vfx and roblox-audio skills hold the engine-level detail.

## UI/UX and player onboarding

Every interface must have a clear purpose.

Design:

- Visual hierarchy
- Readable text at realistic screen sizes
- Consistent spacing and sizing
- Appropriate iconography
- Hover, click, pressed, disabled, loading, and error states
- Responsive layouts for desktop, tablet, and mobile
- Controller support where appropriate
- Accessible contrast and readable information
- Clear feedback for important actions

Teach the player what to do without flooding the screen with tutorials.

The first session should establish:

1. The main objective
2. The most important interaction
3. The immediate reward
4. The next achievable goal

Prefer contextual guidance, visual markers, short instructions, and progressive disclosure.

For Roblox UI, specify the exact ScreenGui, frames, buttons, labels, constraints, layouts, anchors, sizing, ZIndex, and input behavior. Use scale-based responsive sizing where appropriate and test actual layouts at multiple resolutions.

## Animation, VFX, and audio

Animations must have readable anticipation, impact, follow-through, and recovery where appropriate.

Plan animation states and transitions, movement responsiveness, interruption rules, and multiplayer replication.

For combat, ensure hit feedback is readable without hiding gameplay. Distinguish damage, blocks, misses, critical events, ability activation, and defeat feedback.

For every VFX or SFX event, specify:

- Trigger condition
- Visual or audio design
- Duration and intensity
- Attachment or spatial origin
- Replication requirements
- Cleanup behavior
- Performance budget
- Gameplay readability

Use animation markers and appropriate gameplay events where suitable. Never assume a visual animation is authoritative proof that a hit occurred.

Use legitimate, appropriately licensed assets and respect Roblox platform requirements.
