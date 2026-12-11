import re
import threading
import unicodedata
import tkinter as tk
from tkinter import ttk, messagebox

import pyttsx3
import speech_recognition as sr


# ============================================================
# MOTOR: ÁTOMOS, ANÁLISIS DE REGLAS Y ÁRBOL SEMÁNTICO
# ============================================================

LETRAS = "pqrstuvwxyzabcdefghijklmno"
EJEMPLO = [
    "Si es de día, entonces voy a trabajar",
    "Si llueve, entonces no voy a trabajar",
    "Es de día",
]
MAX_NODOS = 500
SIMBOLO = {"and": "∧", "or": "∨", "imp": "→", "iff": "↔"}


class Atomos:
    def __init__(self):
        self.tabla = {}

    @staticmethod
    def clave(texto):
        s = unicodedata.normalize("NFD", texto)
        s = "".join(c for c in s if unicodedata.category(c) != "Mn")
        s = re.sub(r"[.,;:¿?¡!]", "", s)
        return re.sub(r"\s+", " ", s).strip()

    def obtener(self, texto):
        k = self.clave(texto)
        if not k:
            raise ValueError("Hay una parte vacía en la regla.")
        if k not in self.tabla:
            n = len(self.tabla)
            letra = (LETRAS[n] if n < len(LETRAS)
                     else "p%d" % (n - len(LETRAS) + 1))
            self.tabla[k] = (letra, limpiar(texto))
        return ("atom", k)


def limpiar(s):
    return re.sub(r"[.;!]+$", "", s.strip()).strip()


def p_no(s, at):
    s = s.strip()
    m = (re.match(r"^no\s+es\s+cierto\s+que\s+(.+)$", s)
         or re.match(r"^no\s+(.+)$", s))
    return ("not", p_no(m.group(1), at)) if m else at.obtener(s)


def plegar(partes, op, f):
    formulas = [f(p) for p in partes]
    if not formulas:
        raise ValueError("Expresión vacía.")
    r = formulas[0]
    for x in formulas[1:]:
        r = (op, r, x)
    return r


def p_y(s, at):
    return plegar(re.split(r"\s+y\s+", s), "and", lambda p: p_no(p, at))


def p_o(s, at):
    return plegar(re.split(r"\s+o\s+", s), "or", lambda p: p_y(p, at))


def analizar_regla(s, at):
    s = limpiar(s.lower())
    m = re.match(r"^(.+?),?\s+s[ií]\s+y\s+s[oó]lo\s+s[ií],?\s+(.+)$", s)
    if m:
        return ("iff", analizar_regla(m.group(1), at),
                analizar_regla(m.group(2), at))
    m = (re.match(r"^s[ií]\s+(.+?),?\s+entonces,?\s+(.+)$", s)
         or re.match(r"^s[ií]\s+(.+?),\s+(.+)$", s))
    if m:
        return ("imp", analizar_regla(m.group(1), at),
                analizar_regla(m.group(2), at))
    return p_o(s, at)


def texto(f, at, envolver=False):
    if f[0] == "atom":
        return at.tabla[f[1]][0]
    if f[0] == "not":
        return "¬" + texto(f[1], at, True)
    s = "%s %s %s" % (texto(f[1], at, True), SIMBOLO[f[0]],
                      texto(f[2], at, True))
    return "(" + s + ")" if envolver else s


def es_literal(f):
    return f[0] == "atom" or (f[0] == "not" and f[1][0] == "atom")


def neg(f):
    return ("not", f)


