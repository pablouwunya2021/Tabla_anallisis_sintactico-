"""
Cálculo de los conjuntos FIRST para gramáticas libres de contexto.
"""
from __future__ import annotations

from grammar import Grammar, EPSILON


def calcular_first(gramatica: Grammar) -> dict[str, set[str]]:
    """
    Calcula FIRST(X) para cada símbolo X de la gramática.


    """
    # Inicializar FIRST vacío para cada no-terminal
    first: dict[str, set[str]] = {nt: set() for nt in gramatica.non_terminals}

    # FIRST de un terminal es él mismo; FIRST de ε es {ε}
    for t in gramatica.terminals:
        first[t] = {t}
    first[EPSILON] = {EPSILON}

    # Iterar hasta punto fijo
    hubo_cambio = True
    while hubo_cambio:
        hubo_cambio = False

        for lhs, rhs in gramatica.iter_productions():
            antes = len(first[lhs])

            # Agregar al FIRST del LHS lo que deriva la secuencia RHS
            first[lhs] |= first_de_secuencia(rhs, first)

            # Si el conjunto creció, todavía no hemos llegado al punto fijo
            if len(first[lhs]) > antes:
                hubo_cambio = True

    return first


def first_de_secuencia(simbolos: list[str], first: dict[str, set[str]]) -> set[str]:
    """
    Calcula FIRST para una secuencia arbitraria de símbolos gramaticales.

    """
    resultado: set[str] = set()

    for simbolo in simbolos:
        # Obtener FIRST del símbolo actual
        # Si no está en la tabla (caso raro), tratarlo como terminal
        first_simbolo = first.get(simbolo, {simbolo})

        # Agregar todo excepto ε al resultado parcial
        resultado |= first_simbolo - {EPSILON}

        # Si el símbolo actual NO puede derivar ε, la secuencia tampoco puede
        # → detenemos el recorrido aquí
        if EPSILON not in first_simbolo:
            return resultado

    # Si llegamos al final, todos los símbolos pueden derivar ε
    resultado.add(EPSILON)
    return resultado