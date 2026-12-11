# Del lenguaje natural al arbol semantico
MOTOR DE INFERENCIA CON VOZ
Sistemas Expertos - Proyecto del 3er parcial
Estefhany Betzabe Covarrubias Sánchez - Registro 23310387


DESCRIPCIÓN

Este proyecto extiende el motor de inferencia del 2do parcial. Lee reglas y hechos escritos en español, los convierte en fórmulas de lógica proposicional y razona con ellos. Incluye árbol semántico, encadenamiento hacia adelante, encadenamiento hacia atrás e interfaz de voz. Todo está en un solo archivo, ElChido.py, dentro de la carpeta 3er-parcial.


INSTALACIÓN

Se necesita Python 3.13, micrófono e internet. Con Python 3.15 puede fallar la instalación de PyAudio.

1. Abrir una terminal en la carpeta 3er-parcial.
2. Instalar las librerías (PowerShell):
   & "$env:LOCALAPPDATA\Programs\Python\Python313\python.exe" -m pip install pyttsx3 SpeechRecognition PyAudio
3. Ejecutar el programa:
   & "$env:LOCALAPPDATA\Programs\Python\Python313\python.exe" ElChido.py


CÓMO ESCRIBIR REGLAS Y HECHOS

En el cuadro de arriba se escribe una regla o un hecho por línea:

Si es de día, entonces voy a trabajar
Si llueve, entonces no voy a trabajar
Es de día

Las pestañas aparecen en blanco hasta que se pulsa un botón. Si no se ven los botones de abajo, maximizar la ventana.


ÁRBOL SEMÁNTICO

Pulsar "Analizar árboles". Se llenan las pestañas "Átomos y fórmulas", "Árbol semántico" y "Resultado".


ENCADENAMIENTO HACIA ADELANTE

Parte de los hechos y deduce todo lo que se puede concluir con las reglas.

Pulsar "Ejecutar hacia adelante". Con el ejemplo se muestra:

R1 se dispara porque p es V → q = V


ENCADENAMIENTO HACIA ATRÁS

Parte de una meta y busca las reglas y submetas que la demuestran.

1. Abrir la pestaña "Hacia atrás".
2. Escribir la meta: ¿voy a trabajar?
3. Pulsar "Demostrar meta". El resultado es META DEMOSTRADA.

Con la meta ¿no voy a trabajar? el resultado es META NO DEMOSTRADA, porque no existe el hecho "llueve".


INTERFAZ DE VOZ

Abrir la pestaña "Interfaz de voz". Después de pulsar un botón de dictado, esperar un segundo y hablar. El estado "Escuchando..." aparece arriba a la derecha.

Preguntar por voz:
1. Pulsar "Dictar meta".
2. Decir: voy a trabajar
3. El sistema responde en voz si se puede demostrar y muestra la cadena en "Hacia atrás".

Agregar un hecho por voz:
1. Pulsar "Dictar reglas y hechos".
2. Decir: llueve
3. Revisar que se haya agregado al cuadro de arriba.
4. Pulsar "Ejecutar hacia adelante". El sistema avisa que hay una contradicción, porque se concluye "voy a trabajar" y "no voy a trabajar".

Escuchar un resultado:
Pulsar "Escuchar resultado" después de cualquier análisis.

Si no detecta el micrófono, activarlo en Configuración de Windows > Privacidad y seguridad > Micrófono, incluyendo las aplicaciones de escritorio.


LIMITACIONES

En los encadenamientos, la conclusión y la meta deben ser una sola afirmación o negación. El árbol semántico admite hasta 500 nodos.
