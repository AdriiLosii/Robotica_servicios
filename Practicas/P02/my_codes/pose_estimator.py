#!/usr/bin/env python
# encoding: utf-8

import cv2 as cv
import mediapipe as mp

# Constantes
mp_pose = mp.solutions.pose

# Índices de puntos clave relevantes en la malla para torso, cuello y brazos
TORSO = [11, 12, 23, 24]  # Hombros y caderas
LEFT_ARM = [11, 13, 15]   # Hombro, codo y muñeca izquierdo
RIGHT_ARM = [12, 14, 16]  # Hombro, codo y muñeca derecho

# Detectar los puntos clave de la malla facial (landmarks)
def landmarks_detection(img, results):
    height, width = img.shape[:2]
    # Calcula las coordenadas de cada punto de la malla
    mesh_coord = [(int(point.x * width), int(point.y * height)) for point in results.pose_landmarks.landmark]
    return mesh_coord

# Función para determinar si el alumno está concentrado
def is_focused(frame, pose, debug):
    # Convertir la imagen a RGB para procesar con MediaPipe
    frame_rgb = cv.cvtColor(frame, cv.COLOR_BGR2RGB)
    results = pose.process(frame_rgb)
    frame = cv.cvtColor(frame_rgb, cv.COLOR_RGB2BGR)

    # Si se detectan puntos clave (landmarks)
    if results.pose_landmarks:
        # Convertir los landmarks a una lista de coordenadas
        mesh_coords = landmarks_detection(frame, results)

        if debug:
            # Dibujar landmarks para torso
            [cv.circle(frame, mesh_coords[p], 5, (0, 255, 0), -1) for p in TORSO]

            # Dibujar el torso
            cv.line(frame, mesh_coords[TORSO[0]], mesh_coords[TORSO[1]], (0, 255, 0), 2)  # Hombros
            cv.line(frame, mesh_coords[TORSO[2]], mesh_coords[TORSO[3]], (0, 255, 0), 2)  # Caderas
            cv.line(frame, mesh_coords[TORSO[0]], mesh_coords[TORSO[2]], (0, 255, 0), 2)  # Hombro izquierdo a cadera izquierda
            cv.line(frame, mesh_coords[TORSO[1]], mesh_coords[TORSO[3]], (0, 255, 0), 2)  # Hombro derecho a cadera derecha

            # Dibujar el brazo izquierdo
            [cv.line(frame, mesh_coords[LEFT_ARM[i]], mesh_coords[LEFT_ARM[i + 1]], (255, 0, 0), 2) for i in range(len(LEFT_ARM) - 1)]

            # Dibujar el brazo derecho
            [cv.line(frame, mesh_coords[RIGHT_ARM[i]], mesh_coords[RIGHT_ARM[i + 1]], (0, 0, 255), 2) for i in range(len(RIGHT_ARM) - 1)]

        # Obtener las posiciones de los hombros y muñecas
        left_shoulder_y = mesh_coords[11][1]
        right_shoulder_y = mesh_coords[12][1]
        left_wrist_y = mesh_coords[15][1]
        right_wrist_y = mesh_coords[16][1]

        # Determinar la altura promedio de los hombros
        shoulder_height = (left_shoulder_y + right_shoulder_y) / 2

        # Comprobar si ambos brazos están por encima de la altura de los hombros
        if shoulder_height < left_wrist_y and shoulder_height < right_wrist_y:  # En este caso las medidas van al revés por tratarse de una imagen -> posición (0,0) arriba a la izquierda
            return True  # El alumno está concentrado
        else:
            return False  # El alumno no está concentrado


# Main:
if __name__ == "__main__":
    # Inicializar la cámara
    camera = cv.VideoCapture(0)
    debug = True    # Variable de depuración para activar/desactivar el modo debug

    # Bucle principal de procesamiento de video
    with mp_pose.Pose(static_image_mode=False, min_detection_confidence=0.5, min_tracking_confidence=0.5) as pose:
        while camera.isOpened():
            success, frame = camera.read()
            if not success:
                break

            # Determinar si el alumno está concentrado
            concentrado = is_focused(frame, pose, debug)

            # Visualización:
            # Crear efecto espejo
            frame = cv.flip(frame, 1)
            # Introducir el estado en la imagen
            cv.putText(frame, "Estado: Concentrado" if concentrado else "Estado: No Concentrado", (50, 50), cv.FONT_HERSHEY_SIMPLEX, 1, (0, 255, 0) if concentrado else (0, 0, 255), 2)
            # Mostrar la imagen
            cv.imshow("Estimacion de la pose", frame)

            # Termina el bucle si se presiona 'q'
            if cv.waitKey(30) & 0xFF == ord('q'):
                break

    # Liberar recursos    
    cv.destroyAllWindows()
    camera.release()