def expandir(f):
    t = f[0]
    if t == "and":
        return "a", [f[1], f[2]]
    if t == "or":
        return "b", [[f[1]], [f[2]]]
    if t == "imp":
        return "b", [[neg(f[1])], [f[2]]]
    if t == "iff":
        return "b", [[f[1], f[2]], [neg(f[1]), neg(f[2])]]
    g = f[1]
    if g[0] == "not":
        return "a", [g[1]]
    if g[0] == "or":
        return "a", [neg(g[1]), neg(g[2])]
    if g[0] == "imp":
        return "a", [g[1], neg(g[2])]
    if g[0] == "and":
        return "b", [[neg(g[1])], [neg(g[2])]]
    return "b", [[g[1], neg(g[2])], [neg(g[1]), g[2]]]


class Nodo:
    def __init__(self, f, etiqueta=""):
        self.f = f
        self.etiqueta = etiqueta
        self.hijos = []
        self.aplicada = False
        self.cerrada = False


class Arbol:
    def __init__(self):
        self.nodos = 0
        self.cerradas = 0
        self.modelos = []

    def nuevo(self, f, etiqueta=""):
        self.nodos += 1
        if self.nodos > MAX_NODOS:
            raise ValueError("El árbol es demasiado grande para mostrarlo.")
        return Nodo(f, etiqueta)

    def construir(self, hoja, camino, hechas):
        while True:
            pos = {n.f[1] for n in camino if n.f[0] == "atom"}
            ng = {n.f[1][1] for n in camino
                  if n.f[0] == "not" and n.f[1][0] == "atom"}
            if pos & ng:
                hoja.cerrada = True
                self.cerradas += 1
                return

            elegido, exp = None, None
            for n in camino:
                if n in hechas or es_literal(n.f):
                    continue
                x = expandir(n.f)
                if x[0] == "a":
                    elegido, exp = n, x
                    break
                if elegido is None:
                    elegido, exp = n, x

            if elegido is None:
                self.modelos.append((pos, ng))
                return

            hechas.add(elegido)
            elegido.aplicada = True

            if exp[0] == "a":
                for g in exp[1]:
                    nn = self.nuevo(g)
                    hoja.hijos.append(nn)
                    hoja = nn
                    camino = camino + [nn]
            else:
                for rama in exp[1]:
                    primero = ultimo = None
                    c2 = list(camino)
                    h2 = set(hechas)
                    for g in rama:
                        nn = self.nuevo(g)
                        if primero is None:
                            primero = nn
                            hoja.hijos.append(nn)
                        else:
                            ultimo.hijos.append(nn)
                        ultimo = nn
                        c2.append(nn)
                    self.construir(ultimo, c2, h2)
                return


def mostrar(n, at, out, ind="", rama=""):
    et = n.etiqueta + ": " if n.etiqueta else ""
    out.append((rama + et + texto(n.f, at)
                + (" ✓" if n.aplicada else ""), "nodo"))
    if not n.hijos:
        if n.cerrada:
            out.append((ind + "✕ rama cerrada", "cerrada"))
        else:
            out.append((ind + "● rama abierta", "abierta"))
    elif len(n.hijos) == 1:
        mostrar(n.hijos[0], at, out, ind, ind)
    else:
        for i, k in enumerate(n.hijos):
            ultimo = i == len(n.hijos) - 1
            mostrar(k, at, out,
                    ind + ("    " if ultimo else "│   "),
                    ind + ("└── " if ultimo else "├── "))


