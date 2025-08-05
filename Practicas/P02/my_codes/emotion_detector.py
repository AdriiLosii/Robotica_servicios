#!/usr/bin/env python
# encoding: utf-8

import cv2 as cv
import mediapipe as mp
import numpy as np

# Constants
map_face_mesh = mp.solutions.face_mesh
# Official face landmarks
FACE_OVAL = [10, 338, 297, 332, 284, 251, 389, 356, 454, 323, 361, 288, 397, 365, 379, 378, 400, 377, 152, 148, 176, 149, 150, 136, 172, 58, 132, 93, 234, 127, 162, 21, 54, 103, 67, 109]
LIPS = [61, 146, 91, 181, 84, 17, 314, 405, 321, 375, 291, 308, 324, 318, 402, 317, 14, 87, 178, 88, 95]
LEFT_EYE = [362, 382, 381, 380, 374, 373, 390, 249, 263, 466, 388, 387, 386, 385, 384, 398]
RIGHT_EYE = [33, 7, 163, 144, 145, 153, 154, 155, 133, 173, 157, 158, 159, 160, 161, 246]
LEFT_EYEBROW = [336, 296, 334, 293, 300, 276, 283, 282, 295, 285]
RIGHT_EYEBROW = [70, 63, 105, 66, 107, 55, 65, 52, 53, 46]


# Landmarks detection
def landmarks_detection(img, results, draw=False):
    _height, _width = img.shape[:2]
    mesh_coord = [(int(point.x * _width), int(point.y * _height)) for point in results.multi_face_landmarks[0].landmark]
    if draw:
        [cv.circle(img, p, 2, (0, 255, 0), -1) for p in mesh_coord]
    return mesh_coord

# Function to calculate the face oval perimeter or size
def calculate_face_oval_size(mesh_coords):
    points = [mesh_coords[i] for i in FACE_OVAL]
    distances = [np.linalg.norm(np.array(points[i]) - np.array(points[i - 1])) for i in range(1, len(points))]
    return sum(distances)

# Function to calculate eyebrow height relative to eyes
def calculate_eyebrow_height(mesh_coords):
    left_eye_top = mesh_coords[374]
    left_eyebrow_top = mesh_coords[285]
    left_eyebrow_height = np.linalg.norm(np.array(left_eye_top) - np.array(left_eyebrow_top))

    right_eye_top = mesh_coords[145]
    right_eyebrow_top = mesh_coords[46]
    right_eyebrow_height = np.linalg.norm(np.array(right_eye_top) - np.array(right_eyebrow_top))

    return (left_eyebrow_height + right_eyebrow_height) / 2

# Function to calculate the height of the eyes
def calculate_eye_height(mesh_coords):
    left_eye_top = mesh_coords[386]
    left_eye_bottom = mesh_coords[374]
    left_eye_height = np.linalg.norm(np.array(left_eye_top) - np.array(left_eye_bottom))

    right_eye_top = mesh_coords[159]
    right_eye_bottom = mesh_coords[145]
    right_eye_height = np.linalg.norm(np.array(right_eye_top) - np.array(right_eye_bottom))

    return (left_eye_height + right_eye_height) / 2

# Function to calculate the distance between eyebrows and eyes
def calculate_eyebrow_eye_height(mesh_coords):
    left_eye_top = mesh_coords[386]
    left_eyebrow_bottom = mesh_coords[285]
    left_eyebrow_eye_height = np.linalg.norm(np.array(left_eye_top) - np.array(left_eyebrow_bottom))

    right_eye_top = mesh_coords[159]
    right_eyebrow_bottom = mesh_coords[46]
    right_eyebrow_eye_height = np.linalg.norm(np.array(right_eye_top) - np.array(right_eyebrow_bottom))

    return (left_eyebrow_eye_height + right_eyebrow_eye_height) / 2

