import cv2
import os
import numpy as np
from ultralytics import YOLO
from deepface import DeepFace

def get_emotion(face):
    try:
        result = DeepFace.analyze(face, actions=['emotion'], enforce_detection=False)
        return result[0]['dominant_emotion']
    except:
        return "unknown"

print("DeepFace loaded, starting vision...")
from deepface import DeepFace

# -------------------- YOLO (объекты) --------------------
model = YOLO("yolov8n.pt")

# -------------------- FACE RECOGNITION --------------------
# -------------------- FACE RECOGNITION --------------------
recognizer = cv2.face.LBPHFaceRecognizer_create()
detector = cv2.CascadeClassifier(
    cv2.data.haarcascades + "haarcascade_frontalface_default.xml"
)

labels = {0: "Gulsezim"}
x_train = []
y_labels = []

# Load specific images for Gulsezim
for img_file in ["gul1.jpg", "gul2.jpg"]:
    path = os.path.join("faces", img_file)
    img = cv2.imread(path, cv2.IMREAD_GRAYSCALE)
    if img is not None:
        faces = detector.detectMultiScale(img, 1.3, 5)
        for (x, y, w, h) in faces:
            roi = img[y:y+h, x:x+w]
            x_train.append(roi)
            y_labels.append(0)  # 0 for Gulsezim

if len(x_train) > 0:
    recognizer.train(x_train, np.array(y_labels))
    print(f"Trained on {len(x_train)} face samples for Gulsezim")
else:
    print("No faces found in training images!")

# -------------------- CAMERA --------------------
cap = cv2.VideoCapture(0)

print("📸 Vision + Face запущен (ESC для выхода)")

while True:
    ret, frame = cap.read()
    if not ret:
        break

    # ---------- OBJECT DETECTION ----------
    results = model(frame)

    for result in results:
        for box in result.boxes:
            x1, y1, x2, y2 = map(int, box.xyxy[0])
            conf = float(box.conf[0])
            cls = int(box.cls[0])
            label = model.names[cls]

            cv2.rectangle(frame, (x1, y1), (x2, y2), (0, 255, 0), 2)
            cv2.putText(frame, f"{int(conf*100)}% {label}",
                        (x1, y1 - 10),
                        cv2.FONT_HERSHEY_SIMPLEX,
                        0.7, (0, 255, 0), 2)

    # ---------- FACE RECOGNITION ----------
    gray = cv2.cvtColor(frame, cv2.COLOR_BGR2GRAY)
    faces = detector.detectMultiScale(gray, 1.3, 5)

    print(f"Detected {len(faces)} faces")  # Debug print

    for (x, y, w, h) in faces:
        roi = gray[y:y+h, x:x+w]

        id_, conf = recognizer.predict(roi)

        name = "Unknown"
        confidence_text = ""
        if conf < 80:  # Lower threshold for match
            name = labels.get(id_, "Unknown")
            confidence_pct = max(0, int(100 - conf))
            confidence_text = f"{confidence_pct}% "

        # Emotion detection
        face_roi = frame[y:y+h, x:x+w]
        emotion = get_emotion(face_roi)

        # 🟦 СИНЯЯ рамка для лица
        cv2.rectangle(frame, (x, y), (x+w, y+h), (255, 0, 0), 2)
        cv2.putText(frame, f"{confidence_text}{name} - {emotion}", (x, y - 10),
                    cv2.FONT_HERSHEY_SIMPLEX,
                    0.9, (255, 0, 0), 2)

    cv2.imshow("Jarvis Vision", frame)

    if cv2.waitKey(1) & 0xFF == 27:
        break

cap.release()
cv2.destroyAllWindows()
print("🛑 Остановлено")