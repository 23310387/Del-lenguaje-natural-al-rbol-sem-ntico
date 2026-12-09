
import tkinter as tk
from tkinter import ttk, messagebox
import threading

from motor_original import resolver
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

        self.crear_interfaz()

    def crear_interfaz(self):

        encabezado = ttk.Frame(self, padding=12)
        encabezado.pack(fill="x")

        ttk.Label(
            encabezado,
            text="MOTOR DE INFERENCIA",
            font=("Arial", 18, "bold")
        ).pack(anchor="w")

        ttk.Label(
            encabezado,
            text="Lógica proposicional | Árboles semánticos | "
                 "Encadenamientos | Voz"
        ).pack(anchor="w")

        # Entrada de reglas y hechos
        marco = ttk.LabelFrame(
            self,
            text="Base de conocimiento",
            padding=10
        )
        marco.pack(fill="x", padx=12, pady=5)

        self.entrada = tk.Text(
            marco,
            height=7,
            font=("Consolas", 11),
            wrap="word"
        )
        self.entrada.pack(fill="x")

        botones = ttk.Frame(marco)
        botones.pack(fill="x", pady=7)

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
            text="Listo"
        )
        self.estado.pack(side="right")

        # Pestañas
        self.pestanas = ttk.Notebook(self)
        self.pestanas.pack(
            fill="both",
            expand=True,
            padx=12,
            pady=10
        )

        self.txt_atom = self.crear_pestana(
            "Átomos y fórmulas"
        )

        self.txt_arbol = self.crear_pestana(
            "Árbol semántico"
        )

        self.txt_adelante = self.crear_pestana(
            "Hacia adelante"
        )

        self.txt_atras = self.crear_pestana(
            "Hacia atrás"
        )

        self.txt_voz = self.crear_pestana(
            "Interfaz de voz"
        )

        self.txt_resultado = self.crear_pestana(
            "Resultados"
        )

        # Controles de encadenamiento hacia atrás
        controles = ttk.Frame(self.pestanas.tabs()[
            self.pestanas.tabs().index(
                self.pestanas.tabs()[3]
            )
        ])

        # La meta se coloca en la pestaña de atrás.
        self.meta = tk.StringVar()

        ttk.Label(
            controles,
            text="Meta que deseas demostrar:"
        ).pack(side="left", padx=5)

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

        controles.pack(
            before=self.txt_atras.master.winfo_children()[0],
            fill="x",
            padx=5,
            pady=5
        )

        # Controles de voz
        marco_voz = ttk.Frame(self.txt_voz.master)

        ttk.Button(
            marco_voz,
            text="🎤 Dictar reglas y hechos",
            command=self.dictar_reglas
        ).pack(side="left", padx=5)

        ttk.Button(
            marco_voz,
            text="🎤 Dictar meta",
            command=self.dictar_meta
        ).pack(side="left", padx=5)

        ttk.Button(
            marco_voz,
            text="🔊 Escuchar resultado",
            command=self.leer_resultado
        ).pack(side="left", padx=5)

        marco_voz.pack(
            before=self.txt_voz.master.winfo_children()[0],
            fill="x",
            padx=5,
            pady=5
        )

        # Botones generales
        pie = ttk.Frame(self, padding=10)
        pie.pack(fill="x")

        ttk.Button(
            pie,
            text="Analizar árbol semántico",
            command=self.analizar
        ).pack(side="left", padx=4)

        ttk.Button(
            pie,
            text="Encadenamiento adelante",
            command=self.ejecutar_adelante
        ).pack(side="left", padx=4)

        self.bind(
            "<Control-Return>",
            lambda evento: self.analizar()
        )

        self.cargar_ejemplo()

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

        return texto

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

        ejemplo = [
            "Si es de día, entonces voy a trabajar",
            "Si llueve, entonces no voy a trabajar",
            "Es de día"
        ]

        self.entrada.delete("1.0", "end")
        self.entrada.insert(
            "1.0",
            "\n".join(ejemplo)
        )

    def limpiar(self):

        self.entrada.delete("1.0", "end")
        self.meta.set("")

        for widget in (
            self.txt_atom,
            self.txt_arbol,
            self.txt_adelante,
            self.txt_atras,
            self.txt_voz,
            self.txt_resultado
        ):
            self.escribir(widget, "")

        self.estado.configure(text="Limpiado")

    # ---------------------------------------
    # ANALISIS ORIGINAL
    # ---------------------------------------

    def analizar(self):

        lineas = self.lineas()

        if not lineas:
            messagebox.showwarning(
                "Aviso",
                "Escribe al menos una regla o hecho."
            )
            return

        resultado = resolver(lineas)

        atomos = "\n".join(
            f"{letra} = {frase}"
            for letra, frase in resultado["atomos"]
        )

        reglas = "\n".join(
            f"{etiqueta}: {original}\n  Fórmula: {formula}"
            for etiqueta, original, formula
            in resultado["reglas"]
        )

        self.escribir(
            self.txt_atom,
            "TABLA DE ÁTOMOS\n\n" + atomos
            + "\n\nREGLAS Y FÓRMULAS\n\n" + reglas
        )

        arbol = "\n".join(
            linea for linea, etiqueta
            in resultado["arbol"]
        )

        self.escribir(self.txt_arbol, arbol)

        salida = "\n".join(
            resultado["errores"] +
            [linea for linea, etiqueta
             in resultado["resultado"]]
        )

        self.escribir(self.txt_resultado, salida)

        self.estado.configure(
            text="Análisis semántico completado"
        )

        self.pestanas.select(1)

    # ---------------------------------------
    # ENCADENAMIENTO HACIA ADELANTE
    # ---------------------------------------

    def ejecutar_adelante(self):

        lineas = self.lineas()

        if not lineas:
            messagebox.showwarning(
                "Aviso",
                "Primero introduce reglas y hechos."
            )
            return

        try:
            r = encadenamiento_adelante(lineas)

            salida = "ENCADENAMIENTO HACIA ADELANTE\n\n"

            salida += "REGLAS DISPARADAS:\n"

            if not r["historial"]:
                salida += "No se disparó ninguna regla.\n"

            for paso in r["historial"]:
                salida += "\n" + paso["mensaje"] + "\n"

            salida += "\nESTADO DE LOS ÁTOMOS:\n"

            for dato in r["resultados"]:
                salida += (
                    f'{dato["letra"]} - {dato["frase"]}: '
                    f'{dato["estado"]}\n'
                )

            if r["contradicciones"]:
                salida += (
                    "\nADVERTENCIA: se detectaron "
                    "hechos contradictorios.\n"
                )

            if r["errores"]:
                salida += "\nERRORES:\n"
                salida += "\n".join(r["errores"])

            self.escribir(self.txt_adelante, salida)

            self.escribir(
                self.txt_resultado,
                salida
            )

            self.estado.configure(
                text="Encadenamiento hacia adelante completado"
            )

            self.pestanas.select(2)

        except Exception as e:
            messagebox.showerror(
                "Error",
                str(e)
            )

    # ---------------------------------------
    # ENCADENAMIENTO HACIA ATRAS
    # ---------------------------------------

    def ejecutar_atras(self):

        lineas = self.lineas()
        meta = self.meta.get().strip()

        if not lineas or not meta:
            messagebox.showwarning(
                "Aviso",
                "Introduce reglas, hechos y una meta."
            )
            return

        try:
            r = encadenamiento_atras(
                lineas,
                meta
            )

            salida = "ENCADENAMIENTO HACIA ATRÁS\n\n"

            salida += "META: " + meta + "\n\n"

            salida += "\n".join(r["cadena"])

            salida += "\n\nRESULTADO FINAL:\n"

            if r["demostrada"]:
                salida += "META DEMOSTRADA."
            else:
                salida += (
                    "META NO DEMOSTRADA "
                    "(no se encontró una prueba)."
                )

            if r["errores"]:
                salida += "\n\nADVERTENCIAS:\n"
                salida += "\n".join(r["errores"])

            self.escribir(self.txt_atras, salida)
            self.escribir(self.txt_resultado, salida)

            self.estado.configure(
                text="Encadenamiento hacia atrás completado"
            )

            self.pestanas.select(3)

        except Exception as e:
            messagebox.showerror(
                "Error",
                str(e)
            )

    # ---------------------------------------
    # INTERFAZ DE VOZ
    # ---------------------------------------

    def dictar_reglas(self):

        self.estado.configure(
            text="Escuchando reglas..."
        )

        def proceso():
            try:
                resultado = self.voz.escuchar()

                def actualizar():
                    self.entrada.insert(
                        "end",
                        resultado + "\n"
                    )

                    self.escribir(
                        self.txt_voz,
                        "Texto reconocido:\n\n" + resultado
                    )

                    self.estado.configure(
                        text="Voz reconocida correctamente"
                    )

                self.after(0, actualizar)

            except Exception as e:
                self.after(
                    0,
                    lambda: self.estado.configure(
                        text="Error de reconocimiento"
                    )
                )

                self.after(
                    0,
                    lambda: messagebox.showerror(
                        "Error de voz", str(e)
                    )
                )

        threading.Thread(
            target=proceso,
            daemon=True
        ).start()

    def dictar_meta(self):

        self.estado.configure(
            text="Escuchando meta..."
        )

        def proceso():
            try:
                resultado = self.voz.escuchar()

                def actualizar():
                    self.meta.set(resultado)

                    self.escribir(
                        self.txt_voz,
                        "Meta reconocida:\n\n" + resultado
                    )

                    self.estado.configure(
                        text="Meta reconocida"
                    )

                self.after(0, actualizar)

            except Exception as e:
                self.after(
                    0,
                    lambda: messagebox.showerror(
                        "Error de voz", str(e)
                    )
                )

        threading.Thread(
            target=proceso,
            daemon=True
        ).start()

    def leer_resultado(self):

        contenido = self.txt_resultado.get(
            "1.0", "end"
        ).strip()

        if not contenido:
            messagebox.showwarning(
                "Aviso",
                "Primero genera un resultado."
            )
            return

        self.voz.hablar(contenido)

        self.escribir(
            self.txt_voz,
            "Reproduciendo respuesta:\n\n" + contenido
        )


if __name__ == "__main__":

    app = Aplicacion()
    app.mainloop()
