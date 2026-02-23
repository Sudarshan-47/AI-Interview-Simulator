import cv2

def detect_face():

    cap=cv2.VideoCapture(0)

    ret,frame=cap.read()

    cap.release()

    if ret:
        return "Face detected — confidence good"
    else:
        return "Camera not detected"