from transitions import Machine
import pickle
import random
import speech_recognition as sr
import gtts
from playsound import playsound


# Configuración de reconocimiento de voz
r = sr.Recognizer()
mic = sr.Microphone()

def obtener_entrada_por_voz():
    """
    Captura la entrada de voz del usuario y la convierte a texto.
    """
    try:
        with mic as source:
            r.adjust_for_ambient_noise(source)  # Ajuste para ruido de fondo
            audio = r.listen(source)  # Escuchar al usuario
        texto = r.recognize_google(audio, language='es-ES')
        print(f"Cliente: \"{texto}\"")
        return texto.strip()
    except sr.UnknownValueError:
        print("[INFO] No entendí lo que dijiste. Por favor, repite.")
        return ""
    except sr.RequestError as e:
        print(f"[ERROR] Error con el servicio de reconocimiento: {e}")
        return ""


# Clase que define los comportamientos de la FSM
class ClientInteractionFSM:
    def __init__(self, model, vectorizer):
        self.model = model  # Modelo de aprendizaje supervisado para clasificar texto
        self.vectorizer = vectorizer  # Vectorizador para transformar texto a vectores
        self.valoracion = None  # Almacena la valoración procesada
        self.opinion = None  # Almacena la respuesta del cliente

    # Métodos asociados a los estados
    def saludar(self):
        """
        Estado inicial: se saluda al cliente.
        """
        saludos = [
            "¡Hola!",
            "Bienvenido/a",
            "¡Hola! ¿Qué tal?", 
            "Muy buenas, ¿cómo estás?", 
            "Hola, ¿cómo te encuentras hoy?",
            "¡Bienvenido! Espero que estés teniendo un buen día.",
            "¡Qué gusto verte!"
        ]
        saludo = random.choice(saludos)
        print(f"Pepper: {saludo}")
        myobj = gtts.gTTS(text=saludo, lang="es-ES", slow=False)
        myobj.save("./voice_phrases/saludo.mp3")
        playsound("./voice_phrases/saludo.mp3")

        # Verificamos que el cliente no nos ignore
        respuesta = obtener_entrada_por_voz()
        if not respuesta:
            print("[INFO] El cliente no respondió. Terminando interacción.")
            return False
        else:
            return True

    def consultar_estadia(self):
        """
        Pregunta al cliente si planea irse hoy.
        """
        preguntas_estadia = [
            "¿Te vas hoy?",
            "¿Hoy es tu día de salida?",
            "¿Estás planificando marcharte hoy?"
        ]
        pregunta_estadia = random.choice(preguntas_estadia)
        print(f"Pepper: {pregunta_estadia}")
        myobj = gtts.gTTS(text=pregunta_estadia, lang="es-ES", slow=False)
        myobj.save("./voice_phrases/pregunta_estadia.mp3")
        playsound("./voice_phrases/pregunta_estadia.mp3")

        # Obtenemos la respuesta del cliente y verificamos si se va o no
        respuesta = obtener_entrada_por_voz()
        if respuesta[:2].lower() in ["si", "si.", "sí", "sí."]:
            return True
        else:
            return False

    def consultar_valoracion(self):
        """
        Pregunta al cliente por su valoración y clasifica la respuesta.
        """
        preguntas_valoracion = [
            "¿Cómo calificaría su experiencia?"
            "¿Cómo calificarías tu experiencia con nosotros?",
            "¿Qué opinas de tu estadía? ¿Cómo la valoras?",
            "Nos interesa tu opinión, ¿qué te ha parecido tu experiencia?",
            "¿Podrías darnos una valoración sobre tu estadía?"
        ]
        pregunta_valoracion = random.choice(preguntas_valoracion)
        print(f"Pepper: {pregunta_valoracion}")
        myobj = gtts.gTTS(text=pregunta_valoracion, lang="es-ES", slow=False)
        myobj.save("./voice_phrases/pregunta_valoracion.mp3")
        playsound("./voice_phrases/pregunta_valoracion.mp3")

        # Obtenemos la opinión del cliente y la procesamos
        self.opinion = obtener_entrada_por_voz()
        self.valoracion = self.procesar_valoracion()

        # Devolvemos la clasificación de la valoración y el número de palabras de esta.
        if self.valoracion == 0:
            return "negativa", len(self.opinion.split())
        else:
            return "positiva", len(self.opinion.split())

    def solicitar_confirmacion(self):
        """
        Vuelve a preguntar al cliente por su valoración y clasifica la respuesta.
        """
        preguntas_confirmacion = [
            "No estoy seguro de haber entendido bien su opinión. ¿Podría aclararla un poco más, por favor?",
            "Disculpe, no logro clasificar su respuesta. ¿Diría que su experiencia fue positiva o negativa?",
            "Gracias por su respuesta. Sin embargo, ¿podría confirmar si está satisfecho o no con el servicio?",
            "Creo que no entendí completamente su valoración. ¿Podría explicarlo de otra manera?",
            "Para asegurarme de entenderlo correctamente, ¿podría decir si su experiencia fue buena o necesita mejoras?"
        ]
        pregunta_confirmacion = random.choice(preguntas_confirmacion)
        print(f"Pepper: {pregunta_confirmacion}")
        myobj = gtts.gTTS(text=pregunta_confirmacion, lang="es-ES", slow=False)
        myobj.save("./voice_phrases/pregunta_confirmacion.mp3")
        playsound("./voice_phrases/pregunta_confirmacion.mp3")

        # Obtenemos la opinión del cliente y la procesamos
        self.opinion = input("Cliente: ").strip()
        self.valoracion = self.procesar_valoracion()

        # Devolvemos la clasificación de la valoración y el número de palabras de esta.
        if self.valoracion == 0:
            return "negativa", len(self.opinion.split())
        else:
            return "positiva", len(self.opinion.split())

    def procesar_valoracion(self):
        """
        Clasifica la respuesta del cliente utilizando el modelo de texto.
        """
        try:
            # Transformar el texto en una representación numérica y predecir
            vectorized_input = self.vectorizer.transform([self.opinion])
            prediction = self.model.predict(vectorized_input)
            return prediction[0]

        except Exception as e:
            print(f"Error al procesar la valoración: {e}")
            return "ambigua"

    def alegrar(self):
        """
        Se alegra de haber escuchado la valoración positiva
        """
        despedidas_pos = [
            "¡Me alegra escuchar que le ha gustado la experiencia! ¡Esperamos volver a verle pronto!",
            "¡Gracias por compartir su experiencia! Nos alegra haber cumplido con sus expectativas. ¡Hasta la próxima!",
            "Es un placer saber que disfrutó de nuestra atención. ¡Le esperamos pronto nuevamente!",
            "Nos llena de alegría saber que tuvo una experiencia satisfactoria. ¡Que tenga un día maravilloso!",
            "Gracias por confiar en nosotros. ¡Le esperamos con los brazos abiertos en el futuro!"
        ]

        despedida_pos = random.choice(despedidas_pos)
        print(f"Pepper: {despedida_pos}")
        myobj = gtts.gTTS(text=despedida_pos, lang="es-ES", slow=False)
        myobj.save("./voice_phrases/despedida_pos.mp3")
        playsound("./voice_phrases/despedida_pos.mp3")

    def solicitar_informacion_adicional(self):
        """
        Solicita información adicional si el cliente reporta una mala experiencia.
        """
        solicitudes_info = [
            "Lo siento mucho, ¿podría explicar con más detalle su mala experiencia?",
            "Lamentamos tu experiencia, ¿podrías contarnos más detalles?",
            "¿Puedes explicarnos qué salió mal durante tu estadía?",
            "Queremos entender mejor tu experiencia, ¿puedes darnos más información?",
            "Nos importa mucho mejorar, ¿podrías describir qué ocurrió?"
        ]
        solicitud_info = random.choice(solicitudes_info)
        print(f"Pepper: {solicitud_info}")
        myobj = gtts.gTTS(text=solicitud_info, lang="es-ES", slow=False)
        myobj.save("./voice_phrases/solicitud_info.mp3")
        playsound("./voice_phrases/solicitud_info.mp3")

        # Obtenemos la opinión del cliente (en este caso no se procesa ya que ya sabemos que es una opinión negativa)
        self.opinion = obtener_entrada_por_voz()

    def lamentar(self):
        """
        Lamenta haber escuchado la valoración negativa
        """
        despedidas_neg = [
            "Lamentamos no haber cumplido con sus expectativas. Trabajaremos para mejorar. Gracias por hacérnoslo saber.",
            "Sentimos que su experiencia no haya sido satisfactoria. Sus comentarios nos ayudan a crecer.",
            "Agradecemos su paciencia y tomaremos medidas para ofrecerle un mejor servicio en el futuro.",
            "Lamentamos cualquier inconveniente que haya tenido. Nos esforzaremos para que no vuelva a ocurrir.",
            "Lamento mucho lo ocurrido. Tendremos en cuenta tus comentarios para mejorar nuestro servicio."
        ]
        despedida_neg = random.choice(despedidas_neg)
        print(f"Pepper: {despedida_neg}")
        myobj = gtts.gTTS(text=despedida_neg, lang="es-ES", slow=False)
        myobj.save("./voice_phrases/despedida_neg.mp3")
        playsound("./voice_phrases/despedida_neg.mp3")

    def despedida_final(self):
        """
        Se despide formalmente del cliente dependiendo de la valoración dada por el cliente.
        """
        despedidas = [
            "Gracias por su tiempo. ¡Que tenga un buen día!",
            "Agradecemos su visita. ¡Esperamos verle pronto!",
            "Gracias por todo, que tenga una excelente jornada.",
            "Le deseamos lo mejor, ¡hasta la próxima!"
        ]

        despedida = random.choice(despedidas)
        print(f"Pepper: {despedida}")
        myobj = gtts.gTTS(text=despedida, lang="es-ES", slow=False)
        myobj.save("./voice_phrases/despedida.mp3")
        playsound("./voice_phrases/despedida.mp3")

    def despedida_no_final(self):
        """
        Despedida temporal, si el cliente no se va definitivamente.
        """
        despedidas_no_final = [
            "Disculpe el malentendido, nos vemos pronto. ¡Que tenga un buen día!",
            "Gracias por aclarar la situación. ¡Esperamos verle pronto!",
            "Entendido, nos despedimos por ahora. ¡Hasta la próxima!",
            "Nos alegra saber que no era una despedida definitiva. ¡Cuídese!"
        ]
        despedida_no_final = random.choice(despedidas_no_final)
        print(f"Pepper: {despedida_no_final}")
        myobj = gtts.gTTS(text=despedida_no_final, lang="es-ES", slow=False)
        myobj.save("./voice_phrases/despedida_no_final.mp3")
        playsound("./voice_phrases/despedida_no_final.mp3")



