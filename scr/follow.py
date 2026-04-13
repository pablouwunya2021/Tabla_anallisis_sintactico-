"""
Cálculo de los conjuntos FOLLOW para gramáticas libres de contexto.
"""
from __future__ import annotations

from grammar import Grammar, EPSILON, EOF
from first import calcular_first, first_de_secuencia


def calcular_follow(
    gramatica: Grammar,
    first: dict[str, set[str]],
) -> dict[str, set[str]]:
    """
    Calcula FOLLOW(A) para cada no-terminal A de la gramática.

 
    """
    # Inicializar FOLLOW vacío para cada no-terminal
    follow: dict[str, set[str]] = {nt: set() for nt in gramatica.non_terminals}

    # Regla base: $ pertenece al FOLLOW del símbolo inicial
    follow[gramatica.start].add(EOF)

    # Iterar hasta punto fijo
    hubo_cambio = True
    while hubo_cambio:
        hubo_cambio = False

        for lhs, rhs in gramatica.iter_productions():
            for i, simbolo in enumerate(rhs):

                # Solo nos interesan los no-terminales dentro del RHS
                if not gramatica.is_non_terminal(simbolo):
                    continue

                antes = len(follow[simbolo])

                # El sufijo es todo lo que viene después del símbolo actual
                sufijo = rhs[i + 1:]
                first_sufijo = first_de_secuencia(sufijo, first)

                # Regla 1: los terminales de FIRST(sufijo) van a FOLLOW(símbolo)
                follow[simbolo] |= first_sufijo - {EPSILON}

                # Regla 2 y 3: si el sufijo puede derivar ε (o está vacío),
                # todo FOLLOW(lhs) se propaga a FOLLOW(símbolo)
                if EPSILON in first_sufijo or not sufijo:
                    follow[simbolo] |= follow[lhs]

                # Verificar si el conjunto creció para continuar iterando
                if len(follow[simbolo]) > antes:
                    hubo_cambio = True

    return follow