def resolver(lineas):
    r = {"errores": [], "atomos": [], "reglas": [],
         "arbol": [], "resultado": []}
    at = Atomos()
    reglas = []

    for i, s in enumerate(lineas, 1):
        try:
            reglas.append(("R%d" % (len(reglas) + 1), s,
                           analizar_regla(s, at)))
        except ValueError as e:
            r["errores"].append("Línea %d: %s" % (i, e))

    if not reglas:
        r["errores"].append("Escribe al menos una regla o un hecho.")
        return r

    r["atomos"] = list(at.tabla.values())
    r["reglas"] = [(etq, src, texto(f, at)) for etq, src, f in reglas]
    arbol = Arbol()

    try:
        nodos = [arbol.nuevo(f, etq) for etq, _, f in reglas]
        for a, b in zip(nodos, nodos[1:]):
            a.hijos.append(b)
        arbol.construir(nodos[-1], list(nodos), set())
    except ValueError as e:
        r["errores"].append(str(e))
        return r

    mostrar(nodos[0], at, r["arbol"])
    res = r["resultado"]

    if not arbol.modelos:
        res.append(("La base de conocimiento es INCONSISTENTE.", "mal"))
        res.append(("Ninguna asignación hace verdaderas todas las reglas.",
                    "mal"))
        return r

    res.append(("La base es CONSISTENTE: %d rama(s) abierta(s) "
                "y %d cerrada(s)."
                % (len(arbol.modelos), arbol.cerradas), "ok"))

    for i, (pos, ng) in enumerate(arbol.modelos, 1):
        asig, frases = [], []
        for k, (letra, txt) in at.tabla.items():
            if k in pos:
                asig.append("%s = V" % letra)
                frases.append(txt)
            elif k in ng:
                asig.append("%s = F" % letra)
                frases.append("no " + txt)
            else:
                asig.append("%s = libre" % letra)
        res.append(("", "normal"))
        res.append(("Rama abierta %d: %s" % (i, ", ".join(asig)), "negrita"))
        res.append(("Todas las reglas se cumplen cuando: "
                    + "; ".join(frases) + ".", "normal"))
    return r


# ============================================================
# ENCADENAMIENTO HACIA ADELANTE Y HACIA ATRÁS
# ============================================================

def separar_y(f):
    if f[0] == "and":
        return separar_y(f[1]) + separar_y(f[2])
    return [f]


def literal(f):
    if f[0] == "atom":
        return (f[1], True)
    if f[0] == "not" and f[1][0] == "atom":
        return (f[1][1], False)
    raise ValueError("Se esperaba un literal.")


def evaluar(f, hechos):
    """Evalúa condiciones usando hechos conocidos."""
    if f[0] == "atom":
        return literal(f) in hechos
    if f[0] == "not":
        if es_literal(f):
            return literal(f) in hechos
        return not evaluar(f[1], hechos)
    if f[0] == "and":
        return evaluar(f[1], hechos) and evaluar(f[2], hechos)
    if f[0] == "or":
        return evaluar(f[1], hechos) or evaluar(f[2], hechos)
    return False


def preparar_base(lineas):
    at = Atomos()
    hechos = set()
    reglas = []
    errores = []

    for numero, linea in enumerate(lineas, 1):
        try:
            f = analizar_regla(linea, at)
            if f[0] == "imp":
                if not es_literal(f[2]):
                    raise ValueError(
                        "La conclusión debe ser un átomo o una negación.")
                reglas.append({"nombre": f"R{len(reglas) + 1}",
                               "original": linea,
                               "antecedente": f[1],
                               "consecuente": f[2]})
            else:
                for componente in separar_y(f):
                    if not es_literal(componente):
                        raise ValueError(
                            "Los hechos deben ser literales "
                            "o conjunciones de literales.")
                    hechos.add(literal(componente))
        except (ValueError, IndexError, TypeError) as e:
            errores.append(f"Línea {numero}: {e}")

    return at, hechos, reglas, errores


