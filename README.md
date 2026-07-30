# Laboratorio 2 — Teoría de la Computación

**Fatima Navarro — 24044**
Universidad del Valle de Guatemala

---

## Video

Ejecución de los programas de los Problemas 2 y 3:

**[pegar aquí el link de YouTube (no listado)]**

---

## Organización del repositorio

Esta branch (`main`) es solo el índice. El código y las soluciones están cada
uno en su propia branch:

| Branch | Problema | Peso | Contenido |
|---|---|---|---|
| [`problema1`](../../tree/problema1) | Expresiones regulares a AFD | 25% | Procedimiento a mano en PDF |
| [`problema2`](../../tree/problema2) | Balanceo de expresiones | 25% | `balanceo.py` |
| [`problema3`](../../tree/problema3) | Algoritmo de Shunting Yard | 50% | `shunting_yard.py` |

---

## Problema 1 — Expresiones regulares a AFD

Para cada una de las ocho expresiones: construcción del AFN por el método de
Thompson, tabla de transiciones con la cerradura épsilon, conversión a AFD por
construcción de subconjuntos, y diagrama del autómata resultante.

```bash
git switch problema1
```

---

## Problema 2 — Balanceo de expresiones

Verificador de balanceo de paréntesis, corchetes y llaves usando una pila.
Lee un archivo de texto y procesa cada línea, mostrando la traza completa de
la pila carácter por carácter.

```bash
git switch problema2

python3 balanceo.py                  # usa expresiones.txt
python3 balanceo.py otro_archivo.txt # el archivo se puede pasar por argumento
python3 balanceo.py --test           # batería de pruebas
```

Salida esperada: `Total: 3 de 5 balanceadas` y `20 de 20 casos pasaron`.

El balanceo no es un lenguaje regular sino libre de contexto, por eso se
necesita una pila y no basta un autómata finito. La pila guarda cada símbolo
junto con su posición, lo que permite señalar exactamente dónde está el error.

Detecta cuatro tipos de problema: cierre sin apertura previa, cierre que no
coincide con el tope (`([)]`), aperturas que nunca se cierran, y un `\`
colgante al final.

---

## Problema 3 — Shunting Yard

Conversión de expresiones regulares de notación infix a postfix, mostrando
todos los pasos de la cola de salida y la pila de operadores.

```bash
git switch problema3

python3 shunting_yard.py             # usa regex.txt
python3 shunting_yard.py otro.txt
python3 shunting_yard.py --test      # batería de pruebas
```

Salida esperada: las 8 expresiones convertidas y `23 de 23 pruebas pasaron`.

Tres adaptaciones sobre el algoritmo clásico:

1. **Concatenación explícita.** En regex la concatenación es implícita (`abb`),
   hay que insertarla antes de correr el algoritmo. Se usa `·` (U+00B7) y no
   `.`, porque en la expresión (h) el punto es un carácter literal.

2. **Verificador de escapes.** Un `\` hace que el siguiente carácter sea
   siempre un operando, aunque sea un metacarácter. Las clases `[ae03]` se
   tratan como un solo operando.

3. **Conversión de extensiones.** `X+` se reescribe como `X X*` y `X?` como
   `(X | ε)`, dejando solo los operadores básicos.

---

## Requisitos

Python 3.10 o superior. Sin dependencias externas.

---

## Notas sobre el enunciado

**Llaves en las expresiones del Problema 2.** En el PDF las expresiones (c),
(d) y (e) aparecen como `)1,2`, `.com5,30` y `.)10,20)`. Se asumió que las
llaves se perdieron al generar el documento y se interpretaron como `{1,2}`,
`{5,30}` y `{10,20}`.

**Inciso (g) del Problema 1.** En
`if\([ae]+\)\{[ei]+\}(\n(else\{[jl]+}))?` el último `}` no viene escapado, a
diferencia de las llaves anteriores del mismo patrón (`\{[ei]+\}`). Se trató
como error de tipeo del enunciado. Para el Shunting Yard es indistinto, ya que
las llaves no son operadores, pero sí afecta la construcción del AFN.
