
# Motor de inferencia - Tercer parcial

## Descripción

Sistema de inferencia desarrollado en Python con interfaz
gráfica Tkinter.

El proyecto utiliza lógica proposicional y árboles semánticos
para analizar reglas y hechos escritos en español.

Para el tercer parcial se agregaron:

- Encadenamiento hacia adelante.
- Encadenamiento hacia atrás.
- Reconocimiento de voz.
- Respuesta mediante voz.

## Tecnologías

- Python 3
- Tkinter
- SpeechRecognition
- PyAudio
- pyttsx3

## Estructura

3er-parcial/
│
├── main.py
├── motor.py
├── motor_original.py
├── encadenamiento.py
├── voz.py
├── requirements.txt
└── README.md

Nota: motor_original.py contiene el código del segundo
parcial. El archivo motor.py es opcional en esta versión.

## Instalación

Se recomienda Python 3.11 en Windows 11.

Abrir la terminal de Visual Studio Code.

Crear un entorno virtual:

python -m venv venv

Activarlo:

.\venv\Scripts\activate

Actualizar pip:

python -m pip install --upgrade pip

Instalar dependencias:

pip install -r requirements.txt

## Ejecutar

python main.py

## Encadenamiento hacia adelante

1. Escribir reglas y hechos, uno por línea.
2. Seleccionar Encadenamiento adelante.
3. El sistema evalúa las condiciones.
4. Cuando se cumple una regla, agrega su conclusión
   a la base de hechos.
5. Muestra el orden de las reglas disparadas.
6. Presenta los hechos verdaderos, falsos o desconocidos.

Ejemplo:

Si es de día, entonces voy a trabajar
Si llueve, entonces no voy a trabajar
Es de día

Resultado esperado:

Es de día: VERDADERO
Voy a trabajar: VERDADERO
Llueve: DESCONOCIDO

## Encadenamiento hacia atrás

1. Introducir las reglas y hechos.
2. Abrir la pestaña Hacia atrás.
3. Escribir una meta.
4. Presionar Demostrar meta.
5. El sistema busca reglas que permitan demostrarla.
6. Muestra las submetas y la justificación.

Ejemplo de meta:

Voy a trabajar

Resultado esperado:

META DEMOSTRADA.

## Interfaz de voz

El sistema incluye:

- Dictar reglas y hechos.
- Dictar una meta.
- Escuchar los resultados.

El reconocimiento de voz utiliza Google Speech
Recognition y requiere conexión a internet.

La síntesis de voz utiliza pyttsx3 y funciona
localmente.

Se requiere un micrófono habilitado en Windows.

## Árboles semánticos

Se conserva el módulo del segundo parcial:

- Extracción de átomos.
- Conversión a fórmulas.
- Construcción del árbol.
- Identificación de ramas abiertas y cerradas.
- Análisis de consistencia.

## Autor

Proyecto académico - Tercer parcial.
Motor de inferencia con lógica proposicional.
