
from __future__ import annotations

import sys
from pathlib import Path

import pytest

# Permitir importar desde src/ sin instalar el paquete
sys.path.insert(0, str(Path(__file__).parent.parent / "src"))

from grammar import Grammar, EPSILON, EOF
from first import calcular_first
from follow import calcular_follow
from parsing_table import construir_tabla


# ─────────────────────────────────────────────────────────────────────────────
# Fixtures: gramáticas compartidas entre tests
# ─────────────────────────────────────────────────────────────────────────────

@pytest.fixture(scope="module")
def gramatica_aritmetica() -> Grammar:
    """Expresiones aritméticas con + y * (gramática del enunciado)."""
    return Grammar.from_text("""
        E  -> T E'
        E' -> + T E' | ε
        T  -> F T'
        T' -> * F T' | ε
        F  -> ( E ) | id
    """)


@pytest.fixture(scope="module")
def gramatica_booleana() -> Grammar:
    """Expresiones booleanas con or, and y not."""
    return Grammar.from_text("""
        B  -> A B'
        B' -> or A B' | ε
        A  -> C A'
        A' -> and C A' | ε
        C  -> not C | ( B ) | true | false
    """)


@pytest.fixture(scope="module")
def gramatica_sentencias() -> Grammar:
    """Lenguaje imperativo simple con asignación, print y return."""
    return Grammar.from_text("""
        P   -> SL
        SL  -> S SL | ε
        S   -> id := E ; | print ( EL ) ; | return E ;
        EL  -> E EL'
        EL' -> , E EL' | ε
        E   -> T E'
        E'  -> + T E' | - T E' | ε
        T   -> F T'
        T'  -> * F T' | / F T' | ε
        F   -> id | num | ( E )
    """)


# ─────────────────────────────────────────────────────────────────────────────
# Helpers
# ─────────────────────────────────────────────────────────────────────────────

def pipeline(gramatica: Grammar):
    """Ejecuta el pipeline completo y retorna (first, follow, tabla, es_ll1)."""
    first = calcular_first(gramatica)
    follow = calcular_follow(gramatica, first)
    tabla, es_ll1 = construir_tabla(gramatica, first, follow)
    return first, follow, tabla, es_ll1


# ─────────────────────────────────────────────────────────────────────────────
# Tests: Grammar.from_text
# ─────────────────────────────────────────────────────────────────────────────

class TestGrammarFromText:

    def test_simbolo_inicial_es_primer_lhs(self, gramatica_aritmetica):
        assert gramatica_aritmetica.start == "E"

    def test_no_terminales_detectados(self, gramatica_aritmetica):
        assert gramatica_aritmetica.non_terminals == {"E", "E'", "T", "T'", "F"}

    def test_terminales_detectados(self, gramatica_aritmetica):
        assert gramatica_aritmetica.terminals == {"(", ")", "+", "*", "id"}

    def test_epsilon_no_es_terminal(self, gramatica_aritmetica):
        assert EPSILON not in gramatica_aritmetica.terminals

    def test_texto_vacio_lanza_error(self):
        with pytest.raises(ValueError):
            Grammar.from_text("")

    def test_solo_comentarios_lanza_error(self):
        with pytest.raises(ValueError):
            Grammar.from_text("# esto es un comentario\n# otro comentario")

    def test_epsilon_escrito_como_eps(self):
        g = Grammar.from_text("A -> eps")
        assert g.productions["A"] == [[EPSILON]]

    def test_flecha_unicode_aceptada(self):
        g = Grammar.from_text("A → id")
        assert "id" in g.terminals

    def test_lhs_repetido_acumula_producciones(self):
        g = Grammar.from_text("""
            A -> x
            A -> y
        """)
        assert len(g.productions["A"]) == 2


# ─────────────────────────────────────────────────────────────────────────────
# Tests: FIRST — gramática aritmética
# ─────────────────────────────────────────────────────────────────────────────

class TestFirstAritmetica:

    def test_first_E(self, gramatica_aritmetica):
        first, *_ = pipeline(gramatica_aritmetica)
        assert first["E"] == {"(", "id"}

    def test_first_E_prima(self, gramatica_aritmetica):
        first, *_ = pipeline(gramatica_aritmetica)
        assert first["E'"] == {"+", EPSILON}

    def test_first_T(self, gramatica_aritmetica):
        first, *_ = pipeline(gramatica_aritmetica)
        assert first["T"] == {"(", "id"}

    def test_first_T_prima(self, gramatica_aritmetica):
        first, *_ = pipeline(gramatica_aritmetica)
        assert first["T'"] == {"*", EPSILON}

    def test_first_F(self, gramatica_aritmetica):
        first, *_ = pipeline(gramatica_aritmetica)
        assert first["F"] == {"(", "id"}


# ─────────────────────────────────────────────────────────────────────────────
# Tests: FOLLOW — gramática aritmética
# ─────────────────────────────────────────────────────────────────────────────

class TestFollowAritmetica:

    def test_follow_E(self, gramatica_aritmetica):
        _, follow, *_ = pipeline(gramatica_aritmetica)
        assert follow["E"] == {")", EOF}

    def test_follow_E_prima(self, gramatica_aritmetica):
        _, follow, *_ = pipeline(gramatica_aritmetica)
        assert follow["E'"] == {")", EOF}

    def test_follow_T(self, gramatica_aritmetica):
        _, follow, *_ = pipeline(gramatica_aritmetica)
        assert follow["T"] == {"+", ")", EOF}

    def test_follow_T_prima(self, gramatica_aritmetica):
        _, follow, *_ = pipeline(gramatica_aritmetica)
        assert follow["T'"] == {"+", ")", EOF}

    def test_follow_F(self, gramatica_aritmetica):
        _, follow, *_ = pipeline(gramatica_aritmetica)
        assert follow["F"] == {"*", "+", ")", EOF}

    def test_simbolo_inicial_contiene_eof(self, gramatica_aritmetica):
        _, follow, *_ = pipeline(gramatica_aritmetica)
        assert EOF in follow[gramatica_aritmetica.start]


