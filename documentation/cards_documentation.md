# Cards — Documentación de API

> **Estado:** ✅ Capa terminada y probada
> **Fecha:** 2026-06-02

---

## Endpoints

### `GET /api/v1/cards/search` — Búsqueda unificada

Buscar y filtrar cards con todos los parámetros opcionales vía **query string**.

```bash
# Búsqueda por texto (sin acentos)
curl -s "http://localhost:8000/api/v1/cards/search?q=expresiones" | jq .

# Filtro por dificultad
curl -s "http://localhost:8000/api/v1/cards/search?difficulty=Hard" | jq .

# Filtro por tipo de pregunta
curl -s "http://localhost:8000/api/v1/cards/search?question_type=Boolean" | jq .

# Filtro por tema
curl -s "http://localhost:8000/api/v1/cards/search?topic_id=5" | jq .

# Filtro por documento fuente
curl -s "http://localhost:8000/api/v1/cards/search?data_source_id=3" | jq .

# Todo junto (búsqueda + dificultad + tema)
curl -s "http://localhost:8000/api/v1/cards/search?q=derivada&difficulty=Hard&topic_id=5" | jq .
```

**Query params disponibles:**

| Parámetro | Tipo | Validación | Descripción |
|-----------|------|------------|-------------|
| `q` | string | min 1 char | Búsqueda parcial en la pregunta (sin acentos) |
| `difficulty` | string | `Easy`, `Medium`, `Hard` | Filtrar por dificultad |
| `question_type` | string | `Multiple`, `Boolean` | Filtrar por tipo de pregunta |
| `topic_id` | int | >0 | Filtrar por tema |
| `data_source_id` | int | >0 | Filtrar por documento fuente |
| `page` | int | ≥1, default 1 | Número de página |

**Comportamiento:**
- Todos los parámetros son **opcionales**. Si no se envía ninguno, retorna todas las cards paginadas.
- La búsqueda por texto (`q`) es **insensible a acentos**: "matematicas" encuentra "matemáticas".
- Si no hay resultados, retorna `{"cards": [], "meta": {}}`.

---

### `GET /api/v1/cards/{id}` — Detalle por ID

Obtener una carta específica.

```bash
curl -s -X GET "http://localhost:8000/api/v1/cards/1" | jq .
```

**Reglas:**
- `id` requerido (>0)

---

### `GET /api/v1/cards/list/data-source/{data_source_id}/page/{page}` — Listar por documento

Listar cards paginadas por documento fuente (8 por página). Parámetros por **ruta**.

```bash
curl -s -X GET "http://localhost:8000/api/v1/cards/list/data-source/1/page/1" | jq .
```

**Reglas:**
- `data_source_id` requerido (>0)
- `page` requerido (≥1, default 1)

---

## DTOs de entrada

| DTO | Campo | Tipo | Validación |
|-----|-------|------|------------|
| `CardIdDTO` | `id` | int | >0 |
| `CardListByDataSourceDTO` | `data_source_id` | int | >0 |
| | `page` | int | ≥1, default 1 |
| `CardSearchDTO` | `q` | Optional[str] | min 1 char |
| | `difficulty` | Optional[str] | regex: `^(Easy\|Medium\|Hard)$` |
| | `question_type` | Optional[str] | regex: `^(Multiple\|Boolean)$` |
| | `topic_id` | Optional[int] | >0 |
| | `data_source_id` | Optional[int] | >0 |
| | `page` | int | ≥1, default 1 |

## DTO de salida — `CardResponseDTO`

```json
{
  "id": 1,
  "topic_id": 3,
  "data_source_id": 1,
  "question": "¿Cuál es la derivada de x²?",
  "difficulty": "Medium",
  "question_type": "Multiple",
  "data": {
    "answer": 0,
    "options": ["2x", "x", "2", "x²/2"],
    "pista": "Regla de potencias",
    "feedback": "La derivada de xⁿ es n·xⁿ⁻¹"
  },
  "created_at": "2026-05-25T18:15:06.728980Z"
}
```

> El campo `data` es un JSON que contiene `answer`, `options`, `pista` y `feedback` generados por la IA.

---

## Arquitectura de la capa

| Capa | Responsabilidad |
|------|----------------|
| **Controller** (`src/controllers/card.py`) | Valida entrada y retorna respuesta |
| **Service** (`src/services/classes/card_service.py`) | Orquesta: llama al repository y convierte entidades → DTOs |
| **Repository** (`src/repositories/classes/card_repository.py`) | Paginación, búsqueda y toda la lógica de persistencia |
| **DTOs** (`src/dto/card_dtos.py`) | Validación de entrada/salida con Pydantic |

## Detalles técnicos de búsqueda

La búsqueda por texto (`q`) usa una estrategia de doble normalización para ser insensible a acentos:

1. **Python** normaliza el término buscado con `str.maketrans()` reemplazando caracteres acentuados por su versión sin acento.
2. **PostgreSQL** normaliza la columna `question` con `translate()` antes del `ILIKE`.

Esto permite que:
- `"expresiones"` → encuentre `"expresiones"`, `"expresión"`, etc.
- `"matematicas"` → encuentre `"matemáticas"`
- `"cancion"` → encuentre `"canción"`

## Pruebas realizadas

- ✅ Búsqueda por texto (`/search?q=expresiones`)
- ✅ Filtro por dificultad (`/search?difficulty=Hard`)
- ✅ Filtro por tipo (`/search?question_type=Boolean`)
- ✅ Filtro por tema (`/search?topic_id=5`)
- ✅ Filtro por data source (`/search?data_source_id=3`)
- ✅ Filtros combinados (`/search?q=derivada&difficulty=Hard&topic_id=5`)
- ✅ Búsqueda sin acentos (`/search?q=expresiones` encuentra `expresiones`)
- ✅ Sin resultados retorna array vacío, no error
- ✅ Listado por data source (`/list/data-source/{id}/page/{page}`)
- ✅ Obtención por ID (`GET /{id}`)
- ✅ Paginación y metadata correctas (8 por página)
