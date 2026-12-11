# pblib: Parkdale Brass stand-in render library

`pblib.py` (same folder). Blender 5.3 `bpy` module and Cycles on the CPU. These renders are **labelled stand-ins for the unpublished preview only**. Real photography replaces them.

```bash
R=/tmp/claude-0/-home-user-parkdalebrass-revamp/e54d4393-a275-5163-bee1-b666adb65d3b/scratchpad/render
$R/.venv/bin/python my_scene.py        # with sys.path.insert(0, R); import pblib as pb
```

## Conventions

- **Units are mm**: 1 Blender unit = 1 mm. Z is up and the ground is z = 0.
- **Azimuth**: 0 = camera side (-Y, looking +Y), +90 = right (+X), -90 = left. Elevation is in degrees above the horizon.
- **Everything resets per image.** Call `setup_scene()` first. It runs factory reset, Cycles CPU, `threads_mode='FIXED'` with `threads=2`, OIDN denoising, adaptive sampling (0.025), bounces 8/diffuse 2/glossy 6/transmission 0, caustics off, filter glossy 0.5 and indirect clamp 8.
- **Tone mapping** defaults to **Khronos PBR Neutral** at exposure -1.0, with white balance 5300 K. It is built for e-commerce colour fidelity and keeps brass yellow. AgX turned brass khaki-olive in tests. Pass `view_transform='AgX'` to use AgX with the Punchy look.
- **Meshes are cached** in `.pbcache/`, keyed on the parameters and the library source. The first build takes 2 to 10 s; after that, loading is under 1 s.
- **Rules**: no text, people, hands, packaging, tools, tags or engraving. These models are plain by design.

## Quick start (the standard P1 set)

```python
import sys; sys.path.insert(0, R); import pblib as pb
sc = pb.setup_scene(2048, 2560, samples=64, seed=1)
pb.ground(pb.charcoal_linen(rotation_deg=8), size=(500, 500))
ring = pb.signet_ring()                                   # raw shank + polished face
pb.set_pose(ring, (0, 0, 0), (0, 0, -38))                 # upright, turned 3/4
pb.rest_on_ground(ring, sink=0.25)                        # pressed 0.25 mm into the linen
pb.key_light(target=(0, 0, 8), back_elevation_deg=20)     # key + fill + cards + studio env
pb.camera(look_at=(0, 0, 9.5), distance=pb.frame_distance(23, 0.62), elevation_deg=30,
          focal_mm=100, fstop=22)
pb.render(R + '/out/the-brockton-raw-p1.png')
pb.post_process(R + '/out/the-brockton-raw-p1.png', R + '/out/the-brockton-raw-p1-01.jpg',
                size=(2048, 2560), vignette=0.12, grain=0.006)
```

## Scene, render and post

| Function | Notes |
| --- | --- |
| `setup_scene(width=800, height=1000, samples=64, seed=0, threads=2, exposure=-1.0, view_transform='Khronos PBR Neutral', look=None, white_balance_k=5300.0, adaptive_threshold=0.025, world_color=(0.0022,0.0019,0.0016), world_strength=1.0)` → scene | Resets Blender and applies all of the conventions above. The world is near-black and slightly warm, and is never light-sampled. |
| `render(path, scene=None)` → seconds | Writes an 8-bit sRGB PNG and prints `s` and `s/MP`. |
| `post_process(src_png, dst_jpg, size=None, vignette=0.0, grain=0.0, quality=88, focus=(0.5,0.5), png_master=True, seed=0)` | Crops to fill around `focus` (fractions of width and height), then resizes with LANCZOS to exactly `size=(w,h)`. Vignette (0 to 0.3) is applied in linear light; grain (0 to 0.02) is luminance grain. Writes an sRGB JPEG (4:4:4, embedded sRGB ICC) and a PNG master of the same name. |

## Lighting (call after the objects exist)

