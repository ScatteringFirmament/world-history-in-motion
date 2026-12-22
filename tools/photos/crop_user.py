# 头像裁切：只裁切，脸居中。值为 (原图, 左, 上, 宽)，高 = 宽 * 4/3，输出 312x416
# 原图没有提交，来源和许可见 CREDITS.md。用法：python crop_user.py 原图目录 输出目录
import cv2, sys, os
import numpy as np
from PIL import Image
C = {'manstein': ('manstein.png', 0, 0, 588), 'model': ('model.webp', 92, 140, 1150), 'georges': ('georges.jpg', 165, 8, 620),
     'mcclusky': ('mcclusky.jpg', 140, 55, 346), 'yamaguchi': ('yamaguchi.jpg', 188, 20, 424), 'leonidas': ('leonidas.jpg', 40, 14, 410),
     'xerxes': ('xerxes.jpg', 104, 66, 518), 'kutuzov': ('kutuzov.jpg', 165, 80, 580), 'medina': ('medina.jpg', 106, 56, 284),
     'lenin': ('lenin.jpg', 246, 70, 1031), 'mehmed2': ('met-461519-0.jpg', 960, 640, 1720), 'constantine11': ('constantine11.jpg', 84, 44, 330)}
src, out = sys.argv[1:3]
for k, (f, x, y, w) in C.items():
    p = os.path.join(src, f)
    if not os.path.exists(p): continue
    im = cv2.cvtColor(np.array(Image.open(p).convert('RGB')), cv2.COLOR_RGB2BGR)[y:y + w * 4 // 3, x:x + w]
    cv2.imwrite(os.path.join(out, k + '.jpg'), cv2.resize(im, (312, 416), interpolation=cv2.INTER_AREA if w > 312 else cv2.INTER_CUBIC), [cv2.IMWRITE_JPEG_QUALITY, 93])
