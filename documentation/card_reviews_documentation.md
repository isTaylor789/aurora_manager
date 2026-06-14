# Card Reviews — Documentación de API

> **Estado:** 🆕 Capa terminada
> **Fecha:** 2026-06-08

---

## Endpoints

### `POST /api/v1/card-reviews`

Registrar la respuesta de un usuario a una tarjeta durante una sesión de estudio. Es **append-only**: una vez creado el registro no se modifica ni elimina.

```bash
curl -s -X POST http://localhost:8000/api/v1/card-reviews \
  -H "Content-Type: application/json" \
  -d '{
    "session_id": 1,
    "card_id": 42,
    "user_id": 1,
    "grade": "Good",
    "result": "CORRECT"
  }' | jq .
```

**Reglas:**
- `session_id` requerido (>0)
- `card_id` requerido (>0)
- `user_id` requerido (>0)
- `grade` requerido: `Again` | `Hard` | `Good` | `Easy`
- `result` requerido: `CORRECT` | `INCORRECT`
- No existe endpoint de actualización ni eliminación (append-only)

---

### `GET /api/v1/card-reviews/session/{session_id}/filter?grade=Good&result=CORRECT&page=1`

Listar reviews de una sesión con filtros opcionales. Parámetros de **ruta** y **query**.

```bash
# Sin filtros — solo paginación
curl -s -X GET "http://localhost:8000/api/v1/card-reviews/session/1/filter?page=1" | jq .

# Filtrando solo por grade
curl -s -X GET "http://localhost:8000/api/v1/card-reviews/session/1/filter?grade=Good&page=1" | jq .

# Filtrando por grade y result
curl -s -X GET "http://localhost:8000/api/v1/card-reviews/session/1/filter?grade=Hard&result=INCORRECT&page=1" | jq .
```

**Reglas:**
- `session_id` en ruta requerido (>0)
- `grade` en query opcional: `Again` | `Hard` | `Good` | `Easy`
- `result` en query opcional: `CORRECT` | `INCORRECT`
- `page` en query opcional (≥1, default 1)
- Los filtros son combinables (AND)
- 8 resultados por página, ordenados por `created_at` ascendente

---

## DTOs de entrada

| DTO | Campo | Tipo | Validación |
|-----|-------|------|------------|
| `CreateCardReviewDTO` | `session_id` | `int` | >0 |
| | `card_id` | `int` | >0 |
| | `user_id` | `int` | >0 |
| | `grade` | `str` | `Again`/`Hard`/`Good`/`Easy` |
| | `result` | `str` | `CORRECT`/`INCORRECT` |
| `CardReviewFilterDTO` | `session_id` | `int` | >0 |
| | `grade` | `str?` | `Again`/`Hard`/`Good`/`Easy` |
| | `result` | `str?` | `CORRECT`/`INCORRECT` |
| | `page` | `int` | ≥1, default 1 |

## DTOs de salida

| DTO | Campos |
|-----|--------|
| `CardReviewResponseDTO` | `id`, `session_id`, `card_id`, `user_id`, `grade`, `result`, `created_at` |

---

## Arquitectura de la capa

| Capa | Responsabilidad |
|------|----------------|
| **Controller** (`src/controllers/card_review.py`) | Valida entrada y retorna respuesta |
| **Service** (`src/services/classes/card_review_service.py`) | Orquesta lógica de negocio |
| **Repository** (`src/repositories/classes/card_review_repository.py`) | Persistencia y consultas |
| **DTOs** (`src/dto/card_review_dtos.py`) | Validación de entrada/salida con Pydantic |
