
import speech_recognition as sr
import pyttsx3
import threading


class SistemaVoz:

    def __init__(self):
        self.reconocedor = sr.Recognizer()

        self.motor_voz = pyttsx3.init()
        self.motor_voz.setProperty("rate", 165)
        self.motor_voz.setProperty("volume", 1.0)

        self.configurar_voz()

    def configurar_voz(self):
        """Busca una voz en español si está instalada."""
        try:
            voces = self.motor_voz.getProperty("voices")

            for voz in voces:
                descripcion = (
                    voz.name + " " + voz.id
                ).lower()

                if "spanish" in descripcion or "español" in descripcion:
                    self.motor_voz.setProperty("voice", voz.id)
                    break

        except Exception:
            pass

    def escuchar(self):
        """Escucha por el micrófono y devuelve el texto."""
        try:
            with sr.Microphone() as fuente:
                self.reconocedor.adjust_for_ambient_noise(
                    fuente, duration=0.7
                )

                audio = self.reconocedor.listen(
                    fuente,
                    timeout=6,
                    phrase_time_limit=12
                )

            texto = self.reconocedor.recognize_google(
                audio,
                language="es-MX"
            )

            return texto

        except sr.WaitTimeoutError:
            raise RuntimeError("No se detectó voz a tiempo.")

        except sr.UnknownValueError:
            raise RuntimeError("No se pudo entender el audio.")

        except sr.RequestError:
            raise RuntimeError(
                "No se pudo conectar con el servicio de reconocimiento. "
                "Revisa tu conexión a internet."
            )

        except OSError:
            raise RuntimeError(
                "No se pudo acceder al micrófono. "
                "Revisa los permisos y la conexión del dispositivo."
            )

    def hablar(self, mensaje):
        """Lee un mensaje en voz alta."""
        def reproducir():
            try:
                self.motor_voz.say(str(mensaje))
                self.motor_voz.runAndWait()
            except Exception:
                pass

        hilo = threading.Thread(
            target=reproducir,
            daemon=True
        )
        hilo.start()
