"""Build the Bellwoods flat-lay with several chain jitter seeds and report link clearance (no render)."""
import sys, io, contextlib
sys.path.insert(0, '/tmp/claude-0/-home-user-parkdalebrass-revamp/e54d4393-a275-5163-bee1-b666adb65d3b/scratchpad/render/scenes/concepts')
import concepts as C
for seed in [int(a) for a in sys.argv[1:]]:
    C.pb.setup_scene(64, 80, 1)
    arm_l, arm_r = C.bellwoods_arms()
    buf = io.StringIO()
    with contextlib.redirect_stdout(buf), contextlib.redirect_stderr(buf):
        nk = C.pb.necklace_flatlay(center=(0, 0), rotation_deg=7, arm_left=arm_l, arm_right=arm_r, seed=seed, clasp=False)
    print('seed', seed, 'min clearance %.4f' % nk['chain']['min_clearance'])