def encadenamiento_adelante(lineas):
    at, hechos, reglas, errores = preparar_base(lineas)
    historial = []

    for _ in range(1000):
        cambios = False
        for regla in reglas:
            if evaluar(regla["antecedente"], hechos):
                nuevo = literal(regla["consecuente"])
                if nuevo not in hechos:
                    hechos.add(nuevo)
                    cambios = True
                    ant = regla["antecedente"]
                    if es_literal(ant):
                        clave, valor = literal(ant)
                        causa = f"{at.tabla[clave][0]} es {'V' if valor else 'F'}"
                    else:
                        causa = f"({texto(ant, at)}) es V"
                    historial.append(
                        f'{regla["nombre"]} se dispara porque {causa} → '
                        f'{at.tabla[nuevo[0]][0]} = {"V" if nuevo[1] else "F"}')
        if not cambios:
            break
    else:
        errores.append("Se alcanzó el límite de iteraciones.")

    contradicciones = [c for c, v in hechos if (c, not v) in hechos]
    resultados = []

    for clave, (letra, frase) in at.tabla.items():
        if (clave, True) in hechos and (clave, False) in hechos:
            estado = "CONTRADICTORIO"
        elif (clave, True) in hechos:
            estado = "VERDADERO"
        elif (clave, False) in hechos:
            estado = "FALSO"
        else:
            estado = "DESCONOCIDO"
        resultados.append({"letra": letra, "frase": frase, "estado": estado})

    return {"historial": historial, "resultados": resultados,
            "errores": errores, "contradicciones": contradicciones,
            "hechos": hechos}


def encadenamiento_atras(lineas, meta):
    at, hechos, reglas, errores = preparar_base(lineas)
    cadena = []

    try:
        objetivo = analizar_regla(meta.strip(" ¿?"), at)
        if not es_literal(objetivo):
            raise ValueError("La meta debe ser un átomo o una negación.")
        objetivo = literal(objetivo)
    except (ValueError, IndexError, TypeError) as e:
        return {"demostrada": False, "cadena": [],
                "errores": errores + [str(e)]}

    def demostrar(obj, nivel=0, visitados=None):
        if visitados is None:
            visitados = set()
        espacio = "    " * nivel
        clave, valor = obj
        frase = at.tabla[clave][1]
        nombre = frase if valor else "no " + frase
        cadena.append(espacio + "META: " + nombre)

        if obj in hechos:
            cadena.append(espacio + "✓ Hecho encontrado: " + nombre)
            return True
        if obj in visitados:
            cadena.append(espacio + "✕ Ciclo detectado.")
            return False
        visitados = visitados | {obj}

        for regla in reglas:
            if literal(regla["consecuente"]) != obj:
                continue
            cadena.append(espacio + "Intentando " + regla["nombre"]
                          + ": " + regla["original"])
            if demostrar_formula(regla["antecedente"], nivel + 1, visitados):
                cadena.append(espacio + "✓ " + regla["nombre"]
                              + " demuestra " + nombre)
                return True

        cadena.append(espacio + "✕ No se pudo demostrar: " + nombre)
        return False

    def demostrar_formula(f, nivel, visitados):
        espacio = "    " * nivel
        if f[0] == "and":
            cadena.append(espacio + "Comprobar ambas submetas:")
            izquierda = demostrar_formula(f[1], nivel + 1, visitados)
            derecha = demostrar_formula(f[2], nivel + 1, visitados)
            return izquierda and derecha
        if f[0] == "or":
            cadena.append(espacio + "Comprobar al menos una submeta:")
            if demostrar_formula(f[1], nivel + 1, visitados):
                return True
            return demostrar_formula(f[2], nivel + 1, visitados)
        if es_literal(f):
            return demostrar(literal(f), nivel, visitados)
        cadena.append(espacio + "✕ Condición no admitida.")
        return False

    demostrada = demostrar(objetivo)
    return {"demostrada": demostrada, "cadena": cadena, "errores": errores}


# ============================================================
# VOZ
# ============================================================

