#!/usr/bin/env python
# encoding: utf-8

import cv2 as cv
import mediapipe as mp

# Constants
mp_face_detection = mp.solutions.face_detection
NARIZ = mp_face_detection.FaceKeyPoint.NOSE_TIP
OJO1 = mp_face_detection.FaceKeyPoint.RIGHT_EYE
OJO2 = mp_face_detection.FaceKeyPoint.LEFT_EYE


# Determina la orientación de la cabeza
def detect_orientation(frame, face_detection, debug=False):
    # mediapipe usa el formato RGB, opencv el formato BGR!!
    frame_rgb = cv.cvtColor(frame, cv.COLOR_BGR2RGB)
    results = face_detection.process(frame_rgb)
    frame = cv.cvtColor(frame_rgb, cv.COLOR_RGB2BGR)

    if results.detections:
        for detection in results.detections:
            nose = mp_face_detection.get_key_point(detection, NARIZ)
            eye1 = mp_face_detection.get_key_point(detection, OJO1)
            eye2 = mp_face_detection.get_key_point(detection, OJO2)

            # Debug visual
            if debug:
                # process frame
                _height, _width = frame.shape[:2]
                # Mostrar puntos clave
                cv.circle(frame, (int(nose.x * _width), int(nose.y * _height)), 2, (255,0,0) , -1)
                cv.circle(frame, (int(eye1.x * _width), int(eye1.y * _height)), 2, (0,255,0) , -1)
                cv.circle(frame, (int(eye2.x * _width), int(eye2.y * _height)), 2, (0,0,255) , -1)

            orientation = None
            nose_eye_gap = (eye1.y + eye2.y)/2 - nose.y

            if (nose.x < eye1.x):
                orientation = "Derecha"
            elif (nose.x > eye2.x):
                orientation = "Izquierda"
            elif (nose_eye_gap >= -0.05):
                orientation = "Arriba"
            elif (nose_eye_gap <= -0.12):
                orientation = "Abajo"
            else:
                orientation = "Centro"

            return orientation


# Main:
if __name__ == "__main__":
    # Inicializa la cámara
    camera = cv.VideoCapture(0)
    debug = False   # Variable de depuración para activar/desactivar el modo debug

    with mp_face_detection.FaceDetection(model_selection=0, min_detection_confidence=0.5) as face_detection:
        while camera.isOpened():
            success, frame = camera.read()
            if not success:
                break

            # Obtenemos la orientación hacia donde está mirando el alumno
            orientation = detect_orientation(frame, face_detection, debug)

            # Visulización:
            # Crear efecto espejo
            frame = cv.flip(frame, 1)
            # Introducimos texto con la orientación
            cv.putText(frame, f"Rotacion: {orientation}", (50, 50), cv.FONT_HERSHEY_SIMPLEX, 1, (0, 255, 0) if "Centro" in orientation else (0, 0, 255), 2)
            # Mostrar la imagen
            cv.imshow("Rotacion de la cabeza", frame)

            # Termina el bucle si se presiona 'q'
            if cv.waitKey(30) & 0xFF == ord('q'):
                break
                
    # Liberar recursos    
    cv.destroyAllWindows()
    camera.release()