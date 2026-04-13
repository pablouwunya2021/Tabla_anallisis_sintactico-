"""
Construcción de la tabla de análisis sintáctico predictivo LL(1).
"""
from __future__ import annotations

from grammar import Grammar, EPSILON, EOF
from first import first_de_secuencia


def construir_tabla(
    gramatica: Grammar,
    first: dict[str, set[str]],
    follow: dict[str, set[str]],
) -> tuple[dict[tuple[str, str], list[list[str]]], bool]:
    """
    Construye la tabla de análisis sintáctico predictivo.

    """
    tabla: dict[tuple[str, str], list[list[str]]] = {}

    for lhs, rhs in gramatica.iter_productions():
        first_rhs = first_de_secuencia(rhs, first)

        for terminal in first_rhs - {EPSILON}:
            tabla.setdefault((lhs, terminal), []).append(rhs)

        if EPSILON in first_rhs:
            for terminal in follow[lhs]:
                tabla.setdefault((lhs, terminal), []).append(rhs)

    es_ll1 = all(len(producciones) == 1 for producciones in tabla.values())
    return tabla, es_ll1


def formatear_tabla(
    gramatica: Grammar,
    tabla: dict[tuple[str, str], list[list[str]]],
    es_ll1: bool,
) -> str:
    """
    Genera la tabla de análisis como texto legible en formato de cuadrícula.

    """
    terminales = sorted(gramatica.terminals) + [EOF]
    no_terminales = list(gramatica.productions)

    ancho_celda = max(
        max(
            (len(f"{lhs}->{' '.join(rhs)}") for (lhs, _), prods in tabla.items() for rhs in prods),
            default=4,
        ),
        8,
    )
    ancho_nt = max(len(nt) for nt in no_terminales) + 2

    encabezado = f"{'':>{ancho_nt}} | " + " | ".join(
        f"{t:^{ancho_celda}}" for t in terminales
    )
    separador = "-" * len(encabezado)
    lineas = [separador, encabezado, separador]

    for nt in no_terminales:
        celdas = []
        for t in terminales:
            prods = tabla.get((nt, t), [])
            if not prods:
                celdas.append(f"{'':^{ancho_celda}}")
            elif len(prods) == 1:
                entrada = f"{nt}->{' '.join(prods[0])}"
                celdas.append(f"{entrada:^{ancho_celda}}")
            else:
                celdas.append(f"{'CONFLICTO':^{ancho_celda}}")
        lineas.append(f"{nt:>{ancho_nt}} | " + " | ".join(celdas))

    lineas.append(separador)
    lineas.append("LL(1): SÍ" if es_ll1 else "LL(1): NO — se detectaron conflictos")

    if not es_ll1:
        lineas.append("\nConflictos detectados:")
        for (nt, t), prods in sorted(tabla.items()):
            if len(prods) > 1:
                lineas.append(f"  [{nt}, {t}]:")
                for prod in prods:
                    lineas.append(f"    {nt} -> {' '.join(prod)}")

    return "\n".join(lineas)