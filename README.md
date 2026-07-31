Shunting Yard - lo inventó Dijkstra en 1961 para el primer compilador de ALGOL 60. Convierte una expresión de infix (como la escribimos) a postfix (como la ejecuta una máquina de pila).

Usa dos cosas: una cola de salida y una pila de operadores.

Cuatro reglas, se lee de izquierda a derecha:

Operando → sale de una a la salida
Operador → mientras el tope de la pila tenga precedencia mayor o igual, sacarlo; después empujar este
( → a la pila, funciona como barrera
) → sacar todo hasta topar con el ( y descartar el par

Al final se vacía la pila.

Por qué funciona: un operando ya sabe dónde va, así que sale de inmediato. Un operador no, porque puede que el siguiente se le adelante. En a+b*c el + tiene que esperar; en a*b+c no. Los paréntesis nunca salen: en postfix el orden ya dice cómo se agrupa.

Es O(n): cada token se toca una vez.

Para regex hay que agregarle tres cosas:

1. La concatenación no está escrita (abb tiene dos), hay que insertarla — con ·, no con ., porque el punto a veces es literal
2. El \ hace que el siguiente carácter sea literal aunque sea metacarácter
3. X+ se convierte en X X* y X? en (X|ε)

El nombre viene de que un shunting yard es un patio de maniobras: los operandos siguen de largo y los operadores se estacionan en una vía muerta hasta que les toca.