class SistemaVoz:
    def __init__(self):
        self.reconocedor = sr.Recognizer()

    def escuchar(self):
        try:
            with sr.Microphone() as fuente:
                self.reconocedor.adjust_for_ambient_noise(
                    fuente, duration=0.6)
                audio = self.reconocedor.listen(
                    fuente, timeout=7, phrase_time_limit=15)
            return self.reconocedor.recognize_google(audio, language="es-MX")
        except sr.WaitTimeoutError:
            raise RuntimeError("No se detectó voz.")
        except sr.UnknownValueError:
            raise RuntimeError("No se pudo entender el audio.")
        except sr.RequestError:
            raise RuntimeError(
                "Error de conexión con el reconocimiento de voz.")
        except OSError:
            raise RuntimeError(
                "No se pudo acceder al micrófono. Comprueba sus permisos.")

    def hablar(self, mensaje):
        def reproducir():
            try:
                motor = pyttsx3.init()
                motor.setProperty("rate", 160)
                motor.setProperty("volume", 1.0)
                for voz in motor.getProperty("voices"):
                    nombre = (voz.name + " " + voz.id).lower()
                    if "spanish" in nombre or "español" in nombre:
                        motor.setProperty("voice", voz.id)
                        break
                motor.say(str(mensaje))
                motor.runAndWait()
                motor.stop()
            except Exception:
                pass

        threading.Thread(target=reproducir, daemon=True).start()


# ============================================================
# INTERFAZ GRÁFICA (MAIN)
# ============================================================

