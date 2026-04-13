"""
Representación y análisis sintáctico de gramáticas libres de contexto.
"""
from __future__ import annotations

from dataclasses import dataclass, field
from typing import Iterator

EPSILON: str = "ε"
EOF: str = "$"


@dataclass
class Grammar:
    """
    Gramática libre de contexto inmutable.

    Atributos:
        productions:    Mapeo de cada no-terminal a su lista de lados
                        derechos, donde cada RHS es una secuencia ordenada
                        de símbolos gramaticales.
        start:          Símbolo inicial de la gramática.
        non_terminals:  Conjunto derivado de todos los símbolos del lado
                        izquierdo (no-terminales).
        terminals:      Conjunto derivado de todo símbolo que no sea
                        no-terminal ni EPSILON.
    """

    productions: dict[str, list[list[str]]]
    start: str
    non_terminals: frozenset[str] = field(init=False, compare=False)
    terminals: frozenset[str] = field(init=False, compare=False)

    def __post_init__(self) -> None:
        # Los no-terminales son exactamente las claves del diccionario
        self.non_terminals = frozenset(self.productions)

        # Los terminales son todo símbolo que aparece en algún RHS
        # pero que no es no-terminal ni épsilon
        self.terminals = frozenset(
            sym
            for rhs_list in self.productions.values()
            for rhs in rhs_list
            for sym in rhs
            if sym != EPSILON and sym not in self.productions
        )

    # ------------------------------------------------------------------
    # Predicados
    # ------------------------------------------------------------------

    def is_terminal(self, symbol: str) -> bool:
        """Retorna True si el símbolo es terminal o el marcador de fin ($)."""
        return symbol in self.terminals or symbol == EOF

    def is_non_terminal(self, symbol: str) -> bool:
        """Retorna True si el símbolo es un no-terminal de esta gramática."""
        return symbol in self.non_terminals

    # ------------------------------------------------------------------
    # Iteración
    # ------------------------------------------------------------------

    def iter_productions(self) -> Iterator[tuple[str, list[str]]]:
        """
        Genera cada par (lhs, rhs) en el orden de definición de la gramática.

        Aplana el diccionario de producciones para que los algoritmos
        de FIRST, FOLLOW y tabla sintáctica no necesiten conocer la
        estructura interna del almacenamiento.
        """
        for lhs, rhs_list in self.productions.items():
            for rhs in rhs_list:
                yield lhs, rhs

    # ------------------------------------------------------------------
    # Construcción
    # ------------------------------------------------------------------

    @classmethod
    def from_text(cls, text: str) -> Grammar:
        """
        Construye una gramática a partir de una especificación en texto plano.

        """
        productions: dict[str, list[list[str]]] = {}
        start: str | None = None

        for raw_line in text.strip().splitlines():
            line = raw_line.strip()

            # Ignorar líneas vacías y comentarios
            if not line or line.startswith("#"):
                continue

            # Normalizar la flecha de producción
            line = line.replace("→", "->")
            if "->" not in line:
                continue

            # Separar lado izquierdo y derecho
            lhs, _, rhs_raw = line.partition("->")
            lhs = lhs.strip()

            # El primer LHS válido se convierte en símbolo inicial
            if start is None:
                start = lhs

            # Procesar cada alternativa separada por '|'
            alternatives: list[list[str]] = []
            for alt in rhs_raw.split("|"):
                symbols = alt.split()

                # Una alternativa vacía representa producción épsilon
                if not symbols:
                    symbols = [EPSILON]

                # Normalizar las distintas formas de escribir épsilon
                symbols = [
                    EPSILON if s in ("eps", "epsilon", "ε") else s
                    for s in symbols
                ]
                alternatives.append(symbols)

            # Acumular producciones por si el LHS ya fue definido antes
            productions.setdefault(lhs, []).extend(alternatives)

        if start is None:
            raise ValueError("El texto no contiene ninguna producción válida.")

        return cls(productions=productions, start=start)

    # ------------------------------------------------------------------
    # Representación
    # ------------------------------------------------------------------

    def __str__(self) -> str:
        """Muestra la gramática en formato legible para el usuario."""
        lines: list[str] = []
        for lhs, rhs_list in self.productions.items():
            alts = " | ".join(" ".join(rhs) for rhs in rhs_list)
            lines.append(f"  {lhs} -> {alts}")
        return "\n".join(lines)