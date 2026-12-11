# Premium Roblox shop UI - research findings (2026-12-08)
Repos (MIT): fraktality/spr (springs: damping .6 @4Hz pop, 1 @4Hz neutral), dphfox/Fusion, Reselim/Flipper, AlexanderLindholt/TweenPlus (tween ColorSequence), Orama-Interactive/Pixelorama Shading.gd (hue-shift), zfedoran/pixel-sprite-generator (outline = fill*0.3), TemporaryLooker22/Stud-UI-Clean-Roblox (measured tokens; ignore its asset ids).
Avoid: "Best ... 2026" bait repos (bilash360, animeshsingh3434, mehmetvedatnar-cmd, ohmylegshurtme-hue).

Motion: hover 1.05 / 0.08s Quad Out; press 0.92 / 0.05s; release 0.12s Back Out (own UIScale). Window open 0.86->1 0.32s Back Out + 24px slide Quint Out + blur 0->18 + FOV +8; close 0.16s Quad In to 0.88.
Cascade 0.4->1 0.35s Back Out, 0.03-0.05s stagger, cap ~0.4s total. Rays 20deg/s, alternate direction. Shine sweep Offset -1->1 0.7s every 2.5-4s (premium only).
Purchase: "+1 Item!" rise 24px fade 0.8s; banner 0.6->0.85 0.35s Back Out, hold 3.2s, queue. Denied: shake -5,5,-3,3,0 @0.04s + red text.
Text strokes by role: pill 2, generic 2.6, name 2.8, button 3, banner 3.5, title 4. Outline = dark tint of surface hue, not #000. Corners 2-6px frames, full round pills only.
Colour semantics: green confirm/cash, purple robux, red shop/locked, blue nav, yellow premium/claim, grey owned/done.
Pixel shading: lights hue toward 60deg (yellow) -12..-30 sat; darks toward 240deg (blue) +10..+15 sat; value floor 10%. Key light top-left 45deg. Highlight 2-4px upper-left (~5% of shape). Outline = darkest ramp tone. Drop shadow +5% down 40-55% alpha. No dither under 64px.
