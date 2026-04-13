# First, Follow & Tabla de Análisis Sintáctico LL(1)

Implementación de los algoritmos FIRST, FOLLOW y construcción de tabla
de análisis sintáctico predictivo para gramáticas libres de contexto arbitrarias.

Desarrollado para el curso **Diseño de Lenguajes de Programación** — Abril 2026.

---

## Estructura del proyecto

```
first-follow-parser/
├── src/
│   ├── grammar.py          # Representación y parser de gramáticas
│   ├── first.py            # Cálculo de conjuntos FIRST
│   ├── follow.py           # Cálculo de conjuntos FOLLOW
│   ├── parsing_table.py    # Construcción de la tabla LL(1)
│   └── main.py             # Punto de entrada
├── grammars/
│   ├── arithmetic.txt      # Expresiones aritméticas
│   ├── boolean.txt         # Expresiones booleanas
│   └── statements.txt      # Lenguaje de sentencias simple
├── tests/
│   └── test_all.py         # Suite de pruebas con pytest
└── README.md
```

---

## Requisitos

- Python 3.10 o superior
- pytest (solo para ejecutar las pruebas)

```bash
pip install pytest
```

No se requieren dependencias externas adicionales.

---

## Uso

### Procesar todas las gramáticas del directorio `grammars/`

```bash
cd src
python main.py
```

### Procesar un archivo específico

```bash
python main.py ../grammars/arithmetic.txt
```

### Procesar múltiples archivos

```bash
python main.py ../grammars/arithmetic.txt ../grammars/boolean.txt
```

### Ejecutar las pruebas

```bash
cd ..
python -m pytest tests/test_all.py -v
```

---

## Formato de gramáticas

Las gramáticas se especifican en archivos `.txt` con el siguiente formato:

```
# Esto es un comentario
E  -> T E'
E' -> + T E' | ε
T  -> F T'
T' -> * F T' | ε
F  -> ( E ) | id
```

Reglas del formato:
- Una producción por línea; alternativas separadas por `|`
- El LHS de la primera regla válida se toma como símbolo inicial
- El épsilon puede escribirse como `ε`, `eps` o `epsilon`
- Se aceptan tanto `->` como `→` como símbolo de producción
- Varias líneas pueden compartir el mismo LHS

---

## Gramáticas incluidas

### 1. Expresiones aritméticas (`arithmetic.txt`)

```
E  -> T E'
E' -> + T E' | ε
T  -> F T'
T' -> * F T' | ε
F  -> ( E ) | id
```

Gramática clásica de expresiones con `+` y `*`. Resuelve la precedencia de
operadores codificándola en la jerarquía de no-terminales: `E` maneja suma,
`T` maneja multiplicación y `F` maneja los factores atómicos. La recursión
derecha en `E'` y `T'` elimina la recursión izquierda original.

**¿Es LL(1)?** Sí.

| No-terminal | FIRST              | FOLLOW             |
|-------------|--------------------|--------------------|
| E           | `(`, `id`          | `)`, `$`           |
| E'          | `+`, `ε`           | `)`, `$`           |
| T           | `(`, `id`          | `+`, `)`, `$`      |
| T'          | `*`, `ε`           | `+`, `)`, `$`      |
| F           | `(`, `id`          | `*`, `+`, `)`, `$` |

---

### 2. Expresiones booleanas (`boolean.txt`)

```
B  -> A B'
B' -> or A B' | ε
A  -> C A'
A' -> and C A' | ε
C  -> not C | ( B ) | true | false
```

Modela expresiones booleanas con tres niveles de precedencia: `or` (menor),
`and` (medio) y `not` (mayor). Fue elegida porque extiende el mismo patrón
de la gramática aritmética a un dominio diferente, demostrando que la técnica
de eliminación de recursión izquierda y factorización es general. Incluye un
operador unario prefijo (`not`) además de los binarios, lo que agrega
complejidad al cálculo de FIRST de `C`.

