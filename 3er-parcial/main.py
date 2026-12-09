import tkinter as tk
from tkinter import ttk, messagebox
import threading

from motor import resolver, EJEMPLO
from encadenamiento import (
    encadenamiento_adelante,
    encadenamiento_atras
)
from voz import SistemaVoz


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

    def crear_interfaz(self):

        encabezado = ttk.Frame(self, padding=12)
        encabezado.pack(fill="x")

        ttk.Label(
            encabezado,
            text="MOTOR DE INFERENCIA",
            font=("Arial", 19, "bold")
        ).pack(anchor="w")

        ttk.Label(
            encabezado,
            text="Árboles semánticos | Encadenamiento "
                 "hacia adelante y atrás | Interfaz de voz"
        ).pack(anchor="w")

        entrada = ttk.LabelFrame(
            self,
            text="Reglas y hechos (uno por línea)",
            padding=10
        )
        entrada.pack(fill="x", padx=12, pady=5)

        self.entrada = tk.Text(
            entrada,
            height=6,
            font=("Consolas", 11),
            wrap="word"
        )
        self.entrada.pack(fill="x")

        botones = ttk.Frame(entrada)
        botones.pack(fill="x", pady=6)

        ttk.Button(
            botones,
            text="Cargar ejemplo",
            command=self.cargar_ejemplo
        ).pack(side="left", padx=3)

        ttk.Button(
            botones,
            text="Limpiar",
            command=self.limpiar
        ).pack(side="left", padx=3)

        self.estado = ttk.Label(
            botones,
            text="Sistema listo"
        )
        self.estado.pack(side="right")

        self.pestanas = ttk.Notebook(self)
        self.pestanas.pack(
            fill="both",
            expand=True,
            padx=12,
            pady=10
        )

        self.tab_atom, self.txt_atom = self.crear_pestana(
            "Átomos y fórmulas"
        )

        self.tab_arbol, self.txt_arbol = self.crear_pestana(
            "Árbol semántico"
        )

        self.tab_adelante, self.txt_adelante = self.crear_pestana(
            "Hacia adelante"
        )

        self.tab_atras, self.txt_atras = self.crear_pestana(
            "Hacia atrás"
        )

        self.tab_voz, self.txt_voz = self.crear_pestana(
            "Interfaz de voz"
        )

        self.tab_resultado, self.txt_resultado = self.crear_pestana(
            "Resultado"
        )

        self.crear_controles_atras()
        self.crear_controles_voz()

        pie = ttk.Frame(self, padding=10)
        pie.pack(fill="x")

        ttk.Button(
            pie,
            text="Analizar árboles",
            command=self.analizar
        ).pack(side="left", padx=3)

        ttk.Button(
            pie,
            text="Ejecutar hacia adelante",
            command=self.ejecutar_adelante
        ).pack(side="left", padx=3)

        self.bind(
            "<Control-Return>",
            lambda e: self.analizar()
        )

    def crear_pestana(self, titulo):

        marco = ttk.Frame(self.pestanas, padding=8)
        self.pestanas.add(marco, text=titulo)

        texto = tk.Text(
            marco,
            font=("Consolas", 10),
            wrap="word",
            state="disabled"
        )

        barra = ttk.Scrollbar(
            marco,
            command=texto.yview
        )

        texto.configure(yscrollcommand=barra.set)

        texto.pack(side="left", fill="both", expand=True)
        barra.pack(side="right", fill="y")

        return marco, texto

    def crear_controles_atras(self):

        controles = ttk.Frame(self.tab_atras)
        controles.pack(fill="x", pady=(0, 8))

        ttk.Label(
            controles,
            text="Meta que deseas demostrar:"
        ).pack(side="left", padx=5)

        self.meta = tk.StringVar()

        self.campo_meta = ttk.Entry(
            controles,
            textvariable=self.meta,
            width=35
        )
        self.campo_meta.pack(side="left", padx=5)

        ttk.Button(
            controles,
            text="Demostrar meta",
            command=self.ejecutar_atras
        ).pack(side="left", padx=5)

    def crear_controles_voz(self):

        controles = ttk.Frame(self.tab_voz)
        controles.pack(fill="x", pady=(0, 8))

        ttk.Button(
            controles,
            text="🎤 Dictar reglas y hechos",
            command=self.dictar_reglas
        ).pack(side="left", padx=4)

        ttk.Button(
            controles,
            text="🎤 Dictar meta",
            command=self.dictar_meta
        ).pack(side="left", padx=4)

        ttk.Button(
            controles,
            text="🔊 Escuchar resultado",
            command=self.leer_resultado
        ).pack(side="left", padx=4)

    def escribir(self, widget, contenido):

        widget.configure(state="normal")
        widget.delete("1.0", "end")
        widget.insert("end", contenido)
        widget.configure(state="disabled")

    def lineas(self):

        return [
            x.strip()
            for x in self.entrada.get(
                "1.0", "end"
            ).splitlines()
            if x.strip()
        ]

    def cargar_ejemplo(self):

        self.entrada.delete("1.0", "end")
        self.entrada.insert(
            "1.0",
            "\n".join(EJEMPLO)
        )

        self.estado.configure(text="Ejemplo cargado")

    def limpiar(self):

        self.entrada.delete("1.0", "end")
        self.meta.set("")
        self.ultimo_resultado = ""

        for widget in (
            self.txt_atom,
            self.txt_arbol,
            self.txt_adelante,
            self.txt_atras,
            self.txt_voz,
            self.txt_resultado
        ):
            self.escribir(widget, "")

        self.estado.configure(text="Sistema limpio")

    def actualizar_resultado(self, contenido):
        self.ultimo_resultado = contenido
        self.escribir(self.txt_resultado, contenido)

    # --------------------------------
    # ARBOLES SEMANTICOS
    # --------------------------------

    def analizar(self):

        lineas = self.lineas()

        if not lineas:
            messagebox.showwarning(
                "Aviso",
                "Escribe reglas y hechos."
            )
            return

        try:
            r = resolver(lineas)

            atomos = "TABLA DE ÁTOMOS\n\n"

            for letra, frase in r["atomos"]:
                atomos += f"{letra} = {frase}\n"

            atomos += "\nREGLAS Y FÓRMULAS\n\n"

            for etiqueta, original, formula in r["reglas"]:
                atomos += (
                    f"{etiqueta}: {original}\n"
                    f"Fórmula: {formula}\n\n"
                )

            self.escribir(self.txt_atom, atomos)

            arbol = "\n".join(
                linea
                for linea, etiqueta in r["arbol"]
            )

            self.escribir(self.txt_arbol, arbol)

            salida = "\n".join(
                ["ERROR: " + e for e in r["errores"]]
                +
                [linea for linea, etiqueta in r["resultado"]]
            )

            self.actualizar_resultado(salida)

            self.estado.configure(
                text="Árbol semántico generado"
            )

            self.pestanas.select(self.tab_arbol)

        except Exception as e:
            messagebox.showerror("Error", str(e))

    # --------------------------------
    # HACIA ADELANTE
    # --------------------------------

    def ejecutar_adelante(self):

        lineas = self.lineas()

        if not lineas:
            messagebox.showwarning(
                "Aviso",
                "Introduce reglas y hechos."
            )
            return

        try:
            r = encadenamiento_adelante(lineas)

            salida = "ENCADENAMIENTO HACIA ADELANTE\n"
            salida += "=" * 42 + "\n\n"

            salida += "ORDEN DE REGLAS DISPARADAS:\n\n"

            if r["historial"]:
                for i, paso in enumerate(r["historial"], 1):
                    salida += f"{i}. {paso}\n"
            else:
                salida += "No se dispararon reglas.\n"

            salida += "\nESTADO DE LOS ÁTOMOS:\n\n"

            for dato in r["resultados"]:
                salida += (
                    f'{dato["letra"]} - {dato["frase"]}: '
                    f'{dato["estado"]}\n'
                )

            if r["contradicciones"]:
                salida += (
                    "\nADVERTENCIA: existen hechos "
                    "contradictorios.\n"
                )

            if r["errores"]:
                salida += "\nERRORES:\n"
                salida += "\n".join(r["errores"])

            self.escribir(self.txt_adelante, salida)
            self.actualizar_resultado(salida)

            self.estado.configure(
                text="Encadenamiento hacia adelante terminado"
            )

            self.pestanas.select(self.tab_adelante)

        except Exception as e:
            messagebox.showerror("Error", str(e))

    # --------------------------------
    # HACIA ATRAS
    # --------------------------------

    def ejecutar_atras(self):

        lineas = self.lineas()
        meta = self.meta.get().strip()

        if not lineas or not meta:
            messagebox.showwarning(
                "Aviso",
                "Introduce una base de conocimiento y una meta."
            )
            return

        try:
            r = encadenamiento_atras(lineas, meta)

            salida = "ENCADENAMIENTO HACIA ATRÁS\n"
            salida += "=" * 42 + "\n\n"
            salida += "META: " + meta + "\n\n"

            salida += "CADENA DE DEMOSTRACIÓN:\n\n"
            salida += "\n".join(r["cadena"])

            salida += "\n\nRESULTADO FINAL:\n"

            if r["demostrada"]:
                salida += "✓ META DEMOSTRADA."
            else:
                salida += "✕ META NO DEMOSTRADA."

            if r["errores"]:
                salida += "\n\nADVERTENCIAS:\n"
                salida += "\n".join(r["errores"])

            self.escribir(self.txt_atras, salida)
            self.actualizar_resultado(salida)

            self.estado.configure(
                text="Encadenamiento hacia atrás terminado"
            )

            self.pestanas.select(self.tab_atras)

        except Exception as e:
            messagebox.showerror("Error", str(e))

    # --------------------------------
    # RECONOCIMIENTO DE VOZ
    # --------------------------------

    def iniciar_escucha(self, tipo):

        self.estado.configure(text="Escuchando...")

        def proceso():

            try:
                resultado = self.voz.escuchar()

                def actualizar():

                    if tipo == "reglas":
                        self.entrada.insert(
                            "end",
                            resultado + "\n"
                        )

                        mensaje = (
                            "REGLA O HECHO RECONOCIDO:\n\n"
                            + resultado
                        )

                    else:
                        self.meta.set(resultado)

                        mensaje = (
                            "META RECONOCIDA:\n\n"
                            + resultado
                        )

                    self.escribir(self.txt_voz, mensaje)
                    self.estado.configure(
                        text="Reconocimiento completado"
                    )

                self.after(0, actualizar)

            except Exception as e:

                self.after(
                    0,
                    lambda: messagebox.showerror(
                        "Error de reconocimiento",
                        str(e)
                    )
                )

                self.after(
                    0,
                    lambda: self.estado.configure(
                        text="Error de voz"
                    )
                )

        threading.Thread(
            target=proceso,
            daemon=True
        ).start()

    def dictar_reglas(self):
        self.iniciar_escucha("reglas")

    def dictar_meta(self):
        self.iniciar_escucha("meta")

    # --------------------------------
    # RESPUESTA HABLADA
    # --------------------------------

    def leer_resultado(self):

        if not self.ultimo_resultado:
            messagebox.showwarning(
                "Aviso",
                "Primero ejecuta un análisis."
            )
            return

        self.voz.hablar(self.ultimo_resultado)

        self.escribir(
            self.txt_voz,
            "El sistema está leyendo el resultado:\n\n"
            + self.ultimo_resultado
        )


if __name__ == "__main__":

    app = Aplicacion()
    app.mainloop()