# ─────────────────────────────────────────────────────────────────────────────
# Tests: tabla y LL(1) — gramática aritmética
# ─────────────────────────────────────────────────────────────────────────────

class TestTablaAritmetica:

    def test_es_ll1(self, gramatica_aritmetica):
        *_, es_ll1 = pipeline(gramatica_aritmetica)
        assert es_ll1 is True

    def test_entrada_E_id(self, gramatica_aritmetica):
        *_, tabla, _ = pipeline(gramatica_aritmetica)
        assert tabla[("E", "id")] == [["T", "E'"]]

    def test_entrada_E_prima_mas(self, gramatica_aritmetica):
        *_, tabla, _ = pipeline(gramatica_aritmetica)
        assert tabla[("E'", "+")] == [["+", "T", "E'"]]

    def test_entrada_E_prima_eof(self, gramatica_aritmetica):
        *_, tabla, _ = pipeline(gramatica_aritmetica)
        assert tabla[("E'", EOF)] == [[EPSILON]]

    def test_entrada_F_parentesis(self, gramatica_aritmetica):
        *_, tabla, _ = pipeline(gramatica_aritmetica)
        assert tabla[("F", "(")] == [["(", "E", ")"]]

    def test_sin_conflictos(self, gramatica_aritmetica):
        *_, tabla, _ = pipeline(gramatica_aritmetica)
        conflictos = [(k, v) for k, v in tabla.items() if len(v) > 1]
        assert conflictos == []


# ─────────────────────────────────────────────────────────────────────────────
# Tests: FIRST y FOLLOW — gramática booleana
# ─────────────────────────────────────────────────────────────────────────────

class TestBooleana:

    def test_first_B(self, gramatica_booleana):
        first, *_ = pipeline(gramatica_booleana)
        assert first["B"] == {"not", "(", "true", "false"}

    def test_first_B_prima(self, gramatica_booleana):
        first, *_ = pipeline(gramatica_booleana)
        assert first["B'"] == {"or", EPSILON}

    def test_first_A(self, gramatica_booleana):
        first, *_ = pipeline(gramatica_booleana)
        assert first["A"] == {"not", "(", "true", "false"}

    def test_first_A_prima(self, gramatica_booleana):
        first, *_ = pipeline(gramatica_booleana)
        assert first["A'"] == {"and", EPSILON}

    def test_first_C(self, gramatica_booleana):
        first, *_ = pipeline(gramatica_booleana)
        assert first["C"] == {"not", "(", "true", "false"}

    def test_follow_B(self, gramatica_booleana):
        _, follow, *_ = pipeline(gramatica_booleana)
        assert follow["B"] == {")", EOF}

    def test_follow_B_prima(self, gramatica_booleana):
        _, follow, *_ = pipeline(gramatica_booleana)
        assert follow["B'"] == {")", EOF}

    def test_es_ll1(self, gramatica_booleana):
        *_, es_ll1 = pipeline(gramatica_booleana)
        assert es_ll1 is True


# ─────────────────────────────────────────────────────────────────────────────
# Tests: FIRST, FOLLOW y LL(1) — gramática de sentencias
# ─────────────────────────────────────────────────────────────────────────────

class TestSentencias:

    def test_first_P(self, gramatica_sentencias):
        first, *_ = pipeline(gramatica_sentencias)
        assert first["P"] == {"id", "print", "return", EPSILON}

    def test_first_SL(self, gramatica_sentencias):
        first, *_ = pipeline(gramatica_sentencias)
        assert first["SL"] == {"id", "print", "return", EPSILON}

    def test_first_S(self, gramatica_sentencias):
        first, *_ = pipeline(gramatica_sentencias)
        assert first["S"] == {"id", "print", "return"}

    def test_first_F(self, gramatica_sentencias):
        first, *_ = pipeline(gramatica_sentencias)
        assert first["F"] == {"id", "num", "("}

    def test_follow_P(self, gramatica_sentencias):
        _, follow, *_ = pipeline(gramatica_sentencias)
        assert follow["P"] == {EOF}

    def test_follow_SL(self, gramatica_sentencias):
        _, follow, *_ = pipeline(gramatica_sentencias)
        assert follow["SL"] == {EOF}

    def test_follow_EL_prima(self, gramatica_sentencias):
        _, follow, *_ = pipeline(gramatica_sentencias)
        assert follow["EL'"] == {")"}

    def test_es_ll1(self, gramatica_sentencias):
        *_, es_ll1 = pipeline(gramatica_sentencias)
        assert es_ll1 is True

    def test_entrada_S_id(self, gramatica_sentencias):
        *_, tabla, _ = pipeline(gramatica_sentencias)
        assert tabla[("S", "id")] == [["id", ":=", "E", ";"]]

    def test_entrada_S_print(self, gramatica_sentencias):
        *_, tabla, _ = pipeline(gramatica_sentencias)
        assert tabla[("S", "print")] == [["print", "(", "EL", ")", ";"]]

    def test_entrada_EL_prima_coma(self, gramatica_sentencias):
        *_, tabla, _ = pipeline(gramatica_sentencias)
        assert tabla[("EL'", ",")] == [[",", "E", "EL'"]]