# Function to detect emotion based on normalized distances
def detect_emotion(frame, face_mesh, debug):
    # Process frame
    frame_rgb = cv.cvtColor(frame, cv.COLOR_BGR2RGB)
    results = face_mesh.process(frame_rgb)
    frame = cv.cvtColor(frame_rgb, cv.COLOR_RGB2BGR)

    if results.multi_face_landmarks:
        mesh_coords = landmarks_detection(frame, results, draw=False)

        # Debug visual
        if debug:
            # Dibujar los mesh faciales
            [cv.circle(frame, mesh_coords[p], 1, (0,255,0) , -1, cv.LINE_AA) for p in LIPS]
            [cv.circle(frame, mesh_coords[p], 1, (255,0,0) ,- 1, cv.LINE_AA) for p in RIGHT_EYE]
            [cv.circle(frame, mesh_coords[p], 1, (255,0,0) , -1, cv.LINE_AA) for p in LEFT_EYE]
            [cv.circle(frame, mesh_coords[p], 1, (0,0,0) , -1, cv.LINE_AA) for p in RIGHT_EYEBROW]
            [cv.circle(frame, mesh_coords[p], 1, (0,0,0) , -1, cv.LINE_AA) for p in LEFT_EYEBROW]
            [cv.circle(frame ,mesh_coords[p], 1, (0,0,255) , -1, cv.LINE_AA) for p in FACE_OVAL]

        # Calculate facial feature distances
        left_lip = mesh_coords[61]
        right_lip = mesh_coords[291]
        upper_lip = mesh_coords[13]
        lower_lip = mesh_coords[14]
        mouth_width = np.linalg.norm(np.array(left_lip) - np.array(right_lip))
        mouth_height = np.linalg.norm(np.array(upper_lip) - np.array(lower_lip))

        left_eyebrow_inner = mesh_coords[336]
        right_eyebrow_inner = mesh_coords[70]
        eyebrow_distance = np.linalg.norm(np.array(left_eyebrow_inner) - np.array(right_eyebrow_inner))

        eyebrow_height = calculate_eyebrow_height(mesh_coords)
        eye_height = calculate_eye_height(mesh_coords)
        eyebrow_eye_height = calculate_eyebrow_eye_height(mesh_coords)

        # Calculate face oval size (used as reference)
        oval_size = calculate_face_oval_size(mesh_coords)

        # Normalize distances by oval size
        mouth_width_normalized = mouth_width / oval_size
        mouth_height_normalized = mouth_height / oval_size
        eyebrow_distance_normalized = eyebrow_distance / oval_size
        eyebrow_height_normalized = eyebrow_height / oval_size
        eye_height_normalized = eye_height / oval_size
        eyebrow_eye_height_normalized = eyebrow_eye_height / oval_size

        # Emotion detection using normalized distances
        if mouth_height_normalized > 0.007 and mouth_width_normalized > 0.11:  # Happy = Slightly open mouth + Wider mouth
            return "Contento"
        elif eyebrow_distance_normalized < 0.14 and eyebrow_eye_height_normalized < 0.044:  # Angry = Closer eyebrows + eyebrows closer to eyes
            return "Enfadado"
        elif mouth_height_normalized < 0.005 and eyebrow_height_normalized > 0.06:  # Sad = Small mouth + raised eyebrows
            return "Triste"
        else:
            return "Neutral"    # Neutral = None of the above


# Main:
if __name__ == "__main__":
    # Camera setup
    camera = cv.VideoCapture(0)
    debug = False   # Variable de depuración para activar/desactivar el modo debug

    with map_face_mesh.FaceMesh(min_detection_confidence=0.5, min_tracking_confidence=0.5) as face_mesh:
        while camera.isOpened():
            success, frame = camera.read()
            if not success:
                break

            # Detectar la emocion basandose en distancias normalizadas
            emotion = detect_emotion(frame, face_mesh, debug)

            # Visualización:
            # Crear efecto espejo
            frame = cv.flip(frame, 1)
            # Mostrar la emoción en el frame
            cv.putText(frame, f"Emocion: {emotion}", (50, 50), cv.FONT_HERSHEY_SIMPLEX, 1, (255, 0, 0), 2, cv.LINE_AA)
            # Mostrar la imagen
            cv.imshow("Detector de emocion", frame)

            # Termina el bucle si se presiona 'q'
            if cv.waitKey(1) & 0xFF == ord('q'):
                break

    # Liberar recursos    
    cv.destroyAllWindows()
    camera.release()