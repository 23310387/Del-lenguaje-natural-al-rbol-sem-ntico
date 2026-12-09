from motor import Atomos, analizar_regla, texto, es_literal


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
                        "La conclusión debe ser un átomo "
                        "o una negación."
                    )

                reglas.append({
                    "nombre": f"R{len(reglas) + 1}",
                    "original": linea,
                    "antecedente": f[1],
                    "consecuente": f[2]
                })

            else:
                for componente in separar_y(f):
                    if not es_literal(componente):
                        raise ValueError(
                            "Los hechos deben ser literales "
                            "o conjunciones de literales."
                        )

                    hechos.add(literal(componente))

        except (ValueError, IndexError, TypeError) as e:
            errores.append(f"Línea {numero}: {e}")

    return at, hechos, reglas, errores


def encadenamiento_adelante(lineas):
    at, hechos, reglas, errores = preparar_base(lineas)

    historial = []
    limite = 1000

    for _ in range(limite):
        cambios = False

        for regla in reglas:
            if evaluar(regla["antecedente"], hechos):
                nuevo = literal(regla["consecuente"])

                if nuevo not in hechos:
                    hechos.add(nuevo)
                    cambios = True

                    historial.append(
                        f'{regla["nombre"]} se dispara porque '
                        f'{texto(regla["antecedente"], at)} '
                        f'→ {texto(regla["consecuente"], at)}'
                    )

        if not cambios:
            break
    else:
        errores.append("Se alcanzó el límite de iteraciones.")

    contradicciones = []

    for clave, valor in hechos:
        if (clave, not valor) in hechos:
            contradicciones.append(clave)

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

        resultados.append({
            "letra": letra,
            "frase": frase,
            "estado": estado
        })

    return {
        "historial": historial,
        "resultados": resultados,
        "errores": errores,
        "contradicciones": contradicciones,
        "hechos": hechos
    }


def encadenamiento_atras(lineas, meta):
    at, hechos, reglas, errores = preparar_base(lineas)
    cadena = []

    try:
        objetivo = analizar_regla(meta, at)

        if not es_literal(objetivo):
            raise ValueError(
                "La meta debe ser un átomo o una negación."
            )

        objetivo = literal(objetivo)

    except (ValueError, IndexError, TypeError) as e:
        return {
            "demostrada": False,
            "cadena": [],
            "errores": errores + [str(e)]
        }

    def demostrar(obj, nivel=0, visitados=None):
        if visitados is None:
            visitados = set()

        espacio = "    " * nivel
        clave, valor = obj

        frase = at.tabla[clave][1]
        nombre = frase if valor else "no " + frase

        cadena.append(espacio + "META: " + nombre)

        if obj in hechos:
            cadena.append(
                espacio + "✓ Hecho encontrado: " + nombre
            )
            return True

        if obj in visitados:
            cadena.append(
                espacio + "✕ Ciclo detectado."
            )
            return False

        visitados = visitados | {obj}

        for regla in reglas:
            if literal(regla["consecuente"]) != obj:
                continue

            cadena.append(
                espacio + "Intentando " + regla["nombre"]
                + ": " + regla["original"]
            )

            if demostrar_formula(
                regla["antecedente"],
                nivel + 1,
                visitados
            ):
                cadena.append(
                    espacio + "✓ " + regla["nombre"]
                    + " demuestra " + nombre
                )
                return True

        cadena.append(
            espacio + "✕ No se pudo demostrar: " + nombre
        )

        return False

    def demostrar_formula(f, nivel, visitados):
        espacio = "    " * nivel

        if f[0] == "and":
            cadena.append(espacio + "Comprobar ambas submetas:")

            izquierda = demostrar_formula(
                f[1], nivel + 1, visitados
            )

            derecha = demostrar_formula(
                f[2], nivel + 1, visitados
            )

            return izquierda and derecha

        if f[0] == "or":
            cadena.append(espacio + "Comprobar al menos una submeta:")

            if demostrar_formula(f[1], nivel + 1, visitados):
                return True

            return demostrar_formula(
                f[2], nivel + 1, visitados
            )

        if es_literal(f):
            return demostrar(literal(f), nivel, visitados)

        cadena.append(
            espacio + "✕ Condición no admitida."
        )
        return False

    demostrada = demostrar(objetivo)

    return {
        "demostrada": demostrada,
        "cadena": cadena,
        "errores": errores
    }

