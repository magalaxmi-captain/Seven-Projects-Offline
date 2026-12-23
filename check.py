from vision import *
from mediapipe.python.solutions.hands import Hands
from mediapipe.python.solutions.face_mesh import FaceMesh
t=Tracker()
for y in [20,40,60,80,60,40,20]: t.update([('car',(10,y,20,20))],60)
assert (t.up,t.down)==(0,1)
net=cv.dnn.readNetFromCaffe('net.txt','net.bin')
blank=np.zeros((480,640,3),np.uint8)
assert not list(detect(net,blank,False))
for cls in [Hands,FaceMesh]:
    with cls() as m: m.process(blank)
assert not cv.CascadeClassifier(cv.data.haarcascades+'haarcascade_frontalface_default.xml').empty()
print('Vision checks passed')
