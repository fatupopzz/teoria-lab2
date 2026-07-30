# Laboratorio 2 - Problema 3
# Algoritmo de Shunting Yard aplicado a expresiones regulares
# Teoria de la Computacion

import sys

CONCAT = "\u00b7"   # operador de concatenacion explicito (punto medio)
EPSILON = "\u03b5"  # epsilon

# los unarios son postfijos y tienen la precedencia mas alta
precedencia = {"*": 3, "+": 3, "?": 3, CONCAT: 2, "|": 1}

especiales = "()|*+?"


# ---------------------------------------------------------------- tokenizar

def tokenizar(expr):
    """
    Parte la expresion en tokens.
    Cada token es una tupla (tipo, valor) donde tipo es:
      "lit" -> operando (letra, digito, clase [..], caracter escapado)
      "op"  -> operador  | * + ?
      "("   -> parentesis de apertura
      ")"   -> parentesis de cierre

    Un caracter precedido por \\ SIEMPRE es literal, aunque sea ( o *.
    Una clase [abc] se guarda completa como un solo operando.
    """
    tokens = []
    i = 0
    while i < len(expr):
        c = expr[i]

        # espacios: se ignoran (el enunciado escribe "a | b")
        if c == " ":
            i = i + 1
            continue

        # ---- verificador de caracteres escapados ----
        if c == "\\":
            if i + 1 >= len(expr):
                raise ValueError("backslash al final sin caracter que escapar (pos " + str(i) + ")")
            tokens.append(("lit", "\\" + expr[i + 1]))
            i = i + 2
            continue

        # ---- clase de caracteres ----
        if c == "[":
            j = i + 1
            while j < len(expr) and expr[j] != "]":
                if expr[j] == "\\":
                    j = j + 1
                j = j + 1
            if j >= len(expr):
                raise ValueError("clase '[' sin cerrar (pos " + str(i) + ")")
            tokens.append(("lit", expr[i:j + 1]))
            i = j + 1
            continue

        if c == "(":
            tokens.append(("(", "("))
        elif c == ")":
            tokens.append((")", ")"))
        elif c in "|*+?":
            tokens.append(("op", c))
        else:
            tokens.append(("lit", c))
        i = i + 1

    return tokens


def revisar_parentesis(tokens):
    n = 0
    for tipo, val in tokens:
        if tipo == "(":
            n = n + 1
        elif tipo == ")":
            n = n - 1
            if n < 0:
                raise ValueError("parentesis ')' de mas")
    if n != 0:
        raise ValueError("quedaron " + str(n) + " parentesis '(' sin cerrar")


# ------------------------------------------------- expandir + y ?

def inicio_operando(tokens, j):
    """
    tokens[j] es el ultimo token de un operando.
    Devuelve el indice donde empieza ese operando.
    """
    tipo, val = tokens[j]

    # si termina en un unario, el operando es el de mas atras
    if tipo == "op" and val in "*+?":
        return inicio_operando(tokens, j - 1)

    # si termina en ')', hay que buscar su '(' pareja
    if tipo == ")":
        nivel = 1
        k = j - 1
        while k >= 0 and nivel > 0:
            if tokens[k][0] == ")":
                nivel = nivel + 1
            elif tokens[k][0] == "(":
                nivel = nivel - 1
            if nivel == 0:
                return k
            k = k - 1
        raise ValueError("no se encontro el '(' que abre")

    # si no, es un solo operando
    return j


def expandir(tokens):
    """
    Convierte las extensiones a los operadores basicos:
        X+  ->  X X*
        X?  ->  ( X | epsilon )
    Se recorre de izquierda a derecha, asi lo de adentro ya viene expandido.
    """
    i = 0
    while i < len(tokens):
        tipo, val = tokens[i]

        if tipo == "op" and val in "+?":
            if i == 0:
                raise ValueError("'" + val + "' sin operando a la izquierda")
            ini = inicio_operando(tokens, i - 1)
            operando = tokens[ini:i]

            if val == "+":
                nuevo = operando + operando + [("op", "*")]
            else:
                nuevo = [("(", "(")] + operando + [("op", "|"), ("lit", EPSILON), (")", ")")]

            tokens = tokens[:ini] + nuevo + tokens[i + 1:]
            i = ini + len(nuevo)
        else:
            i = i + 1

    return tokens


# ------------------------------------------- concatenacion explicita

def poner_concat(tokens):
    """
    El '.' de concatenacion viene implicito en la regex.
    Se inserta CONCAT entre A y B cuando:
        A es operando, ')' o un unario  y  B es operando o '('
    """
    salida = []
    for k in range(len(tokens)):
        if k > 0:
            ta, va = tokens[k - 1]
            tb, vb = tokens[k]
            izq_cierra = (ta == "lit") or (ta == ")") or (ta == "op" and va in "*+?")
            der_abre = (tb == "lit") or (tb == "(")
            if izq_cierra and der_abre:
                salida.append(("op", CONCAT))
        salida.append(tokens[k])
    return salida


# --------------------------------------------------- shunting yard

