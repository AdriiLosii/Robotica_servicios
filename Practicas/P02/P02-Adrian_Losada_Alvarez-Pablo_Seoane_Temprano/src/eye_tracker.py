#!/usr/bin/env python
# encoding: utf-8

import cv2 as cv
import mediapipe as mp
import numpy as np

# Constantes
map_face_mesh = mp.solutions.face_mesh
# Índices de puntos en la malla facial de MediaPipe para los ojos izquierdo y derecho
LEFT_EYE = [362, 382, 381, 380, 374, 373, 390, 249, 263, 466, 388, 387, 386, 385, 384, 398]
RIGHT_EYE = [33, 7, 163, 144, 145, 153, 154, 155, 133, 173, 157, 158, 159, 160, 161, 246]
# Puntos del párpado superior e inferior para ayudar a detectar la apertura del ojo
LEFT_EYE_TOP_BOTTOM = [386, 374]
RIGHT_EYE_TOP_BOTTOM = [159, 145]

# Detectar los puntos clave de la malla facial (landmarks)
def landmarks_detection(img, results):
    height, width = img.shape[:2]
    # Calcula las coordenadas de cada punto de la malla
    mesh_coord = [(int(point.x * width), int(point.y * height)) for point in results.multi_face_landmarks[0].landmark]
    return mesh_coord

# Extraer las regiones de los ojos
def eyes_extractor(img, right_eye_coords, left_eye_coords):
    gray = cv.cvtColor(img, cv.COLOR_BGR2GRAY)
    mask = np.zeros(gray.shape, dtype=np.uint8)
    # Dibuja la máscara en las áreas de los ojos
    cv.fillPoly(mask, [np.array(right_eye_coords, dtype=np.int32)], 255)
    cv.fillPoly(mask, [np.array(left_eye_coords, dtype=np.int32)], 255)
    # Aplica la máscara a la imagen en escala de grises
    eyes = cv.bitwise_and(gray, gray, mask=mask)
    
    # Encuentra las coordenadas mínimas y máximas para recortar la región del ojo derecho
    r_max_x = max(right_eye_coords, key=lambda item: item[0])[0]
    r_min_x = min(right_eye_coords, key=lambda item: item[0])[0]
    r_max_y = max(right_eye_coords, key=lambda item: item[1])[1]
    r_min_y = min(right_eye_coords, key=lambda item: item[1])[1]
    
    # Encuentra las coordenadas mínimas y máximas para recortar la región del ojo izquierdo
    l_max_x = max(left_eye_coords, key=lambda item: item[0])[0]
    l_min_x = min(left_eye_coords, key=lambda item: item[0])[0]
    l_max_y = max(left_eye_coords, key=lambda item: item[1])[1]
    l_min_y = min(left_eye_coords, key=lambda item: item[1])[1]
    
    # Recorta las regiones de ambos ojos en la imagen
    cropped_right = eyes[r_min_y: r_max_y, r_min_x: r_max_x]
    cropped_left = eyes[l_min_y: l_max_y, l_min_x: l_max_x]
    return cropped_right, cropped_left

# Calcula la distancia entre los ojos para usarla como referencia de tamaño
def get_face_reference_distance(mesh_coords):
    left_eye_center = np.mean([mesh_coords[p] for p in LEFT_EYE], axis=0)
    right_eye_center = np.mean([mesh_coords[p] for p in RIGHT_EYE], axis=0)
    reference_distance = np.linalg.norm(right_eye_center - left_eye_center)
    return reference_distance