class Aplicacion(tk.Tk):
    def __init__(self):
        super().__init__()
        self.title("Motor de inferencia - Tercer parcial")
        self.geometry("1050x760")
        self.minsize(800, 600)
        self.voz = SistemaVoz()
        self.ultimo_resultado = ""
        self.crear_interfaz()
        self.cargar_ejemplo()

    def boton(self, padre, titulo, comando):
        ttk.Button(padre, text=titulo, command=comando).pack(
            side="left", padx=3)

    def crear_interfaz(self):
        encabezado = ttk.Frame(self, padding=12)
        encabezado.pack(fill="x")
        ttk.Label(encabezado, text="MOTOR DE INFERENCIA",
                  font=("Arial", 19, "bold")).pack(anchor="w")
        ttk.Label(encabezado,
                  text="Árboles semánticos | Encadenamiento hacia adelante "
                       "y atrás | Interfaz de voz").pack(anchor="w")

        entrada = ttk.LabelFrame(
            self, text="Reglas y hechos (uno por línea)", padding=10)
        entrada.pack(fill="x", padx=12, pady=5)
        self.entrada = tk.Text(entrada, height=6, font=("Consolas", 11),
                               wrap="word")
        self.entrada.pack(fill="x")
        botones = ttk.Frame(entrada)
        botones.pack(fill="x", pady=6)
        self.boton(botones, "Cargar ejemplo", self.cargar_ejemplo)
        self.boton(botones, "Limpiar", self.limpiar)
        self.estado = ttk.Label(botones, text="Sistema listo")
        self.estado.pack(side="right")

        # El pie se coloca antes que las pestañas para que no se oculte
        pie = ttk.Frame(self, padding=10)
        pie.pack(side="bottom", fill="x")
        self.boton(pie, "Analizar árboles", self.analizar)
        self.boton(pie, "Ejecutar hacia adelante", self.ejecutar_adelante)

        self.pestanas = ttk.Notebook(self)
        self.pestanas.pack(fill="both", expand=True, padx=12, pady=10)
        self.tab_atom, self.txt_atom = self.crear_pestana("Átomos y fórmulas")
        self.tab_arbol, self.txt_arbol = self.crear_pestana("Árbol semántico")
        self.tab_adelante, self.txt_adelante = self.crear_pestana(
            "Hacia adelante")
        self.tab_atras, self.txt_atras = self.crear_pestana("Hacia atrás")
        self.tab_voz, self.txt_voz = self.crear_pestana("Interfaz de voz")
        self.tab_resultado, self.txt_resultado = self.crear_pestana(
            "Resultado")

        self.crear_controles_atras()
        self.crear_controles_voz()
        self.bind("<Control-Return>", lambda e: self.analizar())

    def crear_pestana(self, titulo):
        marco = ttk.Frame(self.pestanas, padding=8)
        self.pestanas.add(marco, text=titulo)
        caja = tk.Text(marco, font=("Consolas", 10), wrap="word",
                       state="disabled")
        barra = ttk.Scrollbar(marco, command=caja.yview)
        caja.configure(yscrollcommand=barra.set)
        caja.pack(side="left", fill="both", expand=True)
        barra.pack(side="right", fill="y")
        return marco, caja

    def barra_superior(self, pestana):
        controles = ttk.Frame(pestana)
        controles.pack(side="top", fill="x", pady=(0, 8),
                       before=pestana.winfo_children()[0])
        return controles

    def crear_controles_atras(self):
        controles = self.barra_superior(self.tab_atras)
        ttk.Label(controles, text="Meta que deseas demostrar:").pack(
            side="left", padx=5)
        self.meta = tk.StringVar()
        ttk.Entry(controles, textvariable=self.meta, width=35).pack(
            side="left", padx=5)
        self.boton(controles, "Demostrar meta", self.ejecutar_atras)

    def crear_controles_voz(self):
        controles = self.barra_superior(self.tab_voz)
        self.boton(controles, "🎤 Dictar reglas y hechos", self.dictar_reglas)
        self.boton(controles, "🎤 Dictar meta", self.dictar_meta)
        self.boton(controles, "🔊 Escuchar resultado", self.leer_resultado)

    def escribir(self, widget, contenido):
        widget.configure(state="normal")
        widget.delete("1.0", "end")
        widget.insert("end", contenido)
        widget.configure(state="disabled")

    def lineas(self):
        return [x.strip()
                for x in self.entrada.get("1.0", "end").splitlines()
                if x.strip()]

    def cargar_ejemplo(self):
        self.entrada.delete("1.0", "end")
        self.entrada.insert("1.0", "\n".join(EJEMPLO))
        self.estado.configure(text="Ejemplo cargado")

    def limpiar(self):
        self.entrada.delete("1.0", "end")
        self.meta.set("")
        self.ultimo_resultado = ""
        for widget in (self.txt_atom, self.txt_arbol, self.txt_adelante,
                       self.txt_atras, self.txt_voz, self.txt_resultado):
            self.escribir(widget, "")
        self.estado.configure(text="Sistema limpio")

    def actualizar_resultado(self, contenido):
        self.ultimo_resultado = contenido
        self.escribir(self.txt_resultado, contenido)

    def analizar(self):
        lineas = self.lineas()
        if not lineas:
            messagebox.showwarning("Aviso", "Escribe reglas y hechos.")
            return
        try:
            r = resolver(lineas)
            atomos = "TABLA DE ÁTOMOS\n\n"
            for letra, frase in r["atomos"]:
                atomos += f"{letra} = {frase}\n"
            atomos += "\nREGLAS Y FÓRMULAS\n\n"
            for etiqueta, original, formula in r["reglas"]:
                atomos += (f"{etiqueta}: {original}\n"
                           f"Fórmula: {formula}\n\n")
            self.escribir(self.txt_atom, atomos)
            self.escribir(self.txt_arbol,
                          "\n".join(linea for linea, _ in r["arbol"]))
            self.actualizar_resultado("\n".join(
                ["ERROR: " + e for e in r["errores"]]
                + [linea for linea, _ in r["resultado"]]))
            self.estado.configure(text="Árbol semántico generado")
            self.pestanas.select(self.tab_arbol)
        except Exception as e:
            messagebox.showerror("Error", str(e))

    def ejecutar_adelante(self):
        lineas = self.lineas()
        if not lineas:
            messagebox.showwarning("Aviso", "Introduce reglas y hechos.")
            return
        try:
            r = encadenamiento_adelante(lineas)
            salida = "ENCADENAMIENTO HACIA ADELANTE\n" + "=" * 42 + "\n\n"
            salida += "ORDEN DE REGLAS DISPARADAS:\n\n"
            if r["historial"]:
                for i, paso in enumerate(r["historial"], 1):
                    salida += f"{i}. {paso}\n"
            else:
                salida += "No se dispararon reglas.\n"
            salida += "\nESTADO DE LOS ÁTOMOS:\n\n"
            for d in r["resultados"]:
                salida += f'{d["letra"]} - {d["frase"]}: {d["estado"]}\n'
            if r["contradicciones"]:
                salida += "\nADVERTENCIA: existen hechos contradictorios.\n"
            if r["errores"]:
                salida += "\nERRORES:\n" + "\n".join(r["errores"])
            self.escribir(self.txt_adelante, salida)
            self.actualizar_resultado(salida)
            self.estado.configure(
                text="Encadenamiento hacia adelante terminado")
            self.pestanas.select(self.tab_adelante)
        except Exception as e:
            messagebox.showerror("Error", str(e))

    def ejecutar_atras(self, hablar=False):
        lineas = self.lineas()
        meta = self.meta.get().strip()
        if not lineas or not meta:
            messagebox.showwarning(
                "Aviso", "Introduce una base de conocimiento y una meta.")
            return
        try:
            r = encadenamiento_atras(lineas, meta)
            salida = "ENCADENAMIENTO HACIA ATRÁS\n" + "=" * 42 + "\n\n"
            salida += "META: " + meta + "\n\nCADENA DE DEMOSTRACIÓN:\n\n"
            salida += "\n".join(r["cadena"])
            salida += "\n\nRESULTADO FINAL:\n"
            salida += ("✓ META DEMOSTRADA." if r["demostrada"]
                       else "✕ META NO DEMOSTRADA.")
            if r["errores"]:
                salida += "\n\nADVERTENCIAS:\n" + "\n".join(r["errores"])
            self.escribir(self.txt_atras, salida)
            self.actualizar_resultado(salida)
            self.estado.configure(
                text="Encadenamiento hacia atrás terminado")
            self.pestanas.select(self.tab_atras)
            if hablar:
                self.voz.hablar(
                    ("Sí, se puede demostrar: " if r["demostrada"]
                     else "No se puede demostrar: ") + meta.strip(" ¿?"))
        except Exception as e:
            messagebox.showerror("Error", str(e))

    def iniciar_escucha(self, tipo):
        self.estado.configure(text="Escuchando...")

        def proceso():
            try:
                resultado = self.voz.escuchar()
                self.after(0, lambda: self.recibir_voz(tipo, resultado))
            except Exception as e:
                self.after(0, lambda error=str(e): self.error_voz(error))

        threading.Thread(target=proceso, daemon=True).start()

    def recibir_voz(self, tipo, resultado):
        if tipo == "reglas":
            if self.entrada.get("1.0", "end-1c").strip():
                self.entrada.insert("end", "\n")
            self.entrada.insert("end", resultado)
            mensaje = "REGLA O HECHO RECONOCIDO:\n\n" + resultado
        else:
            self.meta.set(resultado)
            mensaje = "META RECONOCIDA:\n\n" + resultado
        self.escribir(self.txt_voz, mensaje)
        self.estado.configure(text="Reconocimiento completado")
        if tipo == "meta":
            self.ejecutar_atras(hablar=True)

    def error_voz(self, error):
        self.estado.configure(text="Error de voz")
        messagebox.showerror("Error de reconocimiento", error)

    def dictar_reglas(self):
        self.iniciar_escucha("reglas")

    def dictar_meta(self):
        self.iniciar_escucha("meta")

    def leer_resultado(self):
        if not self.ultimo_resultado:
            messagebox.showwarning("Aviso", "Primero ejecuta un análisis.")
            return
        self.voz.hablar(self.ultimo_resultado)
        self.escribir(self.txt_voz,
                      "El sistema está leyendo el resultado:\n\n"
                      + self.ultimo_resultado)


if __name__ == "__main__":
    Aplicacion().mainloop()