# 头像裁切：只裁切，脸居中。值为 (原图, 左, 上, 宽)，高 = 宽 * 4/3，输出 312x416
# 原图没有提交，来源和许可见 CREDITS.md。用法：python crop_user.py 原图目录 输出目录
import cv2, sys, os
import numpy as np
from PIL import Image
C = {'manstein': ('manstein.png', 0, 0, 588), 'model': ('model.webp', 92, 140, 1150), 'georges': ('georges.jpg', 165, 8, 620),
     'mcclusky': ('mcclusky.jpg', 140, 55, 346), 'yamaguchi': ('yamaguchi.jpg', 188, 20, 424), 'leonidas': ('leonidas.jpg', 40, 14, 410),
     'xerxes': ('xerxes.jpg', 104, 66, 518), 'kutuzov': ('kutuzov.jpg', 165, 80, 580), 'medina': ('medina.jpg', 106, 56, 284),
     'lenin': ('lenin.jpg', 246, 70, 1031),
     # 第二批，用户 2026-12-23 提供
     'hitler': ('hitler.png', 295, 20, 760), 'hoth': ('hoth.png', 0, 0, 479), 'stalin': ('stalin.png', 95, 10, 760), 'zhukov': ('zhukov.png', 150, 10, 840),
     'rokossovsky': ('rokossovsky.png', 210, 5, 980), 'vatutin': ('vatutin.png', 65, 10, 330), 'brauchitsch': ('brauchitsch.png', 57, 0, 340), 'guderian': ('guderian.png', 150, 10, 1290),
     'rundstedt': ('rundstedt.png', 5, 5, 270), 'rommel': ('rommel.png', 30, 5, 700), 'gamelin': ('gamelin.png', 10, 0, 1060), 'gort': ('gort.png', 35, 15, 290),
     'degaulle': ('degaulle.png', 235, 20, 800), 'huntziger': ('huntziger.png', 25, 5, 420), 'nimitz': ('nimitz.png', 5, 70, 470), 'spruance': ('spruance.png', 14, 0, 235),
     'fletcher': ('fletcher.png', 495, 0, 640), 'yamamoto': ('yamamoto.png', 190, 10, 520), 'nagumo': ('nagumo.png', 330, 110, 860), 'napoleon': ('napoleon.png', 440, 130, 320),
     'constantine11': ('constantine11.png', 45, 22, 200), 'drake': ('drake.png', 560, 60, 620), 'howard': ('howard.png', 170, 170, 220), 'philip2': ('philip2.png', 375, 20, 820),
     'jefferson': ('jefferson.png', 270, 150, 1060), 'adams': ('adams.png', 430, 240, 900), 'franklin': ('franklin.png', 270, 170, 960), 'hancock': ('hancock.png', 380, 365, 320),
     'mehmed2': ('mehmed2.png', 100, 130, 1180),
     # 新加坡：维基共享上的公有领域照片，等用户换更清楚的
     'yamashita': ('yamashita.jpg', 163, 40, 400), 'bennett': ('bennett.jpg', 65, 35, 190), 'percival': ('percival.jpg', 260, 50, 560), 'wavell': ('wavell.jpg', 930, 10, 1300),
     'mutaguchi': ('mutaguchi.jpg', 48, 15, 170), 'terauchi': ('terauchi.jpg', 295, 60, 1060), 'matsui': ('matsui.jpg', 80, 10, 500)}
src, out = sys.argv[1:3]
for k, (f, x, y, w) in C.items():
    p = os.path.join(src, f)
    if not os.path.exists(p): continue
    im = cv2.cvtColor(np.array(Image.open(p).convert('RGB')), cv2.COLOR_RGB2BGR)[y:y + w * 4 // 3, x:x + w]
    cv2.imwrite(os.path.join(out, k + '.jpg'), cv2.resize(im, (312, 416), interpolation=cv2.INTER_AREA if w > 312 else cv2.INTER_CUBIC), [cv2.IMWRITE_JPEG_QUALITY, 93])
