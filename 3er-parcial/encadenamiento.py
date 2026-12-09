
from motor_original import Atomos, analizar_regla, texto


def es_literal(f):
    return (
        f[0] == "atom"
        or (f[0] == "not" and f[1][0] == "atom")
    )


def clave_literal(f):
    if f[0] == "atom":
        return f[1], True

    if f[0] == "not" and f[1][0] == "atom":
        return f[1][1], False

    raise ValueError("Se esperaba un átomo o su negación.")


def separar_conjuncion(f):
    """Descompone una conjunción en sus componentes."""
    if f[0] == "and":
        return separar_conjuncion(f[1]) + separar_conjuncion(f[2])

    return [f]


def condicion_cumplida(f, hechos):
    """Comprueba si una condición está demostrada."""
    if f[0] == "and":
        return (
            condicion_cumplida(f[1], hechos)
            and condicion_cumplida(f[2], hechos)
        )

    if f[0] == "or":
        return (
            condicion_cumplida(f[1], hechos)
            or condicion_cumplida(f[2], hechos)
        )

    if f[0] == "not":
        if f[1][0] == "atom":
            return (f[1][1], False) in hechos
        return not condicion_cumplida(f[1], hechos)

    if f[0] == "atom":
        return (f[1], True) in hechos

    return False


def preparar_base(lineas):
    """Convierte las entradas en hechos y reglas."""
    at = Atomos()
    hechos = set()
    reglas = []
    errores = []

    for numero, linea in enumerate(lineas, 1):
        try:
            formula = analizar_regla(linea, at)

            if formula[0] == "imp":
                antecedente = formula[1]
                consecuente = formula[2]

                if not es_literal(consecuente):
                    raise ValueError(
                        "La conclusión de una regla debe ser un átomo "
                        "o su negación."
                    )

                reglas.append({
                    "nombre": f"R{len(reglas) + 1}",
                    "texto": linea,
                    "antecedente": antecedente,
                    "consecuente": consecuente
                })

            else:
                componentes = separar_conjuncion(formula)

                for componente in componentes:
                    if not es_literal(componente):
                        raise ValueError(
                            "Los hechos deben ser átomos o negaciones."
                        )

                    hechos.add(clave_literal(componente))

        except (ValueError, IndexError, TypeError) as e:
            errores.append(f"Línea {numero}: {e}")

    return at, hechos, reglas, errores


def encadenamiento_adelante(lineas):
    at, hechos, reglas, errores = preparar_base(lineas)

    historial = []
    cambios = True
    limite = 1000
    iteraciones = 0

    while cambios and iteraciones < limite:
        cambios = False
        iteraciones += 1

        for regla in reglas:
            if condicion_cumplida(regla["antecedente"], hechos):
                nuevo = clave_literal(regla["consecuente"])

                if nuevo not in hechos:
                    hechos.add(nuevo)
                    cambios = True

                    historial.append({
                        "regla": regla["nombre"],
                        "condicion": texto(regla["antecedente"], at),
                        "conclusion": texto(regla["consecuente"], at),
                        "mensaje": (
                            f'{regla["nombre"]} se dispara porque '
                            f'{texto(regla["antecedente"], at)} '
                            f'→ {texto(regla["consecuente"], at)}'
                        )
                    })

    if iteraciones >= limite and cambios:
        errores.append("Se alcanzó el límite de iteraciones.")

    contradicciones = []
    for clave, valor in hechos:
        if (clave, not valor) in hechos:
            contradicciones.append(clave)

    resultados = []

    for clave, (letra, frase) in at.tabla.items():
        if (clave, True) in hechos:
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
        "hechos": hechos,
        "historial": historial,
        "resultados": resultados,
        "errores": errores,
        "contradicciones": contradicciones,
        "atomos": at
    }


def encadenamiento_atras(lineas, meta):
    at, hechos, reglas, errores = preparar_base(lineas)

    try:
        formula_meta = analizar_regla(meta, at)

        if not es_literal(formula_meta):
            raise ValueError(
                "La meta debe ser un átomo o una negación."
            )

        objetivo = clave_literal(formula_meta)

    except (ValueError, IndexError, TypeError) as e:
        return {
            "demostrada": False,
            "cadena": [],
            "errores": errores + [str(e)]
        }

    cadena = []
    visitados = set()

    def demostrar(obj, nivel=0):
        indentacion = "    " * nivel
        clave, valor = obj

        nombre = at.tabla[clave][1]
        nombre = nombre if valor else "no " + nombre

        cadena.append(
            indentacion + "Meta: " + nombre
        )

        if obj in hechos:
            cadena.append(
                indentacion + "✓ Hecho encontrado: " + nombre
            )
            return True

        if obj in visitados:
            cadena.append(
                indentacion + "✕ Ciclo detectado."
            )
            return False

        visitados.add(obj)

        for regla in reglas:
            if clave_literal(regla["consecuente"]) != obj:
                continue

            cadena.append(
                indentacion + f'Intentando {regla["nombre"]}: '
                + regla["texto"]
            )

            premisas = separar_conjuncion(
                regla["antecedente"]
            )

            todas = True

            for premisa in premisas:
                if not es_literal(premisa):
                    cadena.append(
                        indentacion +
                        "✕ Esta condición compuesta no puede "
                        "demostrarse con el modo de metas."
                    )
                    todas = False
                    break

                if not demostrar(clave_literal(premisa), nivel + 1):
                    todas = False
                    break

            if todas:
                cadena.append(
                    indentacion +
                    f'✓ {regla["nombre"]} permite demostrar {nombre}.'
                )
                visitados.remove(obj)
                return True

        visitados.remove(obj)

        cadena.append(
            indentacion + "✕ No se encontró una justificación para "
            + nombre
        )
        return False

    demostrada = demostrar(objetivo)

    return {
        "demostrada": demostrada,
        "cadena": cadena,
        "errores": errores
    }
