"""
Punto de entrada: orquesta el cálculo de FIRST, FOLLOW y la tabla
de análisis sintáctico predictivo para una o más gramáticas.

"""
from __future__ import annotations

import sys
from pathlib import Path

from grammar import Grammar
from first import calcular_first
from follow import calcular_follow
from parsing_table import construir_tabla, formatear_tabla


DIRECTORIO_GRAMATICAS = Path(__file__).parent.parent / "grammars"


def analizar(texto: str, etiqueta: str = "") -> None:
    """
    Ejecuta el pipeline completo sobre una gramática en texto plano
    e imprime los resultados en consola.

    """
    gramatica = Grammar.from_text(texto)
    first = calcular_first(gramatica)
    follow = calcular_follow(gramatica, first)
    tabla, es_ll1 = construir_tabla(gramatica, first, follow)

    # Encabezado de sección
    print(f"\n{'=' * 60}")
    if etiqueta:
        print(f"  {etiqueta}")
        print(f"{'=' * 60}")

    # Gramática
    print("\nGramática:")
    print(gramatica)

    # Conjuntos FIRST
    print("\nConjuntos FIRST:")
    for nt in gramatica.productions:
        simbolos = ", ".join(sorted(first[nt]))
        print(f"  FIRST({nt}) = {{ {simbolos} }}")

    # Conjuntos FOLLOW
    print("\nConjuntos FOLLOW:")
    for nt in gramatica.productions:
        simbolos = ", ".join(sorted(follow[nt]))
        print(f"  FOLLOW({nt}) = {{ {simbolos} }}")

    # Tabla de análisis sintáctico
    print("\nTabla de análisis sintáctico:")
    print(formatear_tabla(gramatica, tabla, es_ll1))


def main() -> None:
    """
    Determina las gramáticas a procesar y delega en analizar().

    """
    if len(sys.argv) > 1:
        # Modo explícito: archivos indicados por el usuario
        for ruta_str in sys.argv[1:]:
            ruta = Path(ruta_str)
            if not ruta.exists():
                print(f"[ERROR] Archivo no encontrado: {ruta}", file=sys.stderr)
                continue
            analizar(ruta.read_text(encoding="utf-8"), etiqueta=ruta.name)
    else:
        # Modo automático: todos los .txt en grammars/
        if not DIRECTORIO_GRAMATICAS.exists():
            print(
                "[ERROR] No se encontró el directorio 'grammars/'. "
                "Pasa rutas de archivo como argumentos o crea el directorio.",
                file=sys.stderr,
            )
            sys.exit(1)

        archivos = sorted(DIRECTORIO_GRAMATICAS.glob("*.txt"))
        if not archivos:
            print(
                "[ERROR] El directorio 'grammars/' no contiene archivos .txt.",
                file=sys.stderr,
            )
            sys.exit(1)

        for archivo in archivos:
            analizar(archivo.read_text(encoding="utf-8"), etiqueta=archivo.name)


if __name__ == "__main__":
    main()