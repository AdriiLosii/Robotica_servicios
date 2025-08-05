import cv2 as cv
import mediapipe as mp
from head_tilt_detector import detect_orientation
from emotion_detector import detect_emotion
from eye_tracker import get_gaze_direction
from blink_counter import detect_blink_and_sleep
from pose_estimator import is_focused
import pyaudio
from noise_detector import calculate_decibel
import time
import pyttsx3
import threading
import random

# Constantes de control
debug = False
# Por defecto yo dejo el uso del micrófono en "false" ya que en el ordenador en el que realicé la práctica no me reconocía el micrófono, pero probé en otro y en principio funciona
use_mic = False

# Inicialización de constantes y detecciones
camera = cv.VideoCapture(0)
face_detection = mp.solutions.face_detection.FaceDetection(model_selection=0, min_detection_confidence=0.5)
face_mesh = mp.solutions.face_mesh.FaceMesh(min_detection_confidence=0.5, min_tracking_confidence=0.5)
pose = mp.solutions.pose.Pose(static_image_mode=False, min_detection_confidence=0.5, min_tracking_confidence=0.5)

# Variables de estados y puntuación
attention = False
start_attention_false_time = None
sleeping = False
blink_counter = 0
score_interval = 5  # Intervalo de tiempo en segundos para medir la atención
last_score_time = time.time()
attention_score = 0  # Se reinicia cada intervalo

if use_mic:
    # Inicializar PyAudio
    audio = pyaudio.PyAudio()

    # Parámetros de audio
    FORMAT = pyaudio.paInt16  # Formato de audio
    CHANNELS = 1               # Canal mono
    RATE = 44100               # Frecuencia de muestreo
    CHUNK = 1024               # Tamaño del buffer

    try:
        stream = audio.open(format=FORMAT, channels=CHANNELS, rate=RATE, input=True, frames_per_buffer=CHUNK)
    except OSError as e:
        print(f"Error al abrir el stream de audio: {e}")
        audio.terminate()
        use_mic = False

# Estados posibles: HABLA, PAUSA, REPRENDE, TERMINA, CHISTE, AMENAZA, MOLESTO 
estado_actual = "HABLA"
t_cambio_estado = time.time()
random_number = random.randint(0,1)

# Posibles respuestas del tutor
reprende_list = ["Ejem!", "Esto te aburre?", "Que, continuamos?", "Veo que no te interesa."]

# Inicializa el engine del audio
engine = pyttsx3.init()

# Lista para almacenar los hilos activos
threads = []
audio_lock = threading.Lock()

def cambiar_estado(nuevo_estado):
    global estado_actual, t_cambio_estado
    estado_actual = nuevo_estado
    t_cambio_estado = time.time()

# Función para hablar sin bloquear el flujo principal
def hablar_async(text):
    def speak():
        with audio_lock:
            engine.say(text)
            engine.runAndWait()
    t = threading.Thread(target=speak)
    threads.append(t)
    t.start()

# Gestor de diálogos según el estado y la atención detectada
def gestor_de_dialogo(emotion, sleeping, decibels=0.0):
    global estado_actual, t_cambio_estado
    if estado_actual == "HABLA":
        if not attention and (time.time() - t_cambio_estado) > 10:
            cambiar_estado("PAUSA")
            print("TUTOR VIRTUAL: Pausando... ¿Continuamos?")
            hablar_async("Pausando... Continuamos?")
        elif attention and emotion == "Neutral" and (time.time() - t_cambio_estado) > 15 and random.randint(0,1) == 0:
            cambiar_estado("CHISTE")
            print("TUTOR VIRTUAL: Contado chiste...")
            hablar_async("Contado chiste...")
        elif attention and emotion == "Neutral" and (time.time() - t_cambio_estado) > 15 and random.randint(0,1) == 1:
            cambiar_estado("AMENAZA")
            print("TUTOR VIRTUAL: Te voy a bajar un punto en la nota final...")
            hablar_async("Te voy a bajar un punto en la nota final...")
        elif decibels >= 75:
            cambiar_estado("MOLESTO")
            print("TUTOR VIRTUAL: Por favor, silencia tu micrófono")
            hablar_async("Por favor, silencia tu micrófono")

    elif estado_actual == "PAUSA":
        if attention:
            cambiar_estado("HABLA")
            print("TUTOR VIRTUAL: Como iba diciendo...")
            hablar_async("Como iba diciendo...")
            print("TUTOR VIRTUAL: Blah, blah, blah...")
            hablar_async("Blah, blah, blah...")
        elif not attention and (time.time() - t_cambio_estado) > 10:
            cambiar_estado("REPRENDE")
            mensaje = reprende_list[random.randint(0, len(reprende_list) - 1)]
            print(f"TUTOR VIRTUAL: {mensaje}")
            hablar_async(mensaje)

    elif estado_actual == "REPRENDE":
        if attention:
            cambiar_estado("HABLA")
            print("TUTOR VIRTUAL: Como iba diciendo...")
            hablar_async("Como iba diciendo...")
            print("TUTOR VIRTUAL: Blah, blah, blah...")
            hablar_async("Blah, blah, blah...")
        elif ((not attention or decibels >= 75) and (time.time() - t_cambio_estado)) > 10 or sleeping :
            cambiar_estado("TERMINA")
            print("TUTOR VIRTUAL: Pues lo dejamos aquí, ya continuaremos en otro momento")
            hablar_async("Pues lo dejamos aquí, ya continuaremos en otro momento")

    elif estado_actual == "TERMINA":
        for t in threads:
            t.join()
        # Liberar los recursos
        cv.destroyAllWindows()
        camera.release()
        if use_mic:
            stream.stop_stream()
            stream.close()
            audio.terminate()
        exit()

    elif estado_actual == "CHISTE":
        if emotion == "Contento":
            cambiar_estado("HABLA")
            print("TUTOR VIRTUAL: Veo que te ha hecho gracia, continuamos.")
            hablar_async("Veo que te ha hecho gracia, continuamos")
            print("TUTOR VIRTUAL: Blah, blah, blah...")
            hablar_async("Blah, blah, blah...")
        elif emotion == "Neutral" and (time.time() - t_cambio_estado) > 10:
            cambiar_estado("REPRENDE")
            print("TUTOR VIRTUAL: Veo que no te interesa lo que digo")
            hablar_async("Veo que no te interesa lo que digo")

    elif estado_actual == "AMENAZA":
        if emotion == "Enfadado" or emotion == "Triste":
            cambiar_estado("HABLA")
            print("TUTOR VIRTUAL: Era broma")
            hablar_async("Era broma")
            print("TUTOR VIRTUAL: Blah, blah, blah...")
            hablar_async("Blah, blah, blah...")
        elif emotion == "Neutral" and (time.time() - t_cambio_estado) > 10:
            cambiar_estado("REPRENDE")
            print("TUTOR VIRTUAL: Veo que no te interesa lo que digo")
            hablar_async("Veo que no te interesa lo que digo")

    elif estado_actual == "MOLESTO":
        if decibels < 75:
            cambiar_estado("HABLA")
            print("TUTOR VIRTUAL: Gracias.")
            hablar_async("Gracias.")
            print("TUTOR VIRTUAL: Blah, blah, blah...")
            hablar_async("Blah, blah, blah...")
        elif decibels >= 75 and (time.time() - t_cambio_estado) > 10:
            cambiar_estado("REPRENDE")
            print("TUTOR VIRTUAL: Me estás oyendo?")
            hablar_async("Me estas oyendo?")
            
            

