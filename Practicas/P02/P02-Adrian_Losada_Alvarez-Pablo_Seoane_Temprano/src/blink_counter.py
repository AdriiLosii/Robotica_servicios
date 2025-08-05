#!/usr/bin/env python
# encoding: utf-8

import cv2 as cv
import mediapipe as mp
import numpy as np
import time

# Constantes
mp_face_mesh = mp.solutions.face_mesh
LEFT_EYE = [362, 382, 381, 380, 374, 373, 390, 249, 263, 466, 388, 387, 386, 385, 384, 398]
RIGHT_EYE = [33, 7, 163, 144, 145, 153, 154, 155, 133, 173, 157, 158, 159, 160, 161, 246]
LEFT_EYE_TOP_BOTTOM = [386, 374]
RIGHT_EYE_TOP_BOTTOM = [159, 145]

# Variables para contar el número de parpadeos y gestionar el estado de los ojos
blink_counter = 0
eyes_closed = False
sleeping = False
eyes_closed_start_time = None  # Tiempo en que los ojos se cierran

# Detectar los puntos clave de la malla facial (landmarks)
def landmarks_detection(img, results):
    height, width = img.shape[:2]
    mesh_coord = [(int(point.x * width), int(point.y * height)) for point in results.multi_face_landmarks[0].landmark]
    return mesh_coord

# Calcular la apertura del ojo
def eye_openness(mesh_coords, top_bottom_points):
    top_point = mesh_coords[top_bottom_points[0]]
    bottom_point = mesh_coords[top_bottom_points[1]]
    openness = np.linalg.norm(np.array(top_point) - np.array(bottom_point))
    return openness

# Obtiene la distancia de referencia para normalizar las distancias de los ojos
def get_face_reference_distance(mesh_coords):
    left_eye_center = np.mean([mesh_coords[p] for p in LEFT_EYE], axis=0)
    right_eye_center = np.mean([mesh_coords[p] for p in RIGHT_EYE], axis=0)
    reference_distance = np.linalg.norm(right_eye_center - left_eye_center)
    return reference_distance

# Detecta si se ha producido un parpadeo
def get_blink(opennes_ratio):
    if opennes_ratio is None:
        print("No detectado")
        return False
    else:
        return opennes_ratio < 0.1

# Detecta el número de parpadeos y si está durmiendo
def detect_blink_and_sleep(frame, face_mesh, debug):
    global blink_counter
    global eyes_closed
    global sleeping
    global eyes_closed_start_time

    # Convertir la imagen a RGB para procesar con MediaPipe
    frame_rgb = cv.cvtColor(frame, cv.COLOR_BGR2RGB)
    results = face_mesh.process(frame_rgb)
    frame = cv.cvtColor(frame_rgb, cv.COLOR_RGB2BGR)

    if results.multi_face_landmarks:
        mesh_coords = landmarks_detection(frame, results)

        # Debug visual
        if debug:
            # Dibujar landmarks
            [cv.circle(frame, mesh_coords[p], 2, (0, 0, 255), -1) for p in RIGHT_EYE]
            [cv.circle(frame, mesh_coords[p], 2, (0, 0, 255), -1) for p in LEFT_EYE]

        # Obtener la apertura de los ojos
        left_openness = eye_openness(mesh_coords, LEFT_EYE_TOP_BOTTOM)
        right_openness = eye_openness(mesh_coords, RIGHT_EYE_TOP_BOTTOM)

        # Obtener la distancia de referencia para normalizar
        reference_distance = get_face_reference_distance(mesh_coords)

        # Calcular promedio normalizado
        if reference_distance > 0:
            openness_ratio = (left_openness + right_openness) / (2 * reference_distance)

        # Contar parpadeos y comprobar si está durmiendo
        if get_blink(openness_ratio) and not eyes_closed:
            blink_counter += 1
            eyes_closed = True
            eyes_closed_start_time = time.time()  # Registrar el momento de cierre de ojos
        elif not get_blink(openness_ratio) and eyes_closed:
            eyes_closed = False
            sleeping = False  # Reset sleeping cuando se abren los ojos
            eyes_closed_start_time = None

        # Comprobar si han pasado 5 segundos con los ojos cerrados
        if eyes_closed and eyes_closed_start_time is not None:
            if time.time() - eyes_closed_start_time >= 15:
                sleeping = True

        return blink_counter, sleeping


# Main:
if __name__ == "__main__":
    # Inicializa la cámara
    camera = cv.VideoCapture(0)
    debug = False   # Variable de depuración para activar/desactivar el modo debug

    with mp_face_mesh.FaceMesh(max_num_faces=1, refine_landmarks=True, min_detection_confidence=0.5) as face_mesh:
        while camera.isOpened():
            success, frame = camera.read()
            if not success:
                break

            blink_counter, sleeping = detect_blink_and_sleep(frame, face_mesh, debug)

            # Visualización:
            # Crear efecto espejo
            frame = cv.flip(frame, 1)
            # Introducir el texto en la imagen
            cv.putText(frame, f'Parpadeos: {blink_counter}', (50, 50), cv.FONT_HERSHEY_SIMPLEX, 1, (255, 0, 0), 2)
            cv.putText(frame, f'Durmiendo: {sleeping}', (50, 100), cv.FONT_HERSHEY_SIMPLEX, 1, (0, 0, 255) if sleeping else (0, 255, 0), 2)
            # Mostrar la imagen
            cv.imshow("Contador de parpadeos y detector de sueño", frame)

            # Termina el bucle si se presiona 'q'
            if cv.waitKey(30) & 0xFF == ord('q'):
                break

    # Liberar recursos    
    cv.destroyAllWindows()
    camera.release()