| Function | Notes |
| --- | --- |
| `key_light(target=(0,0,0), azimuth_deg=-62, elevation_deg=38, distance=260, size=(220,300), intensity=1.0, temperature=4800, spread_deg=100, raking=False, fill=0.04, fill_temperature=6000, cards=True, card_strength=1.0, env=1.8, camera_azimuth_deg=0, back_elevation_deg=20)` → `dict(key, fill, cards)` | The standard set. One warm softbox from camera-left that falls off across the frame. A faint cool fill from the opposite side, invisible in reflections. The reflector cards (below). `studio_env(env)`. `intensity` 1.0 makes a white card at `target` read scene-linear 1.0. `raking=True` gives a 9° elevation, 70 x 300 mm source with spread 60, for macro texture. If the camera azimuth is not 0, pass `camera_azimuth_deg`. Set `back_elevation_deg` about 10° below the camera elevation to put a bright-to-dark gradient across flat polished faces. |
| `reflector_cards(target, key_azimuth_deg=-62, strength=1.0, distance=300, temperature=4700, camera_azimuth_deg=0, back_elevation_deg=20)` → list | Four dim soft-strip emissive cards, visible **only to glossy rays**: not to the camera, not as diffuse light, and they cast no shadow. **back**: a wide strip behind. **top**: overhead, tilted back. **side**: a tall strip opposite the key, for rim light. **front**: a dim strip beside the camera, so camera-facing metal doesn't mirror black. |
| `reflector_card(name, target, azimuth_deg, elevation_deg, distance, size, strength, temperature=5200, axis='V', power=1.6)` → obj | One card. `power=None` gives a soft strip (peak in the middle); a number gives a 0-to-1 ramp along `axis`. |
| `studio_env(strength=1.0, temperature=5000, camera_azimuth_deg=0, key_azimuth_deg=-62)` | A glossy-only world "light tent": an overhead softbox, side strips, a back strip and a darker camera side. It lights nothing. |
| `area_light(name, target, azimuth_deg, elevation_deg, distance, size, intensity, temperature, spread_deg=180, shape='RECTANGLE', glossy_visible=True)` → obj | Any extra area light, with the same intensity calibration. |

## Camera

| Function | Notes |
| --- | --- |
| `camera(look_at=(0,0,0), distance=150, elevation_deg=30, azimuth_deg=0, focal_mm=100, fstop=11, focus_object=None, focus_distance=None, sensor_mm=36, roll_deg=0, shift=(0,0), name='pb_camera')` → obj | A full-frame physical camera with real thin-lens DOF (the f-number is converted for the mm scene). `fstop=None` turns DOF off. Focus is on `focus_object`, else `focus_distance`, else `look_at`. Sets `scene.camera`. Use f/16 to f/22 for whole-piece sharpness at 100 mm macro distances, and f/5.6 to f/8 for shallow editorial looks. |
| `frame_distance(object_size_mm, frame_fraction=0.6, focal_mm=100, sensor_mm=36, aspect=0.8)` → mm | The distance at which the object spans `frame_fraction` of the frame width. Use `aspect=1.0` for square frames and width/height for landscape frames. |

## Materials (each returns a new `bpy.types.Material`)

Metals take their brushing direction from the mesh UV map `UVMap` (U is in mm along the brushing). Every pblib model has one.

| Function | Look |
| --- | --- |
| `raw_brass(variation=0.0, roughness=0.17, brushed=1.0, scratches=0.35, name=None)` | The default everywhere: F0 (0.85, 0.69, 0.34), satin, anisotropic brushing along U, sparse fine scratches, slow tonal drift. Change `variation` (0 to 1) per piece so pieces aren't clones. |
| `polished_brass(variation=0.0, roughness=0.085, name=None)` | Signet face and pendant face: F0 (0.91, 0.78, 0.42), smooth but not a mirror. |
| `chrome(variation=0.0, roughness=0.045, name=None)` | Chrome-plated, for **the finishes scene only**: bright, cool, near mirror. |
| `charcoal_linen(rotation_deg=0, seed=0, tone=1.0)` | The default ground. Plain weave at about 0.52 x 0.58 mm, slubs, thread jitter, fibre fuzz, charcoal. |
| `raw_denim(rotation_deg=0, seed=0, tone=1.0)` | Very dark indigo, 3/1 twill. Warp indigo, lighter weft. |
| `charcoal_wool(rotation_deg=0, seed=0, tone=1.0)` | Charcoal wool flannel: 2/2 twill under a heathered, fuzzy surface, with soft sheen. |
| `green_felt(seed=0, tone=1.0)` | Royal green #173F31 wool felt: matted, mottled, no weave. **One accent prop at most.** |
| `dark_slate(seed=0, tone=1.0)` | Blue-black honed or riven slate, mottled, with fine grain and rare mineral glints. |
| `oiled_walnut(rotation_deg=0, seed=0, tone=1.0)` | Dark chocolate walnut, grain along X, pores, satin finish. |
| `matte_black_card(seed=0, tone=1.0)` | Near-black card stock with paper fibre and rare flecks. |

