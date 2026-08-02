# Laboratorio 2 - Problema 3
# Algoritmo de Shunting Yard para expresiones regulares
# Teoria de la Computacion
#
# Sigue el pseudocodigo dado en clase:
#   getPrecedence(c)
#   formatRegEx(regex)
#   infixToPostfix(regex)

import sys

CONCAT = "\u00b7"   # operador de concatenacion (punto medio)
EPSILON = "\u03b5"  # epsilon

# Precedencias del pseudocodigo. El '(' vale 1 para que el while
# de infixToPostfix se detenga solo al toparlo, sin chequeo aparte.
PRECEDENCIA = {
    "(": 1,
    "|": 2,
    CONCAT: 3,
    "?": 4,
    "*": 4,
    "+": 4,
    "^": 5,
}

TODOS_OPERADORES = ["|", "?", "+", "*", "^"]
OPERADORES_BINARIOS = ["^", "|"]


def getPrecedence(c):
    """Precedencia de un token. Los operandos valen 0 (no son operadores)."""
    if c in PRECEDENCIA:
        return PRECEDENCIA[c]
    return 0


# ------------------------------------------------------- tokenizar

def tokenizar(expr):
    """
    Parte la expresion en tokens. Cada token es (tipo, valor):
      "lit" -> operando (letra, digito, clase [..], caracter escapado)
      "op"  -> operador  | * + ? ^
      "("   -> apertura
      ")"   -> cierre

    Esto es lo que el pseudocodigo no cubre: el '.' de la expresion (h)
    es un caracter literal, no el operador de concatenacion, y los
    caracteres escapados con \\ tampoco son estructura.
    """
    tokens = []
    i = 0
    while i < len(expr):
        c = expr[i]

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

        # ---- clase de caracteres: un solo operando ----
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
        elif c in TODOS_OPERADORES:
            tokens.append(("op", c))
        else:
            # cualquier otra cosa es literal, incluido el '.'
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


# ------------------------------------------- expandir + y ?

def inicio_operando(tokens, j):
    """
    tokens[j] es el ultimo token de un operando.
    Devuelve el indice donde ese operando empieza.
    """
    tipo, val = tokens[j]

    # si termina en un unario, el operando esta mas atras
    if tipo == "op" and val in "*+?":
        return inicio_operando(tokens, j - 1)

    # si termina en ')', buscar su '(' pareja contando niveles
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

    return j


