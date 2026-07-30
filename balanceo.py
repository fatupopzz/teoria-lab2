# Laboratorio 2 - Problema 2
# Balanceo de expresiones infix con pila
# Teoria de la Computacion

import sys

# cierre -> apertura que le corresponde
pares = {")": "(", "]": "[", "}": "{"}
aperturas = "([{"
cierres = ")]}"


def ver_pila(pila):
    # solo para imprimir bonito el contenido de la pila
    if len(pila) == 0:
        return "vacia"
    return "".join([s for s, pos in pila])


def balancear(expr):
    """
    Revisa una expresion caracter por caracter.
    Devuelve: (ok, mensaje, posicion_error, pasos)
    pasos es una lista de tuplas (indice, caracter, accion, pila)
    """
    pila = []       # guardo (simbolo, posicion) para saber donde se abrio
    pasos = []
    escape = False

    for i in range(len(expr)):
        c = expr[i]

        # va de primero: un caracter escapado no es agrupador aunque lo parezca
        if escape:
            escape = False
            pasos.append((i, c, "escapado, no cuenta", ver_pila(pila)))
            continue

        if c == "\\":
            escape = True
            pasos.append((i, c, "escape", ver_pila(pila)))
            continue

        if c in aperturas:
            pila.append((c, i))
            pasos.append((i, c, "push " + c, ver_pila(pila)))

        elif c in cierres:
            if len(pila) == 0:
                pasos.append((i, c, "ERROR pila vacia", ver_pila(pila)))
                return False, "cierre '" + c + "' en pos " + str(i) + " sin apertura", i, pasos

            tope, pos_tope = pila[-1]
            if tope != pares[c]:
                pasos.append((i, c, "ERROR se esperaba cerrar " + tope, ver_pila(pila)))
                msg = "'" + c + "' en pos " + str(i) + " no cierra a '" + tope + "' (pos " + str(pos_tope) + ")"
                return False, msg, i, pasos

            pila.pop()
            pasos.append((i, c, "pop " + tope + " (abierto en " + str(pos_tope) + ")", ver_pila(pila)))

        else:
            pasos.append((i, c, "-", ver_pila(pila)))

    # lo que solo se puede saber al terminar de recorrer
    if escape:
        p = len(expr) - 1
        pasos.append((p, "\\", "ERROR backslash al final", ver_pila(pila)))
        return False, "la expresion termina en '\\'", p, pasos

    if len(pila) > 0:
        simbolo, pos = pila[-1]
        pasos.append((len(expr), "fin", "ERROR faltan cerrar: " + ver_pila(pila), ver_pila(pila)))
        return False, "'" + simbolo + "' abierto en pos " + str(pos) + " nunca se cierra", pos, pasos

    pasos.append((len(expr), "fin", "pila vacia, ok", ver_pila(pila)))
    return True, "balanceada", -1, pasos


def imprimir_pasos(pasos):
    print("  idx  car   accion                              pila")
    print("  " + "-" * 62)
    for idx, car, accion, pila in pasos:
        print("  %3d  %-4s  %-34s  %s" % (idx, car, accion, pila))


def main():
    if len(sys.argv) > 1:
        archivo = sys.argv[1]
    else:
        archivo = "expresiones.txt"

    try:
        f = open(archivo, "r", encoding="utf-8")
    except FileNotFoundError:
        print("No existe el archivo:", archivo)
        return

    lineas = f.read().split("\n")
    f.close()

    print("Archivo:", archivo)
    print("=" * 66)

    total = 0
    buenas = 0

    for n in range(len(lineas)):
        expr = lineas[n].strip()
        if expr == "":
            continue

        total = total + 1
        print()
        print("Linea " + str(n + 1) + ": " + expr)
        print("-" * 66)

        ok, msg, pos, pasos = balancear(expr)
        imprimir_pasos(pasos)

        print()
        if ok:
            buenas = buenas + 1
            print("  BALANCEADA")
        else:
            print("  NO BALANCEADA ->", msg)
            if pos >= 0:
                print("  " + expr)
                print("  " + " " * pos + "^")
        print("=" * 66)

    print()
    print("Total:", buenas, "de", total, "balanceadas")


def correr_pruebas():
    # (expresion, esperado_ok, esperado_pos)   pos = -1 si esta balanceada
    casos = [
        ("", True, -1),
        ("abc", True, -1),
        ("([{}])", True, -1),
        ("[[[]]]", True, -1),
        ("(", False, 0),
        (")", False, 0),
        ("(]", False, 1),
        ("(()", False, 0),
        ("())", False, 2),
        ("([)]", False, 2),        # cruzado: un contador simple lo aprueba
        # escapes
        ("\\(", True, -1),
        ("a\\(b\\)c", True, -1),
        ("(\\)", False, 0),        # el ) esta escapado, el ( queda abierto
        ("a\\", False, 1),         # backslash colgante
        ("\\\\(", False, 2),       # el primer \ escapa al segundo, el ( cuenta
        # del enunciado
        ("a(a|b)*b+a?", True, -1),
        ("A(a|b)bB*[az]b]", False, 14),
        ("(a*b*c*d*(a|e|i|o|u))e*f*g*h){1,2}", False, 28),
        ("[aZ].com{5,30}", True, -1),
        ("([[az][AZ]](((((.|;)|;)|.)|.)|.){10,20})*+", True, -1),
    ]

    fallos = 0
    for expr, esp_ok, esp_pos in casos:
        ok, msg, pos, pasos = balancear(expr)
        bien = (ok == esp_ok) and (ok or pos == esp_pos)
        if not bien:
            fallos = fallos + 1
            print("FALLO %-45r esperado=(%s,%s) obtenido=(%s,%s)"
                  % (expr, esp_ok, esp_pos, ok, pos))

    print(len(casos) - fallos, "de", len(casos), "casos pasaron")


if len(sys.argv) > 1 and sys.argv[1] == "--test":
    correr_pruebas()
else:
    main()
