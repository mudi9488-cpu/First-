import sys, math
sys.path.insert(0, "/home/user/First-/.claude/skills/cinematic-video-director/scripts")
import blender_kit as K
K.reset(); K.world_night()
K.street()
K.building_row(-1, seed=3); K.building_row(1, seed=7)
for y in (6, 30, 54):
    K.streetlight(7.6, y, side=1)
car = K.import_car("proto", loc=(1.6, 14, 0), rot_z=math.radians(180), paint=(0.01, 0.012, 0.015))
K.figure("a", loc=(-1.6, 12.5, 0), pose="ready", mask="origami")
K.figure("b", loc=(-0.6, 13.2, 0), pose="bag", mask="signal", bag=True)
K.figure("c", loc=(-2.6, 13.4, 0), pose="stand", mask="chrome")
K.area((-1.5, 9, 4), (-1.5, 13, 1.2), power=180, size=3, color=(0.55, 0.65, 1.0))
K.camera((0.4, 2.0, 1.25), (0.0, 14, 1.1), lens=32)
K.setup_render(sys.argv[-1])
K.render_still("/home/user/First-/video-production/productions/lookdev/lookdev_01.png")
