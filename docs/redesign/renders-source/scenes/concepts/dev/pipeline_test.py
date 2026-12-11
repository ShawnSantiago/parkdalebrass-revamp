"""1) Is image.pixels of a Cycles RGBA EXR premultiplied?  2) Does save_render of the linear EXR
reproduce the normal PNG (Khronos + exposure + white balance)?"""
import sys, os
sys.path.insert(0, '/tmp/claude-0/-home-user-parkdalebrass-revamp/e54d4393-a275-5163-bee1-b666adb65d3b/scratchpad/render/scenes/concepts')
import numpy as np, bpy
from PIL import Image
import concepts as C
out = os.path.join(C.R, 'out', 'concepts', 'dev')
W, H = 256, 320
S = C.SET
sc = C.pb.setup_scene(W, H, 24, seed=3, exposure=S['exposure'], view_transform=S['view_transform'], look='None', white_balance_k=S['white_balance'])
built = C.PIECES['brockton']()
cam = C.pb.camera(look_at=(0,0,0), distance=100, elevation_deg=S['elevation'], focal_mm=100, fstop=None, name='c')
st = C.frame_subject(cam, built['subject'], W, H, S['fill'], S['centre'], S['elevation'], 0)
s = st['frame_w'] / S['ref_frame_w']
g = C.pb.ground(C.concept_linen(8, 1, 1.65, (1, 1.093, 1.255)), size=(600, 600))
k = S['key']
C.pb.key_light(target=tuple(st['look_at']), distance=k['distance']*s, size=(k['size'][0]*s, k['size'][1]*s), fill=k['fill'], cards=False, env=S['env'])
C.pb.reflector_cards(tuple(st['look_at']), strength=2.0, distance=300*s, back_elevation_deg=S['back_elevation'])
# normal PNG
png = os.path.join(out, 'pipe_normal.png'); sc.render.filepath = png
bpy.ops.render.render(write_still=True)
# same render to EXR: Render Result can be saved in both formats from the same render
rr = bpy.data.images['Render Result']
exr = os.path.join(out, 'pipe_normal.exr')
sc.render.image_settings.file_format = 'OPEN_EXR'; sc.render.image_settings.color_depth = '32'
rr.save_render(exr, scene=sc)
im = bpy.data.images.load(exr)
print('loaded colorspace', im.colorspace_settings.name, 'alpha_mode', im.alpha_mode, 'is_float', im.is_float)
a = np.empty(W*H*4, np.float32); im.pixels.foreach_get(a); a = a.reshape(H, W, 4)
new = bpy.data.images.new('comp', W, H, alpha=False, float_buffer=True)
print('new colorspace', new.colorspace_settings.name)
new.pixels.foreach_set(a.ravel())
sc.render.image_settings.file_format = 'PNG'; sc.render.image_settings.color_depth = '8'; sc.render.image_settings.color_mode = 'RGB'
png2 = os.path.join(out, 'pipe_resaved.png')
new.save_render(png2, scene=sc)
A = np.asarray(Image.open(png)).astype(int); B = np.asarray(Image.open(png2)).astype(int)
print('normal vs resaved: max abs diff', np.abs(A-B).max(), 'mean', np.abs(A-B).mean())
# premultiplied test with transparent film
g.is_holdout = True; sc.render.film_transparent = True
sc.render.image_settings.file_format = 'OPEN_EXR'; sc.render.image_settings.color_mode = 'RGBA'; sc.render.image_settings.color_depth = '32'
exr2 = os.path.join(out, 'pipe_holdout.exr'); sc.render.filepath = exr2
bpy.ops.render.render(write_still=True)
im2 = bpy.data.images.load(exr2)
b = np.empty(W*H*4, np.float32); im2.pixels.foreach_get(b); b = b.reshape(H, W, 4)
al = b[..., 3]; edge = (al > 0.2) & (al < 0.6); full = al > 0.999
# compare luminance of edge pixels to the same pixels in the normal render (straight alpha would be ~ piece colour)
lum = lambda x: x[..., :3].mean(-1)
print('edge px', edge.sum(), 'mean alpha', al[edge].mean(), 'edge rgb mean', lum(b)[edge].mean(), 'full piece rgb mean', lum(b)[full].mean())
print('edge rgb/alpha mean', (lum(b)[edge] / al[edge]).mean())