**¿Es LL(1)?** Sí.

| No-terminal | FIRST                       | FOLLOW                |
|-------------|-----------------------------|-----------------------|
| B           | `not`, `(`, `true`, `false` | `)`, `$`              |
| B'          | `or`, `ε`                   | `)`, `$`              |
| A           | `not`, `(`, `true`, `false` | `or`, `)`, `$`        |
| A'          | `and`, `ε`                  | `or`, `)`, `$`        |
| C           | `not`, `(`, `true`, `false` | `and`, `or`, `)`, `$` |

---

### 3. Lenguaje de sentencias simple (`statements.txt`)

```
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
```

Modela un lenguaje imperativo mínimo con tres tipos de sentencias:
asignación, impresión con lista de argumentos y retorno. Fue elegida porque
embebe las expresiones aritméticas como sub-lenguaje dentro de un contexto
de sentencias real, lo que eleva la complejidad a 11 no-terminales e
introduce el patrón de listas separadas por comas (`EL`, `EL'`). Este patrón
es frecuente en lenguajes reales (listas de argumentos, declaraciones de
variables) y permite verificar que el FOLLOW de `EL'` = `{)}` se calcula
correctamente sin generar conflictos.

**¿Es LL(1)?** Sí.

| No-terminal | FIRST                        | FOLLOW                              |
|-------------|------------------------------|-------------------------------------|
| P           | `id`, `print`, `return`, `ε` | `$`                                 |
| SL          | `id`, `print`, `return`, `ε` | `$`                                 |
| S           | `id`, `print`, `return`      | `id`, `print`, `return`, `$`        |
| EL          | `id`, `num`, `(`             | `)`                                 |
| EL'         | `,`, `ε`                     | `)`                                 |
| E           | `id`, `num`, `(`             | `;`, `,`, `)`                       |
| E'          | `+`, `-`, `ε`                | `;`, `,`, `)`                       |
| T           | `id`, `num`, `(`             | `+`, `-`, `;`, `,`, `)`             |
| T'          | `*`, `/`, `ε`                | `+`, `-`, `;`, `,`, `)`             |
| F           | `id`, `num`, `(`             | `*`, `/`, `+`, `-`, `;`, `,`, `)`   |

---

## Descripción de los algoritmos

### FIRST

Algoritmo de punto fijo que inicializa `FIRST(t) = {t}` para cada terminal
y `FIRST(A) = {}` para cada no-terminal, luego itera actualizando los
conjuntos hasta que ninguno cambie. Para una secuencia de símbolos, recorre
de izquierda a derecha agregando terminales y avanzando solo si el símbolo
actual puede derivar `ε`.

### FOLLOW

Depende de los conjuntos FIRST previamente calculados. Inicializa
`FOLLOW(S) = {$}` para el símbolo inicial e itera propagando: para cada
aparición de un no-terminal `A` en un RHS, agrega `FIRST(sufijo) − {ε}`
a `FOLLOW(A)` y, si el sufijo puede derivar `ε`, propaga `FOLLOW(lhs)`.

### Tabla LL(1)

Para cada producción `A -> α`: agrega `A -> α` en `[A, a]` para cada
terminal `a` en `FIRST(α)`. Si `ε ∈ FIRST(α)`, agrega `A -> α` en `[A, b]`
para cada terminal `b` en `FOLLOW(A)`. Un conflicto ocurre cuando alguna
celda acumula más de una producción.

---

## Resultados del análisis LL(1)

| Gramática               | No-terminales | Terminales | ¿Es LL(1)? |
|-------------------------|:-------------:|:----------:|:----------:|
| Expresiones aritméticas |       5       |     5      |   ✅ Sí    |
| Expresiones booleanas   |       5       |     6      |   ✅ Sí    |
| Lenguaje de sentencias  |      10       |     10     |   ✅ Sí    |
