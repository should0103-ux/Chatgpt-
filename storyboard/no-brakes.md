# NO BRAKES — 30-second original Blender Short

## Production intent
Original short built from generated Blender geometry and animation. No gameplay footage or stock video. Visual grammar follows the supplied references: first-person close details, quick story beats, dramatic lighting, explanatory inserts, then a wider exterior payoff. This is a preview build; the procedural geometry is a blocking/animation foundation, not a finished high-detail asset pack.

## Storyboard and Hinglish VO
| Time | Visual / Blender shot | Camera & action | Hinglish narration |
|---|---|---|---|
| 0–2s | Night highway, cockpit POV | Fast push toward windshield; warning display lights | “Socho, tum highway par ho…” |
| 2–5s | Dashboard / warning panel | Tight insert; warning amber pulses | “Aur achanak brakes fail ho jaate hain.” |
| 5–8s | Driver hands and steering | Small steering corrections; camera shake rises | “Brake dabao—kuch bhi response nahi.” |
| 8–12s | Road and stopped traffic | Long-lens view of red tail lamps growing larger | “Aage traffic jam hai, speed kam nahi ho rahi.” |
| 12–16s | Speedometer / pedal insert | Quick downward glance, needle climbs | “Handbrake bhi kaam nahi kar raha.” |
| 16–20s | Driver POV, red lights ahead | Rapid push, slight roll, red signal fills frame | “Ab sirf kuch seconds bache hain.” |
| 20–24s | Exterior wide traffic setup | Hard cut to elevated side angle; car approaches stopped vehicle | “Steering ko side mein modte ho…” |
| 24–28s | Crash / rollover | Keyframed roll, body impact, brief debris and camera shake | “Gaadi palat jaati hai—” |
| 28–30s | Final overhead freeze | Dramatic hold; title card “WHAT WOULD YOU DO?” | “Tum kya karte?” |

## Blender shot-building workflow
1. Block out the car cockpit, highway, stopped traffic and traffic signal with primitive meshes.
2. Replace cockpit/dashboard/traffic car with detailed modeled assets; bevel edges, add realistic materials and interior trim.
3. Build a reusable first-person camera rig at driver eye level; animate small head bob and steering response.
4. Animate the road environment and tail lamps to convey speed; add speedometer needle, brake pedal and handbrake close-up shots as separate camera cuts.
5. Render exterior crash from a second camera; keyframe vehicle translation and roll, then add wheel rotation, debris, dust and impact shake.
6. Render individual shots, assemble with VO, captions, whooshes, tire squeal and impact sound, then export 1080×1920 at 30 fps.

## Current preview scene
blender/no_brakes_preview.py creates the vertical scene and keyframes procedurally. The automated preview render currently targets 360×640 at 15 fps (30 seconds) to validate the scene before raising resolution and detail.
