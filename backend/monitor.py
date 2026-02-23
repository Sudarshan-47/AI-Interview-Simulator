import cv2, mediapipe as mp, numpy as np, base64

mp_face=mp.solutions.face_detection.FaceDetection(model_selection=0)
mp_mesh=mp.solutions.face_mesh.FaceMesh()

def analyze_base64(img_b64):

    img_bytes=base64.b64decode(img_b64.split(",")[1])
    nparr=np.frombuffer(img_bytes,np.uint8)
    frame=cv2.imdecode(nparr,cv2.IMREAD_COLOR)

    rgb=cv2.cvtColor(frame,cv2.COLOR_BGR2RGB)

    faces=mp_face.process(rgb)
    count=len(faces.detections) if faces.detections else 0

    warning=None
    if count>1:
        warning="⚠ Multiple people detected"

    mesh=mp_mesh.process(rgb)
    confidence=50

    if mesh.multi_face_landmarks:
        h,w,_=frame.shape
        for face in mesh.multi_face_landmarks:
            nose=face.landmark[1]
            x=int(nose.x*w)
            confidence=max(0,100-int(abs(x-w/2)/(w/2)*100))

    return {
        "faces":count,
        "confidence":confidence,
        "phone":False,
        "warning":warning
    }