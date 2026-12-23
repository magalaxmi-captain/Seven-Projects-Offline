import cv2 as cv
import numpy as np
import time, math, datetime, csv
from pathlib import Path

LABELS='background plane bicycle bird boat bottle bus car cat chair cow table dog horse motorbike person plant sheep sofa train TV'.split()
GREEN=(100,245,165)
RED=(75,75,255)

class Tracker:
    def __init__(self):
        self.tracks={}
        self.uid=self.up=self.down=0

    def update(self,boxes,line):
        free=set(self.tracks)
        result=[]
        for label,(x,y,w,h) in boxes:
            a,b=x+w//2,y+h//2
            side=1 if b>line+6 else -1 if b<line-6 else 0
            choices=[]
            for i in free:
                px,py,old,done,age,kind=self.tracks[i]
                d=math.hypot(px-a,py-b)
                if d<max(45,max(w,h)*0.8) and label==kind:
                    choices.append((d,i))
            if choices:
                _,i=min(choices)
                free.remove(i)
                _,_,old,done,_,_=self.tracks[i]
            else:
                self.uid+=1
                i,old,done=self.uid,0,False
            event=''
            if side*old<0 and not done:
                done=True
                self.up+=int(side<0)
                self.down+=int(side>0)
                event='up' if side<0 else 'down'
            self.tracks[i]=(a,b,side or old,done,0,label)
            result.append((i,event))
        for i in free:
            t=self.tracks[i]
            if t[4]>=7: del self.tracks[i]
            else: self.tracks[i]=(*t[:4],t[4]+1,t[5])
        return result

def detect(net,img,traffic):
    h,w=img.shape[:2]
    net.setInput(cv.dnn.blobFromImage(img,1/127.5,(300,300),(127.5,)*3))
    for row in net.forward()[0,0]:
        label=LABELS[int(row[1])]
        if row[2]<.45 or traffic and label not in ('car','bus','motorbike','bicycle'): continue
        x,y,r,b=(np.clip(row[3:],0,1)*[w,h,w,h]).astype(int)
        yield label,(x,y,r-x,b-y),round(float(row[2])*100)

def ratio(p,ids):
    a,b,c,d,e,f=[p[i] for i in ids]
    return (math.dist(b,f)+math.dist(c,e))/max(1,2*math.dist(a,d))

def text(img,msg,x=12,y=27,color=GREEN):
    for col,size in [((0,0,0),4),(color,2)]:
        cv.putText(img,msg,(x,y),cv.FONT_HERSHEY_SIMPLEX,.59,col,size,cv.LINE_AA)

