# 头像：原照片只裁切、不调色，脸部居中
import cv2,numpy as np
R=__import__('os').environ.get('WHM_WORK','work')+'/'; O=R+'nara/o/'
C={'brauchitsch':('brauchitsch',112,11,198),'manstein':('manstein1',121,8,142),'guderian':('guderian',95,26,182),'rommel':('rommel',134,2,256),'rundstedt':('rund3',118,2,188),'gamelin':('gamelin1',104,0,180),'gort':('gort2',213,98,92),'degaulle':('degaulle3',98,46,88),
'yamamoto':('yamamoto',200,42,172),'nagumo':('nagumo',139,30,176),'fletcher':('fletcher',243,28,82),'spruance':('spruance',0,0,0),'nimitz':('nimitz',150,0,300),
'stalin':('stalin1',107,4,118),'zhukov':('zhukov1',150,4,262),'rokossovsky':('rokoss1',146,2,230),'vatutin':('vatutin',146,4,160),'hoth':('hoth',150,8,226),'hitler':('hitler2',0,0,0)}
r=[]
for k,(f,cx,y,w) in C.items():
    im=cv2.imread(O+f+'.jpg')
    if k=='manstein': im=cv2.imread(O+'manstein_user.png'); cv2.imwrite(R+'v5/faces/manstein.jpg',cv2.resize(im[0:784,0:588],(312,416),interpolation=cv2.INTER_AREA)); r.append(cv2.imread(R+'v5/faces/manstein.jpg')); continue
    if k=='hitler': print(im.shape); cv2.imwrite(R+'seg/h2.png',im); continue
    s=min(1,390/im.shape[1],380/im.shape[0])
    if k=='spruance':
        im=cv2.rotate(im[int(16/s):int(241/s),int(101/s):int(383/s)],cv2.ROTATE_90_CLOCKWISE); W=int(im.shape[1]*.93); x=int(im.shape[1]*.035); im=im[int(im.shape[0]*.005):,x:x+W][:int(W*4/3)]
    else:
        a,y,w=int((cx-w/2)/s),int(y/s),int(w/s); a=max(0,min(a,im.shape[1]-w)); im=im[y:y+int(w*4/3),a:a+w]
    im=cv2.resize(im,(312,416),interpolation=cv2.INTER_AREA if im.shape[1]>312 else cv2.INTER_CUBIC); cv2.imwrite(R+f'v5/faces/{k}.jpg',im,[cv2.IMWRITE_JPEG_QUALITY,93]); r.append(im)
r=[r[1]]+r[-5:]; cv2.imwrite(R+'seg/raw.png',np.hstack(r))
