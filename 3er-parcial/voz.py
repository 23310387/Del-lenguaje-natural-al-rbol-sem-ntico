import speech_recognition as sr
import pyttsx3
import threading


class SistemaVoz:

    def __init__(self):
        self.reconocedor = sr.Recognizer()
        self.motor = pyttsx3.init()

        self.motor.setProperty("rate", 160)
        self.motor.setProperty("volume", 1.0)

        self.configurar_voz()

    def configurar_voz(self):
        try:
            for voz in self.motor.getProperty("voices"):
                nombre = (voz.name + " " + voz.id).lower()

                if "spanish" in nombre or "español" in nombre:
                    self.motor.setProperty("voice", voz.id)
                    break
        except Exception:
            pass

    def escuchar(self):
        try:
            with sr.Microphone() as fuente:
                self.reconocedor.adjust_for_ambient_noise(
                    fuente, duration=0.6
                )

                audio = self.reconocedor.listen(
                    fuente,
                    timeout=7,
                    phrase_time_limit=15
                )

            return self.reconocedor.recognize_google(
                audio,
                language="es-MX"
            )

        except sr.WaitTimeoutError:
            raise RuntimeError("No se detectó voz.")

        except sr.UnknownValueError:
            raise RuntimeError("No se pudo entender el audio.")

        except sr.RequestError:
            raise RuntimeError(
                "Error de conexión con el reconocimiento de voz."
            )

        except OSError:
            raise RuntimeError(
                "No se pudo acceder al micrófono. "
                "Comprueba sus permisos."
            )

    def hablar(self, mensaje):
        def reproducir():
            try:
                motor = pyttsx3.init()
                motor.setProperty("rate", 160)
                motor.say(str(mensaje))
                motor.runAndWait()
                motor.stop()
            except Exception:
                pass

        threading.Thread(
            target=reproducir,
            daemon=True
        ).start()