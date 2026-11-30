"""Debug aid: what does the signet face see?  Puts a wide camera on the face, looking along its
mirror direction, with every glossy-only card made visible.  Writes out/hero/diag/face_view.png and
prints which object the mirror ray hits (the hero scrim must be hit, not pblib's back card)."""
import sys, math
sys.path.insert(0, '/tmp/claude-0/-home-user-parkdalebrass-revamp/e54d4393-a275-5163-bee1-b666adb65d3b/scratchpad/render/scenes/hero')
import hero, bpy, numpy as np
from mathutils import Vector
import pblib as pb
v = hero.VARIANTS['desktop']; s = hero.SET
pb.setup_scene(400, 300, 8, exposure=s['exposure'], white_balance_k=s['white_balance_k'])
ring, nk = hero.build_set(s)
k = s['key']
pb.key_light(target=(0, 0, 4), azimuth_deg=k['azimuth_deg'], elevation_deg=k['elevation_deg'],
             distance=k['distance'], size=k['size'], fill=k['fill'], card_strength=k['card_strength'], env=k['env'],
             back_elevation_deg=v['cam']['elevation_deg'] - 10.0)
cam = hero.setup_camera(v, 608, 640)
card = hero.face_scrim(ring, cam, s['scrim'])
W = pb.world_vertices(ring); top = W[W[:, 2] > W[:, 2].max() - 0.05]; fc = Vector(top.mean(0))
vd = (fc - cam.location).normalized(); m = Vector((vd.x, vd.y, -vd.z))
for o in bpy.data.objects:
    if o.name.startswith('pb_card') or o.name.startswith('hero_scrim'):
        o.visible_camera = True
c2 = bpy.data.objects.new('c2', bpy.data.cameras.new('c2')); bpy.context.scene.collection.objects.link(c2)
c2.data.lens = 12; c2.data.sensor_width = 36
c2.location = fc + m * 0.5
c2.rotation_euler = m.to_track_quat('-Z', 'Y').to_euler()
bpy.context.scene.camera = c2
pb.render('/tmp/claude-0/-home-user-parkdalebrass-revamp/e54d4393-a275-5163-bee1-b666adb65d3b/scratchpad/render/out/hero/diag/face_view.png')
sc = bpy.context.scene; dg = bpy.context.evaluated_depsgraph_get()
sv = (card.location - fc).normalized()
print('angle m vs scrim centre: %.2f deg; m el %.2f, scrim el %.2f' % (math.degrees(m.angle(sv)), math.degrees(math.asin(m.z)), math.degrees(math.asin(sv.z))))
hit = sc.ray_cast(dg, fc + m * 0.2, m); print('hit', hit[0], hit[4].name if hit[4] else None, hit[1])
print('card dims', card.dimensions, 'rot', [round(math.degrees(a),1) for a in card.rotation_euler])
print('c2 cam', c2.data.sensor_fit, c2.data.angle_y)