# Calcular la relación de visibilidad de la esclerótica (parte blanca del ojo)
def sclera_visibility_ratio(cropped_eye):
    blurred_eye = cv.GaussianBlur(cropped_eye, (5, 5), 0)
    _, threshold_eye = cv.threshold(blurred_eye, 30, 255, cv.THRESH_BINARY_INV)
    
    # Divide el ojo en regiones izquierda y derecha
    left_sclera = np.sum(threshold_eye[:, :threshold_eye.shape[1] // 2] == 255)
    right_sclera = np.sum(threshold_eye[:, threshold_eye.shape[1] // 2:] == 255)
    
    # Evitar división por cero si no se detecta esclerótica
    total_sclera = left_sclera + right_sclera
    if total_sclera == 0:
        return None

    # Calcula la proporción de visibilidad horizontal
    horizontal_ratio = left_sclera / (left_sclera + right_sclera) if (left_sclera + right_sclera) > 0 else None
    return horizontal_ratio

# Calcular la apertura del ojo usando la distancia entre los puntos del párpado superior e inferior
def eye_openness(mesh_coords, top_bottom_points):
    top_point = mesh_coords[top_bottom_points[0]]
    bottom_point = mesh_coords[top_bottom_points[1]]
    # Calcula la distancia entre los puntos superior e inferior del ojo
    openness = np.linalg.norm(np.array(top_point) - np.array(bottom_point))
    return openness

# Determinar la dirección de la mirada en función de las proporciones de esclerótica visible
def get_gaze_direction(frame, face_mesh, debug):
        # Convertir la imagen a RGB para procesar con MediaPipe
        frame_rgb = cv.cvtColor(frame, cv.COLOR_BGR2RGB)
        results = face_mesh.process(frame_rgb)
        frame = cv.cvtColor(frame_rgb, cv.COLOR_RGB2BGR)

        # Si se detectan puntos del mesh facial
        if results.multi_face_landmarks:
            mesh_coords = landmarks_detection(frame, results)

            # Debug visual
            if debug:
                # Dibujar landmarks
                [cv.circle(frame, mesh_coords[p], 2, (0, 0, 255), -1) for p in RIGHT_EYE]
                [cv.circle(frame, mesh_coords[p], 2, (0, 0, 255), -1) for p in LEFT_EYE]

            # Identificar los ojos
            r_eye_coords = [mesh_coords[p] for p in RIGHT_EYE]
            l_eye_coords = [mesh_coords[p] for p in LEFT_EYE]
            crop_r_eye, crop_l_eye = eyes_extractor(frame, r_eye_coords, l_eye_coords)

            # Obtener la distancia de referencia para normalizar
            reference_distance = get_face_reference_distance(mesh_coords)

            # Calcular la relación de visibilidad de la esclerótica para ambos ojos
            right_sclera = sclera_visibility_ratio(crop_r_eye)
            left_sclera = sclera_visibility_ratio(crop_l_eye)

            # Verificar si ambos valores de esclerótica son válidos
            if right_sclera is not None and left_sclera is not None:
                sclera_ratio = (right_sclera + left_sclera) / 2
            elif right_sclera is not None:
                sclera_ratio = right_sclera
            elif left_sclera is not None:
                sclera_ratio = left_sclera
            else:
                sclera_ratio = 0.5  # Valor predeterminado si ninguno de los ojos es visible

            # Calcular la apertura del ojo izquierdo y derecho
            left_openness = eye_openness(mesh_coords, LEFT_EYE_TOP_BOTTOM)
            right_openness = eye_openness(mesh_coords, RIGHT_EYE_TOP_BOTTOM)
            
            if reference_distance > 0:
                # Calcular la apertura promedio de ambos ojos
                openness_ratio = (left_openness/reference_distance + right_openness/reference_distance) / (2)

            if openness_ratio > 0.15:
                direction = "Arriba"
            elif openness_ratio < 0.1:
                direction = "Abajo"
            else:
                if sclera_ratio < 0.4:
                    direction = "Izquierda"
                elif sclera_ratio > 0.7:
                    direction = "Derecha"
                else:
                    direction = "Centro"
            return direction


# Main:
if __name__ == "__main__":
    # Inicializa la cámara
    camera = cv.VideoCapture(0)
    debug = False  # Variable de depuración para activar/desactivar el modo debug

    # Procesamiento con MediaPipe FaceMesh
    with map_face_mesh.FaceMesh(min_detection_confidence=0.5, min_tracking_confidence=0.5) as face_mesh:
        while camera.isOpened():
            success, frame = camera.read()
            if not success:
                break

            # Obtiene la dirección de la mirada
            gaze_direction = get_gaze_direction(frame, face_mesh, debug)

            # Visualización:
            # Crear efecto espejo
            frame = cv.flip(frame, 1)
            # Mostrar la dirección de la mirada en el frame
            cv.putText(frame, f"Mirada: {gaze_direction}", (50, 50), cv.FONT_HERSHEY_SIMPLEX, 1, (0, 255, 0) if "Centro" in gaze_direction else (0, 0, 255), 2)
            # Mostrar la imagen
            cv.imshow("Direccion de mirada", frame)

            # Termina el bucle si se presiona 'q'
            if cv.waitKey(1) & 0xFF == ord('q'):
                break

    # Liberar recursos    
    cv.destroyAllWindows()
    camera.release()