# Función para evaluar y actualizar el attention_score cada intervalo de tiempo
def evaluar_atencion(orientation, gaze_direction, sleeping, focused, decibels = 0.0):
    puntuacion = 0  # Se reinicia en cada intervalo

    # Asignar puntuación a cada parámetro
    if orientation == "Centro":
        puntuacion += 1
    if gaze_direction == "Centro":
        puntuacion += 1
    if not sleeping:
        puntuacion += 1
    if focused:
        puntuacion += 1
    if use_mic:
        if decibels < 75:
            puntuacion += 1

    return puntuacion

# Bucle principal (Main)
while camera.isOpened():
    success, frame = camera.read()
    if not success:
        break

    # Llamar a todas las funciones de detección
    orientation = detect_orientation(frame, face_detection, debug=False)
    emotion = detect_emotion(frame, face_mesh, debug=False)
    gaze_direction = get_gaze_direction(frame, face_mesh, debug=False)
    blink_counter, sleeping = detect_blink_and_sleep(frame, face_mesh, debug=False)
    focused = is_focused(frame, pose, debug=False)
    if use_mic: decibels = calculate_decibel()

    # Determinación de atención basada en detección
    current_attention = (orientation == "Centro" and gaze_direction == "Centro" and not sleeping and focused)

    if current_attention:
        attention = True
        start_attention_false_time = None
    else:
        if start_attention_false_time is None:
            start_attention_false_time = time.time()
        elif time.time() - start_attention_false_time >= 0.5:
            attention = False

    # Evaluar y actualizar la atención cada score_interval segundos
    if time.time() - last_score_time >= score_interval:
        if use_mic:
            attention_score = evaluar_atencion(orientation, gaze_direction, sleeping, focused, decibels)
        else:
            attention_score = evaluar_atencion(orientation, gaze_direction, sleeping, focused)
        last_score_time = time.time()
        print(f"Score actualizado: {attention_score}")

    # Ejecutar el gestor de diálogos basado en la atención y el estado actual
    if use_mic:
        gestor_de_dialogo(emotion, sleeping, decibels)
    else:
        gestor_de_dialogo(emotion, sleeping)

    # Visualización del estado de atención y del estado actual
    frame = cv.flip(frame, 1)
    color = (0, 255, 0) if attention else (0, 0, 255)
    cv.rectangle(frame, (0, 0), (frame.shape[1], frame.shape[0]), color, 10)  # Dibuja el borde
    cv.putText(frame, f"Atendiendo: {attention}", (50, 50), cv.FONT_HERSHEY_SIMPLEX, 1, (0, 255, 0) if attention else (0, 0, 255), 2)
    cv.putText(frame, f"Estado: {estado_actual}", (50, 100), cv.FONT_HERSHEY_SIMPLEX, 1, (255, 255, 0), 2)
    if use_mic:
        cv.putText(frame, f"Score: {attention_score}/5", (50, 150), cv.FONT_HERSHEY_SIMPLEX, 1, (255, 0, 0), 2)
    else:
        cv.putText(frame, f"Score: {attention_score}/4", (50, 150), cv.FONT_HERSHEY_SIMPLEX, 1, (255, 0, 0), 2)
    cv.imshow("Webcam del alumno", frame)

    if cv.waitKey(30) & 0xFF == ord('q'):
        break

# Liberar los recursos
cv.destroyAllWindows()
camera.release()
if use_mic:
    stream.stop_stream()
    stream.close()
    audio.terminate()