from sklearn.neighbors import KNeighborsClassifier
import cv2
import pickle
import numpy as np
import os
import csv
import time
from datetime import datetime

# Optional: Voice output
# from win32com.client import Dispatch
# def speak(text):
#     speaker = Dispatch("SAPI.SpVoice")
#     speaker.Speak(text)

# Load face detection model
face_cascade = cv2.CascadeClassifier('data/haarcascade_frontalface_default.xml')

# Load trained face data
with open('data/names.pkl', 'rb') as f:
    LABELS = pickle.load(f)
with open('data/faces_data.pkl', 'rb') as f:
    FACES = pickle.load(f)

# Train KNN model
knn = KNeighborsClassifier(n_neighbors=5)
knn.fit(FACES, LABELS)

# Load background
imgBackground = cv2.imread("background.png")

# Start webcam
video = cv2.VideoCapture(0)

# Attendance headers
COL_NAMES = ['NAME', 'TIME']

# Get today's date
today_date = datetime.now().strftime("%d-%m-%Y")
attendance_file = f"Attendance/Attendance_{today_date}.csv"

# Track marked names to avoid duplicates
marked_names = set()

# Create file if it doesn't exist
if not os.path.exists(attendance_file):
    with open(attendance_file, 'w', newline='') as f:
        writer = csv.writer(f)
        writer.writerow(COL_NAMES)

while True:
    ret, frame = video.read()
    gray = cv2.cvtColor(frame, cv2.COLOR_BGR2GRAY)
    faces = face_cascade.detectMultiScale(gray, 1.3, 5)

    for (x, y, w, h) in faces:
        face_img = frame[y:y+h, x:x+w]
        resized_face = cv2.resize(face_img, (50, 50)).flatten().reshape(1, -1)

        name = knn.predict(resized_face)[0]
        timestamp = datetime.now().strftime("%H:%M:%S")

        # Draw face box and name
        cv2.rectangle(frame, (x, y), (x + w, y + h), (50, 50, 255), 2)
        cv2.rectangle(frame, (x, y - 40), (x + w, y), (50, 50, 255), -1)
        cv2.putText(frame, name, (x, y - 10), cv2.FONT_HERSHEY_COMPLEX, 1, (255, 255, 255), 1)

        # Mark attendance once per person per day
        if name not in marked_names:
            with open(attendance_file, 'a', newline='') as f:
                writer = csv.writer(f)
                writer.writerow([name, timestamp])
            marked_names.add(name)
            # speak("Attendance Taken")  # Optional

    # Display video in background template
    imgBackground[162:162 + 480, 55:55 + 640] = frame
    cv2.imshow("Attendance System", imgBackground)

    key = cv2.waitKey(1)
    if key == ord('q'):
        break

video.release()
cv2.destroyAllWindows()