def expandirExtensiones(tokens):
    """
    Convierte las extensiones a los operadores basicos:
        X+  ->  X X*
        X?  ->  ( X | epsilon )
    Se recorre de izquierda a derecha, asi lo de adentro ya viene
    expandido cuando se llega a lo de afuera.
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


# ------------------------------------------------- formatRegEx

def formatRegEx(tokens):
    """
    Inserta el operador de concatenacion, que en las expresiones
    regulares viene implicito.

    Version del pseudocodigo, adaptada a tokens en vez de caracteres:
    se pone el operador entre c1 y c2 cuando
        c1 no es '('  y  c2 no es ')'  y
        c2 no es operador  y  c1 no es operador binario
    """
    res = []
    for i in range(len(tokens)):
        c1 = tokens[i]
        res.append(c1)

        if i + 1 < len(tokens):
            c2 = tokens[i + 1]

            c1_es_apertura = (c1[0] == "(")
            c2_es_cierre = (c2[0] == ")")
            c2_es_operador = (c2[0] == "op" and c2[1] in TODOS_OPERADORES)
            c1_es_binario = (c1[0] == "op" and c1[1] in OPERADORES_BINARIOS)

            if (not c1_es_apertura and not c2_es_cierre
                    and not c2_es_operador and not c1_es_binario):
                res.append(("op", CONCAT))

    return res


# ---------------------------------------------- infixToPostfix

def infixToPostfix(tokens):
    """
    Shunting Yard. Devuelve (postfix, pasos).
    postfix es una lista de tokens; pasos es la traza de la ejecucion.
    """
    postfix = []
    pila = []
    pasos = []

    def foto(lista):
        if len(lista) == 0:
            return "-"
        return " ".join(lista)

    def anotar(tok, accion):
        pasos.append((tok, accion,
                      foto([v for t, v in postfix]),
                      foto([v for t, v in pila])))

    for tipo, val in tokens:

        if tipo == "(":
            pila.append((tipo, val))
            anotar(val, "( -> pila")

        elif tipo == ")":
            sacados = 0
            while len(pila) > 0 and pila[-1][1] != "(":
                postfix.append(pila.pop())
                sacados = sacados + 1
            if len(pila) == 0:
                raise ValueError("parentesis ')' sin pareja")
            pila.pop()  # se descarta el '('
            anotar(val, "vacia hasta '(' (" + str(sacados) + " operadores) y descarta el par")

        elif tipo == "op":
            # el '(' tiene precedencia 1, la mas baja de todas,
            # asi que el while se detiene solo al toparlo
            sacados = 0
            while len(pila) > 0:
                tope = pila[-1][1]
                if getPrecedence(tope) >= getPrecedence(val):
                    postfix.append(pila.pop())
                    sacados = sacados + 1
                else:
                    break
            pila.append((tipo, val))
            if sacados == 0:
                anotar(val, "operador -> pila")
            else:
                anotar(val, "saca " + str(sacados) + " de mayor/igual prec., luego -> pila")

        else:
            postfix.append((tipo, val))
            anotar(val, "operando -> postfix")

    while len(pila) > 0:
        tipo, val = pila.pop()
        if val == "(":
            raise ValueError("parentesis '(' sin cerrar")
        postfix.append((tipo, val))
        anotar("fin", "vacia pila: " + val)

    if len(pasos) == 0 or pasos[-1][0] != "fin":
        anotar("fin", "pila vacia, termina")

    return postfix, pasos


# --------------------------------------------------------- salida

def imprimir_pasos(pasos):
    print("  %-8s  %-52s  %s" % ("token", "accion", "postfix | pila"))
    print("  " + "-" * 100)
    for tok, accion, sal, pila in pasos:
        print("  %-8s  %-52s  %s   ||   %s" % (tok, accion, sal, pila))


def procesar(expr):
    tokens = tokenizar(expr)
    revisar_parentesis(tokens)
    print("  tokens        :", " ".join([v for t, v in tokens]))

    tokens = expandirExtensiones(tokens)
    print("  sin + ni ?    :", "".join([v for t, v in tokens]))

    tokens = formatRegEx(tokens)
    print("  con concat    :", "".join([v for t, v in tokens]))
    print()

    postfix, pasos = infixToPostfix(tokens)
    imprimir_pasos(pasos)

    print()
    print("  POSTFIX  :", "".join([v for t, v in postfix]))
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


# ----------------------------------------------------- pruebas

def a_postfix(expr):
    """Atajo: expresion infix -> string postfix."""
    toks = formatRegEx(expandirExtensiones(tokenizar(expr)))
    postfix, pasos = infixToPostfix(toks)
    return "".join([v for t, v in postfix])


def aridad_ok(expr):
    """
    Revisa que el postfix este bien formado simulando una pila:
    cada operando suma 1, | y CONCAT restan 1, * no cambia.
    Al final tiene que quedar exactamente 1.
    """
    toks = formatRegEx(expandirExtensiones(tokenizar(expr)))
    postfix, pasos = infixToPostfix(toks)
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
        ("(a|b)*abb(a|b)*",  "ab|*a" + CONCAT + "b" + CONCAT + "b" + CONCAT + "ab|*" + CONCAT),
        # extras para forzar las conversiones de + y ?
        ("a+",               "aa*" + CONCAT),
        ("a?",               "a" + EPSILON + "|"),
        ("(ab)+",            "ab" + CONCAT + "ab" + CONCAT + "*" + CONCAT),
    ]

    fallos = 0
    for expr, esperado in casos:
        obtenido = a_postfix(expr)
        if obtenido != esperado:
            fallos = fallos + 1
            print("FALLO  %-22s esperaba %-20s obtuve %s" % (expr, esperado, obtenido))

    # las 8 del archivo tienen que dar un postfix bien formado
    n_arch = 0
    for linea in open("regex.txt", "r", encoding="utf-8").read().split("\n"):
        expr = linea.strip()
        if expr == "":
            continue
        n_arch = n_arch + 1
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

    total = len(casos) + n_arch + len(errores)
    print(total - fallos, "de", total, "pruebas pasaron")


if len(sys.argv) > 1 and sys.argv[1] == "--test":
    correr_pruebas()
else:
    main()