`tone` scales brightness. Use `rotation_deg` to turn the weave or grain off the camera axis (5 to 15° avoids a "graph paper" look). Constants: `BRASS_RAW`, `BRASS_POLISHED`, `CHROME`, `ONYX`, `RAISED_BLACK`, `ROYAL_GREEN`, `IVORY` (all linear) and `GROUNDS` (names).

## Ground and placement

| Function | Notes |
| --- | --- |
| `ground(material, size=(400,400), z=0.0, location=(0,0), wrinkle=0.0, flat_radius=45, seed=0, name='pb_ground')` → obj | Ground plane in mm. `wrinkle` (mm amplitude, 1 to 4 looks natural) adds soft fabric undulation only outside `flat_radius` of `location`, so pieces sit flat in the middle. The ground should fill the frame. |
| `set_pose(obj, location=(0,0,0), rotation_deg=(0,0,0))` | Sets XYZ Euler rotation in degrees. |
| `rest_on_ground(obj, z=0.0, sink=0.0)` | Moves the object vertically so its lowest point touches `z`. On soft fabric, `sink` 0.15 to 0.3 mm is plausible and lets a ring stand upright. |
| `settle(obj, z=0.0, sink=0.0, max_points=20000)` → tilt deg | Physically rests the object on the nearest stable face of its convex hull (for example, the pendant tilts about 4° onto its bail), then calls `rest_on_ground`. |
| `world_vertices(obj)`, `empty(name, location)` | Helpers. |

## Models (millimetres; each returns the mesh object, smooth-shaded, with custom normals from the SDF)

Every model accepts `location=(x,y,z)`, `rotation_deg=(rx,ry,rz)` and `name=`. `material=None` means raw brass.

| Function | Geometry and origin |
| --- | --- |
| `signet_ring(material=None, face_material=None, inner_d=18.2, face_l=13.0, face_w=11.0, face_t=2.2, shank_w=3.0, shank_t=1.8, res=0.055, ...)` | **The Brockton.** Ring axis (finger) is local **Y**, face on **+Z**, origin at the bore centre. Oval face 13 (along the finger) x 11 mm, flat and plain, with eased 0.5 mm edges. The shoulders flare into a 3 x 1.8 mm comfort-fit shank. Upright: `(0,0,rz)`. Lying flat: `(90,0,rz)`, then `settle`. Material slot 0 is the shank, slot 1 the face. |
| `round_pendant(material=None, face_material=None, diameter=20, thickness=2.0, edge_t=1.5, with_bail=True, res=0.05, ...)` | **The Bellwoods**, lying face-up. Disc in local XY on z=0, domed front, rolled edge. Soldered loop bail at **+Y** (about 4.9 mm outside, 1 mm wire), with its hole axis along X. Slot 1 is the polished face. |
| `pendant_bail_frame(pendant, diameter=20.0, thickness=2.0, edge_t=1.5)` → (centre, hole_axis, inner_r, outer_r) | Bail hole position in world space, for threading a chain. Pass the same sizes used to build the pendant. |
| `open_cuff(material=None, inner_w=60, inner_d=48, width=10, thickness=2, opening=25, edge_r=0.5, res=0.09, ...)` | **The Junction**, standing on its edge. Oval in local XY, band height along Z (0 to 10), opening centred on **-Y**, origin at the oval centre at the bottom edge. Fully rounded ends, eased edges, brushed along the band. |
| `textured_band(material=None, inner_d=18.0, width=6, thickness=1.8, facet=1.35, dent_depth=(0.05,0.12), dent_radius=14, seed=3, res=0.045, ...)` | **The Lansdowne**. Axis is local Y, origin at the centre. The outside has overlapping shallow hammer facets (about 1.35 mm); the inside is a smooth, slightly domed comfort fit. Change `seed` for a different hammering. |
| `lobster_clasp(material=None, length=10, res=0.035, ...)` | Lies flat in local XY. Origin at the centre of its attachment loop; the body runs along +Y, with the gate and trigger on +X. |
| `link_mesh(link_length=2.5, link_width=1.85, wire=0.55)` → Mesh | One oval cable link (local XY, long axis X), shared by every link. |

`res` is the meshing cell size in mm (surface nets plus SDF projection). Go smaller only for extreme macro.

## Chain

