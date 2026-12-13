import argparse, json, time, math
import cv2
p=argparse.ArgumentParser(); p.add_argument('--marker',action='store_true'); p.add_argument('--camera',type=int,default=0); a=p.parse_args()
d=cv2.aruco.getPredefinedDictionary(cv2.aruco.DICT_4X4_50)
if a.marker:
    img=cv2.aruco.generateImageMarker(d,0,400); cv2.imwrite('marker.png',cv2.copyMakeBorder(img,80,80,80,80,cv2.BORDER_CONSTANT,value=255)); print('marker.png'); raise SystemExit
cap=cv2.VideoCapture(a.camera)
if not cap.isOpened(): raise SystemExit('Camera unavailable')
det=cv2.aruco.ArucoDetector(d,cv2.aruco.DetectorParameters()); last=0
try:
    while True:
        ok,frame=cap.read()
        if not ok: break
        corners,ids,_=det.detectMarkers(frame); obs={'timestamp':time.time(),'marker_visible':False}
        if ids is not None:
            cv2.aruco.drawDetectedMarkers(frame,corners,ids)
            for i,mid in enumerate(ids.flatten()):
                if mid!=0: continue
                q=corners[i][0]; center=q.mean(axis=0); v=q[1]-q[0]; obs.update(marker_visible=True,id=int(mid),center_px=center.tolist(),angle_image_deg=math.degrees(math.atan2(float(v[1]),float(v[0])))); break
        if time.monotonic()-last>.25: print(json.dumps(obs),flush=True); last=time.monotonic()
        cv2.imshow('DexLoop ArUco / q to quit',frame)
        if cv2.waitKey(1)&255==ord('q'): break
finally: cap.release(); cv2.destroyAllWindows()