def run(mode,title,port):
    src=input('Camera number [0] or local video path: ').strip().strip('"') or '0'
    camera=src.isdecimal()
    cap=cv.VideoCapture(int(src) if camera else src)
    model=board=log=None
    try:
        if not cap.isOpened(): raise RuntimeError('Cannot open camera or video')
        if mode in (1,3):
            from mediapipe.python.solutions.hands import Hands
            model=Hands(max_num_hands=1)
        if mode==4:
            from mediapipe.python.solutions.face_mesh import FaceMesh
            import os, shutil, subprocess
            if os.name=='nt': import winsound
            model=FaceMesh(max_num_faces=1)
        if mode==6:
            face=cv.CascadeClassifier(cv.data.haarcascades+'haarcascade_frontalface_default.xml')
        if mode in (2,7):
            net=cv.dnn.readNetFromCaffe('net.txt','net.bin')
        stamp=datetime.datetime.now().strftime('%Y%m%d-%H%M%S')
        if mode==7:
            tracker=Tracker()
            log=open('output/traffic-'+stamp+'.csv','w',newline='')
            writer=csv.writer(log)
            writer.writerow(['frame','track','class','direction'])
        if port:
            import serial
            board=serial.Serial(port,115200,timeout=.25,write_timeout=.5)
            time.sleep(2)
            board.reset_input_buffer()
        canvas=prev=closed=None
        ink=GREEN
        last=beep=frame=0
        threshold=.21
        hold=1.5
        fps=cap.get(cv.CAP_PROP_FPS) or 30
        cv.namedWindow(title,cv.WINDOW_AUTOSIZE)
        while True:
            ok,img=cap.read()
            if not ok:
                if not frame: raise RuntimeError('No frames received')
                break
            frame+=1
            now=time.monotonic()
            clock=now if camera else frame/fps
            img=cv.resize(img,(800,max(1,round(800*img.shape[0]/img.shape[1]))))
            if camera and mode in (1,3,4,6): img=cv.flip(img,1)
            h,w=img.shape[:2]
            out=0
            if mode in (1,3,4):
                result=model.process(cv.cvtColor(img,cv.COLOR_BGR2RGB))
                faces=result.multi_face_landmarks if mode==4 else result.multi_hand_landmarks
                p=[(round(q.x*w),round(q.y*h)) for q in faces[0].landmark] if faces else []
            if mode==1:
                if canvas is None: canvas=np.zeros_like(img)
                point=None
                if p:
                    point=p[8] if p[8][1]<p[6][1] and p[12][1]>p[10][1] else None
                    cv.circle(img,p[8],9,ink,2)
                    if point and prev and math.dist(point,prev)<125:
                        cv.line(canvas,prev,point,ink,6,cv.LINE_AA)
                prev=point
                mask=canvas.any(axis=2)
                img[mask]=canvas[mask]
                status=('DRAW' if point else 'MOVE')+'   1/2/3 color   C clear   S save'
            elif mode==3:
                if p:
                    gap=math.dist(p[4],p[8])/max(1,math.dist(p[0],p[9]))
                    out=round(255*float(np.clip((gap-.12)/1.12,0,1)))
                    cv.line(img,p[4],p[8],GREEN,4)
                cv.rectangle(img,(15,50),(15+out,70),GREEN,-1)
                status=('PWM '+str(out) if p else 'No hand / LED off')+'   '+(port or 'Simulation')
            elif mode==4:
                status='Tracking lost'
                if p:
                    eyes=[(33,160,158,133,153,144),(362,385,387,263,373,380)]
                    ear=sum(ratio(p,e) for e in eyes)/2
                    for e in eyes:
                        for j in e: cv.circle(img,p[j],2,GREEN,-1)
                    closed=(clock if closed is None else closed) if ear<threshold else None
                    duration=0 if closed is None else clock-closed
                    status=f'Eyes {ear:.2f}   limit {threshold:.2f}   closed {duration:.1f}s'
                    if duration>=hold:
                        out=256
                        status='ALERT   '+status
                        if now-beep>.8:
                            if os.name=='nt': winsound.MessageBeep()
                            elif shutil.which('spd-say'): subprocess.Popen(['spd-say','Alert'])
                            else: print(chr(7),flush=True)
                            beep=now
                else: closed=None
                text(img,(port or 'Simulation')+'   +/- adjust limit',12,56)
            elif mode==6:
                boxes=face.detectMultiScale(cv.equalizeHist(cv.cvtColor(img,cv.COLOR_BGR2GRAY)),1.12,5,minSize=(48,48))
                for x,y,b,d in boxes: cv.rectangle(img,(x,y),(x+b,y+d),GREEN,2)
                status=f'Faces  {len(boxes)}'
            else:
                objects=list(detect(net,img,mode==7))
                status=f'Objects  {len(objects)}'
                if mode==7:
                    line=h//2
                    ids=tracker.update([(a,b) for a,b,_ in objects],line)
                    cv.line(img,(0,line),(w,line),(0,210,255),2)
                    status=f'UP  {tracker.up}     DOWN  {tracker.down}     TOTAL  {tracker.up+tracker.down}'
                for j,(label,(x,y,b,d),score) in enumerate(objects):
                    tag=f'{label} {score}%'
                    if mode==7:
                        i,event=ids[j]
                        tag=f'{label} #{i}'
                        if event:
                            writer.writerow([frame,i,label,event])
                            log.flush()
                    cv.rectangle(img,(x,y),(x+b,y+d),GREEN,2)
                    text(img,tag,x,max(48,y-5))
            if board and now-last>.1:
                board.write(f'{out}\n'.encode())
                if board.readline().strip()!=str(out).encode(): raise RuntimeError('Uno did not confirm output. Check firmware and port.')
                last=now
            text(img,status,color=RED if out==256 or status=='Tracking lost' else GREEN)
            text(img,'Q exit',w-83,27)
            cv.imshow(title,img)
            k=cv.waitKey(1)&255
            if k in (27,ord('q')) or cv.getWindowProperty(title,cv.WND_PROP_VISIBLE)<1: break
            if k in (43,61,45): threshold=max(.05,min(.55,threshold+(-.01 if k==45 else .01)))
            if mode==1:
                if k==99: canvas.fill(0)
                if k in (49,50,51): ink=[GREEN,RED,(245,165,60)][k-49]
                if k==115:
                    path=f'output/drawing-{stamp}-{frame}.png'
                    if cv.imwrite(path,canvas): print('Saved',path)
    finally:
        cap.release()
        cv.destroyAllWindows()
        if model: model.close()
        if log:
            log.close()
            print('Up',tracker.up,'Down',tracker.down,'Saved',log.name)
        if board:
            try: board.write(b'0\n')
            finally: board.close()