| Function | Notes |
| --- | --- |
| `cable_chain(points, link_length=2.5, link_width=1.85, wire=0.55, mode='surface', up=(0,0,1), roll_deg=45, jitter_deg=3, pitch=None, material=None, seed=0, clasp_end=False, ring_start=False, name='chain', check=True)` → `dict(links, parts, joints, pitch, min_clearance)` | Real interlocking links (linked duplicates), alternating 90° along a Catmull-Rom curve through `points` (N x 3, mm). In `mode='surface'` the points lie on the surface (their z is the surface height) and each link is lifted to touch it; `roll_deg=45` makes both link orientations rest on the surface, as real cable chain does. `mode='free'` treats the points as the chain centreline in space (for example from `catenary_points`), with link planes alternating from `up`. The default pitch is the middle of the valid range L/2 to L-2w. The log prints the minimum wire clearance, and a negative value lists the overlapping links. If that happens, loosen the curve (bend radius over 3 mm). `clasp_end` adds a jump ring and lobster clasp at the last point (lying flat); `ring_start` adds a jump ring and end ring at the first point. |
| `necklace_flatlay(center=(0,0), rotation_deg=0, arm_left=None, arm_right=None, loop_width=46, loop_height=70, chain_material=None, pendant_material=None, face_material=None, seed=0, ground_z=0.0, clasp=True, name='bellwoods')` → `dict(pendant, chain, bail_center)` | The pendant face-up (settled onto its bail), with the chain threaded through the bail (lifted into the hole) and running out in two arms that end in the clasp (right) and the end ring (left). Arms are lists of (x, y) in the bail frame: origin at the bail, +X along the bail axis, +Y away from the disc. `rotation_deg=0` puts the bail toward +Y (away from the camera). |
| `catenary_points(p0, p1, sag, n=60)` | A hanging curve. Use it with `mode='free', up=<normal of the hanging plane>`. |
| `pool_path(center=(0,0), r_outer=14, r_inner=5, turns=2.2, wobble=0.6, seed=0, z=0.0, lead=None)` | A loose inward spiral that never crosses itself. Keep `(r_outer-r_inner)/turns` at 3 mm or more. `lead=(x,y)` prepends the point the chain arrives from. |
| `s_curve_path(start=(-30,0), end=(30,0), amplitude=8, waves=1, n=40, z=0.0, phase=0.0)` | A gentle S-curve on the surface. |

## Render budget (measured on this machine, 2 threads)

| Render | Time | s/MP |
| --- | --- | --- |
| 640 x 800, 40 spp (the proof set, 12 scenes) | 23 to 54 s; median about 38 s | 44 to 105; median **about 75** |
| 1280 x 1600, 64 spp (signet on linen) | 218.7 s | 106.8 (**1.67 s per MP per sample**) |

- Fixed overhead is about 3 to 5 s per render, plus 2 to 10 s for the first mesh build of each model and parameter set.
- The linen bump keeps adaptive sampling running ground pixels to the sample cap, so cost scales almost linearly with sample count. OIDN cleans up the rest.
- **Finals:** 2048 x 2560 at **64 spp** takes about 9.5 min. 1600 x 2000 at 96 spp takes about 8.5 min. 2400 x 2530 should use about 56 spp, and 3360 x 1440 64 spp (about 9 min). Stay under about 12 min.
- Drafts: 640 x 800 at 32 to 40 spp takes about 40 s.

## Known limits

- Tone mapping is **Khronos PBR Neutral**, not AgX. Every AgX look rendered this brass khaki-olive; Khronos keeps its hue at about 41 to 44° (yellow, neither orange nor pale). `view_transform='AgX'` is still available.
- Rings "stand" by sinking 0.25 mm into the fabric, a stylist's trick. Use `settle()` for strictly physical rests.
- Vertical metal faces mirror the dark ground, so they read dark. That is physically right; show the brass through the face, curvature and camera angle (elevation 25 to 35° works).
- There is no true displacement: fabric relief is bump-only, so silhouettes at the ground plane stay flat. Under extreme macro the linen threads look slightly too even.
- Chain clearance is only checked link against link, not against the bail, the clasp or other chains. The defaults (necklace, pool, catenary) are clean; check custom paths visually. A tight inner spiral (r_inner under 5 mm) gives small overlaps (about 0.003 mm, invisible).

## Proof and examples

- `lib_tests.py` holds the proof scenes. Run `.venv/bin/python lib_tests.py all sheet --samples 40` to render them to `lib-tests/` and `lib-tests/contact_sheet.jpg`. These are the reference set-ups for P1-style shots: signet, pendant on chain, cuff, band, finishes, and the seven grounds.
- `dev/chain_modes.py` shows a pooled chain with a tangent lead-in and clasp, a hanging catenary, and `post_process`. `dev/raking.py` shows a raking macro.