# Cargar el modelo y el vectorizador
def cargar(model_dir, vectorizer_dir):
    """
    Carga el modelo de clasificación y el vectorizador desde archivos pickle.
    """
    try:
        # Cargar el modelo
        with open(model_dir, "rb") as model_file:
            model = pickle.load(model_file)

        # Cargar el vectorizador
        with open(vectorizer_dir, "rb") as vect_file:
            vectorizer = pickle.load(vect_file)

        # Retornar ambos
        return model, vectorizer
    except FileNotFoundError as e:
        print(f"Error: {e}")
        exit()
    except Exception as e:
        print(f"Error al cargar el modelo o el vectorizador: {e}")
        exit()


# Main
def main():
    model_dir = "./models/logistic_regression_TfidfV_model.pkl"
    vectorizer_dir = "./vectorizers/tfidf_vectorizer.pkl"
    model, vectorizer = cargar(model_dir, vectorizer_dir)
    fsm = ClientInteractionFSM(model, vectorizer)

    # Definir los estados y transiciones de la FSM
    states = ["SALUDO", "CONSULTA_ESTADIA", "DESPEDIDA_NO_FINAL", "CONSULTA_VALORACION", 
              "RESPUESTA_POSITIVA", "SOLICITA_CONFIRMACION", "RESPUESTA_NEGATIVA",
              "SOLICITA_INFORMACION", "DESPEDIDA_FINAL"]

    # Definir las transiciones entre los estados
    transitions = [
        {"trigger": "cliente_responde", "source": "SALUDO", "dest": "CONSULTA_ESTADIA"},
        {"trigger": "cliente_no_responde", "source": "SALUDO", "dest": "DESPEDIDA_FINAL"},
        {"trigger": "cliente_no_se_va", "source": "CONSULTA_ESTADIA", "dest": "DESPEDIDA_NO_FINAL"},
        {"trigger": "cliente_se_va", "source": "CONSULTA_ESTADIA", "dest": "CONSULTA_VALORACION"},
        {"trigger": "valoracion_positiva", "source": "CONSULTA_VALORACION", "dest": "RESPUESTA_POSITIVA"},
        {"trigger": "valoracion_ambigua", "source": "CONSULTA_VALORACION", "dest": "SOLICITA_CONFIRMACION"},
        {"trigger": "valoracion_negativa_completa", "source": "CONSULTA_VALORACION", "dest": "RESPUESTA_NEGATIVA"},
        {"trigger": "valoracion_negativa_incompleta", "source": "CONSULTA_VALORACION", "dest": "SOLICITA_INFORMACION"},
        {"trigger": "valoracion_positiva", "source": "SOLICITA_CONFIRMACION", "dest": "RESPUESTA_POSITIVA"},
        {"trigger": "valoracion_negativa_completa", "source": "SOLICITA_CONFIRMACION", "dest": "RESPUESTA_NEGATIVA"},
        {"trigger": "valoracion_negativa_completa", "source": "SOLICITA_INFORMACION", "dest": "RESPUESTA_NEGATIVA"},
        {"trigger": "termina_la_conversacion", "source": "RESPUESTA_POSITIVA", "dest": "DESPEDIDA_FINAL"},
        {"trigger": "termina_la_conversacion", "source": "RESPUESTA_NEGATIVA", "dest": "DESPEDIDA_FINAL"}]

    # Configurar la máquina de estados finita
    machine = Machine(model=fsm, states=states, transitions=transitions, initial="SALUDO")
    print("[INFO] Iniciando interacción con el cliente...")

    # Flujo de interacción
    while True:
        if fsm.state == "SALUDO":
            if fsm.saludar():
                fsm.cliente_responde()
            else:
                fsm.cliente_no_responde()
        elif fsm.state == "CONSULTA_ESTADIA":
            if fsm.consultar_estadia():
                fsm.cliente_se_va()
            else:
                fsm.cliente_no_se_va()
        elif fsm.state == "DESPEDIDA_NO_FINAL":
            fsm.despedida_no_final()
            break
        elif fsm.state == "CONSULTA_VALORACION":
            valoracion, len_respuesta = fsm.consultar_valoracion()
            if valoracion == "positiva":
                fsm.valoracion_positiva()
            elif valoracion == "negativa" and len_respuesta >= 5:
                fsm.valoracion_negativa_completa()
            elif valoracion == "negativa" and len_respuesta < 5:
                fsm.valoracion_negativa_incompleta()
            else:
                fsm.valoracion_ambigua()
        elif fsm.state == "RESPUESTA_POSITIVA":
            fsm.alegrar()
            fsm.termina_la_conversacion()
        elif fsm.state == "SOLICITA_CONFIRMACION":
            if fsm.solicitar_confirmacion() == "positiva":
                fsm.valoracion_positiva()
            else:
                fsm.valoracion_negativa_completa()
        elif fsm.state == "RESPUESTA_NEGATIVA":
            fsm.lamentar()
            fsm.termina_la_conversacion()
        elif fsm.state == "SOLICITA_INFORMACION":
            fsm.solicitar_informacion_adicional()
            fsm.valoracion_negativa_completa()
        elif fsm.state == "DESPEDIDA_FINAL":
            fsm.despedida_final()
            break

if __name__ == "__main__":
    main()