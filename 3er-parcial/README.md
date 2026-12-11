MOTOR DE INFERENCIA CON VOZ
Sistemas Expertos - Proyecto del 3er parcial
Estefhany Betzabe Covarrubias Sánchez - Registro 23310387


DESCRIPCIÓN

Este proyecto extiende el motor de inferencia del 2do parcial. El motor lee reglas y hechos escritos en español, los convierte en fórmulas de lógica proposicional y razona con ellos. En el 3er parcial se agregaron el encadenamiento hacia adelante, el encadenamiento hacia atrás y la interfaz de voz. Todo el programa está en un solo archivo, motor_inferencia.py, dentro de la carpeta 3er-parcial.


INSTALACIÓN

Se necesita Python 3, micrófono y conexión a internet para el reconocimiento de voz.

1. Instalar las librerías:
   pip install SpeechRecognition pyttsx3 PyAudio
2. Ejecutar el programa:
   python motor_inferencia.py


CÓMO ESCRIBIR REGLAS Y HECHOS

Se escribe una regla o un hecho por línea. Ejemplo:

Si es de día, entonces voy a trabajar
Si llueve, entonces no voy a trabajar
Es de día

Se puede usar "no", "y" y "o". El árbol semántico también admite "si y solo si". Para generarlo se pulsa "Analizar árboles" o Ctrl + Enter.


ENCADENAMIENTO HACIA ADELANTE

Parte de los hechos conocidos y deduce todo lo que se puede concluir. Cuando se cumple la condición de una regla, la regla se dispara y su conclusión se guarda como un hecho nuevo. Se repite hasta que no haya nada nuevo.

Cómo usarlo: escribir las reglas y hechos, y pulsar "Ejecutar hacia adelante". Se muestra el orden en que se disparan las reglas, por ejemplo:

R1 se dispara porque p es V → q = V

También se muestra el estado de cada átomo: verdadero, falso, desconocido o contradictorio.


ENCADENAMIENTO HACIA ATRÁS

Parte de una meta y busca cómo demostrarla. Si la meta ya es un hecho, queda demostrada. Si no, busca reglas que la concluyan y trata de demostrar sus condiciones como submetas.

Cómo usarlo: abrir la pestaña "Hacia atrás", escribir la meta (por ejemplo, ¿voy a trabajar?) y pulsar "Demostrar meta". Se muestra la cadena de reglas y submetas que la justifican.


INTERFAZ DE VOZ

En la pestaña "Interfaz de voz" hay tres botones:

- Dictar reglas y hechos: agrega lo que se dice como una línea nueva.
- Dictar meta: escucha la pregunta, la demuestra y responde en voz.
- Escuchar resultado: lee en voz alta el último resultado.

La voz se reconoce en español de México. Se usa SpeechRecognition para convertir voz a texto y pyttsx3 para convertir texto a voz.


LIMITACIONES

En los encadenamientos, la conclusión y la meta deben ser una sola afirmación o negación. El árbol semántico admite hasta 500 nodos.