def shunting_yard(tokens):
    """
    Devuelve (postfix, pasos).
    postfix es una lista de tokens; pasos es la traza.
    """
    salida = []
    pila = []
    pasos = []

    def foto(lista):
        if len(lista) == 0:
            return "-"
        return " ".join(lista)

    def anotar(tok, accion):
        pasos.append((tok, accion,
                      foto([v for t, v in salida]),
                      foto([v for t, v in pila])))

    for tipo, val in tokens:

        if tipo == "lit":
            salida.append((tipo, val))
            anotar(val, "operando -> salida")

        elif tipo == "op":
            sacados = 0
            while len(pila) > 0 and pila[-1][0] == "op" and \
                    precedencia[pila[-1][1]] >= precedencia[val]:
                salida.append(pila.pop())
                sacados = sacados + 1
            pila.append((tipo, val))
            if sacados == 0:
                anotar(val, "operador -> pila")
            else:
                anotar(val, "saca " + str(sacados) + " de mayor/igual prec., luego -> pila")

        elif tipo == "(":
            pila.append((tipo, val))
            anotar(val, "( -> pila")

        elif tipo == ")":
            sacados = 0
            while len(pila) > 0 and pila[-1][0] != "(":
                salida.append(pila.pop())
                sacados = sacados + 1
            if len(pila) == 0:
                raise ValueError("parentesis ')' sin pareja")
            pila.pop()  # se descarta el '('
            anotar(val, "vacia hasta '(' (" + str(sacados) + " operadores) y descarta el par")

    while len(pila) > 0:
        tipo, val = pila.pop()
        if tipo == "(":
            raise ValueError("parentesis '(' sin cerrar")
        salida.append((tipo, val))
        anotar("fin", "vacia pila: " + val)

    if len(pasos) == 0 or pasos[-1][0] != "fin":
        anotar("fin", "pila vacia, termina")

    return salida, pasos


# --------------------------------------------------------- salida

def imprimir_pasos(pasos):
    print("  %-8s  %-52s  %s" % ("token", "accion", "salida | pila"))
    print("  " + "-" * 100)
    for tok, accion, sal, pila in pasos:
        print("  %-8s  %-52s  %s   ||   %s" % (tok, accion, sal, pila))


def procesar(expr):
    tokens = tokenizar(expr)
    revisar_parentesis(tokens)
    print("  tokens        :", " ".join([v for t, v in tokens]))

    tokens = expandir(tokens)
    print("  sin + ni ?    :", "".join([v for t, v in tokens]))

    tokens = poner_concat(tokens)
    print("  con concat    :", "".join([v for t, v in tokens]))
    print()

    postfix, pasos = shunting_yard(tokens)
    imprimir_pasos(pasos)

    texto = "".join([v for t, v in postfix])
    print()
    print("  POSTFIX  :", texto)
    print("  tokens   :", " ".join([v for t, v in postfix]))


def main():
    if len(sys.argv) > 1:
        archivo = sys.argv[1]
    else:
        archivo = "regex.txt"

    try:
        f = open(archivo, "r", encoding="utf-8")
    except FileNotFoundError:
        print("No existe el archivo:", archivo)
        return

    lineas = f.read().split("\n")
    f.close()

    print("Archivo:", archivo)
    print("Concatenacion =", CONCAT, " Epsilon =", EPSILON)
    print("=" * 104)

    for n in range(len(lineas)):
        expr = lineas[n].strip()
        if expr == "":
            continue

        print()
        print("Linea " + str(n + 1) + ": " + expr)
        print("-" * 104)
        try:
            procesar(expr)
        except ValueError as e:
            print("  ERROR:", e)
        print("=" * 104)


def a_postfix(expr):
    """Atajo: expresion infix -> string postfix. Solo para las pruebas."""
    toks = poner_concat(expandir(tokenizar(expr)))
    postfix, pasos = shunting_yard(toks)
    return "".join([v for t, v in postfix])


def aridad_ok(expr):
    """
    Revisa que el postfix este bien formado simulando una pila:
    cada operando suma 1, | y · restan 1, * no cambia.
    Al final tiene que quedar exactamente 1.
    """
    toks = poner_concat(expandir(tokenizar(expr)))
    postfix, pasos = shunting_yard(toks)
    n = 0
    for tipo, val in postfix:
        if tipo == "lit":
            n = n + 1
        elif val == "*":
            if n < 1:
                return False
        elif val == "|" or val == CONCAT:
            if n < 2:
                return False
            n = n - 1
    return n == 1


def correr_pruebas():
    # (expresion, postfix esperado)
    casos = [
        ("(a|t)c",           "at|c" + CONCAT),
        ("(a|b)*",           "ab|*"),
        ("(a*|b*)*",         "a*b*|*"),
        ("((" + EPSILON + "|a)|b*)*", EPSILON + "a|b*|*"),
        ("(a|b)*abb(a|b)*",  "ab|*a·b·b·ab|*·"),
        ("0?(1?)?0*",        "0ε|1ε|ε|·0*·"),
        # extras para forzar las conversiones de + y ?
        ("a+",               "aa*" + CONCAT),
        ("a?",               "a" + EPSILON + "|"),
        ("(ab)+",            "ab·ab·*·"),
    ]

    fallos = 0
    for expr, esperado in casos:
        obtenido = a_postfix(expr)
        if obtenido != esperado:
            fallos = fallos + 1
            print("FALLO  %-22s esperaba %-20s obtuve %s" % (expr, esperado, obtenido))

    # las 8 del archivo tienen que dar un postfix bien formado
    for linea in open("regex.txt", "r", encoding="utf-8").read().split("\n"):
        expr = linea.strip()
        if expr == "":
            continue
        if not aridad_ok(expr):
            fallos = fallos + 1
            print("ARIDAD MAL ", expr)

    # estas tienen que tronar
    errores = ["a\\", "(a", "a)", "[ae", "+a", "?b"]
    for expr in errores:
        try:
            a_postfix(expr)
            fallos = fallos + 1
            print("NO DETECTO EL ERROR ", repr(expr))
        except ValueError:
            pass

    total = len(casos) + 8 + len(errores)
    print(total - fallos, "de", total, "pruebas pasaron")


if len(sys.argv) > 1 and sys.argv[1] == "--test":
    correr_pruebas()
else:
    main()
