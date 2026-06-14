# Study Sessions — Documentación de API

> **Estado:** 🆕 Capa terminada
> **Fecha:** 2026-06-08

---

## Endpoints

### `POST /api/v1/study-sessions/start`

Iniciar una nueva sesión de estudio. Por defecto arranca como `STARTED`. Si se envía `status: "PARTIAL"` se crea en modo parcial (tanda reducida).

```bash
curl -s -X POST http://localhost:8000/api/v1/study-sessions/start \
  -H "Content-Type: application/json" \
  -d '{
    "user_id": 1,
    "data_source_id": 1,
    "status": "PARTIAL"
  }' | jq .
```

**Reglas:**
- `user_id` requerido (>0)
- `data_source_id` requerido (>0)
- `status` opcional — solo acepta `"PARTIAL"`; cualquier otro valor se ignora y se crea como `STARTED`
- Las `stats` inician como `{}`

---

### `GET /api/v1/study-sessions/source/{data_source_id}/page/{page}`

Listar sesiones de estudio paginadas (8 por página) asociadas a un data source. Parámetros por **ruta**.

```bash
curl -s -X GET "http://localhost:8000/api/v1/study-sessions/source/1/page/1" | jq .
```

**Reglas:**
- `data_source_id` requerido (>0)
- `page` requerido (≥1, default 1)
- Retorna metadata de paginación (`page`, `page_size`, `total_items`, `total_pages`)

---

### `PUT /api/v1/study-sessions/{id}/stats`

Finalizar una sesión de estudio. Actualiza el estado y las estadísticas acumuladas.

```bash
curl -s -X PUT http://localhost:8000/api/v1/study-sessions/1/stats \
  -H "Content-Type: application/json" \
  -d '{
    "status": "COMPLETED",
    "stats": {
      "correctas": 7,
      "incorrectas": 3,
      "total_vistas": 10
    }
  }' | jq .
```

**Reglas:**
- `id` en ruta requerido (>0)
- `status` requerido: `PARTIAL` | `COMPLETED` | `ABANDONED`
  - Si es `PARTIAL` → **no modifica nada**, devuelve la sesión tal cual
  - Si es `COMPLETED` o `ABANDONED` → persiste el cambio
- `stats` requerido con el formato `{ correctas, incorrectas, total_vistas }` (enteros ≥0)
- Solo se actualizan `status` y `stats`; el resto de campos permanece igual

---

### `GET /api/v1/study-sessions/{id}`

Obtener detalle de una sesión de estudio por ID.

```bash
curl -s -X GET "http://localhost:8000/api/v1/study-sessions/1" | jq .
```

**Reglas:**
- `id` requerido (>0)

---

### `DELETE /api/v1/study-sessions/{id}`

Eliminar físicamente una sesión de estudio por su ID.

```bash
curl -s -X DELETE "http://localhost:8000/api/v1/study-sessions/1" | jq .
```

**Reglas:**
- `id` requerido (>0)
- Hard delete: elimina la sesión y sus `card_reviews` asociadas por cascade

---

## DTOs de entrada

| DTO | Campo | Tipo | Validación |
|-----|-------|------|------------|
| `StartSessionDTO` | `user_id` | `int` | >0 |
| | `data_source_id` | `int` | >0 |
| | `status` | `str?` | `"PARTIAL"` |
| `ListByDataSourceDTO` | `data_source_id` | `int` | >0 |
| | `page` | `int` | ≥1, default 1 |
| `UpdateSessionStatsDTO` | `status` | `str` | `PARTIAL`/`COMPLETED`/`ABANDONED` |
| | `stats` | `SessionStatsDTO` | `{ correctas, incorrectas, total_vistas }` |
| `RouteSessionIdDTO` | `id` | `int` | >0 |

## DTOs de salida

| DTO | Campos |
|-----|--------|
| `StudySessionResponseDTO` | `id`, `user_id`, `data_source_id`, `status`, `stats`, `created_at`, `updated_at` |

---

## Arquitectura de la capa

| Capa | Responsabilidad |
|------|----------------|
| **Controller** (`src/controllers/study_session.py`) | Valida entrada y retorna respuesta |
| **Service** (`src/services/classes/study_session_service.py`) | Orquesta lógica de negocio |
| **Repository** (`src/repositories/classes/study_session_repository.py`) | Persistencia y consultas |
| **DTOs** (`src/dto/study_session_dtos.py`) | Validación de entrada/salida con Pydantic |
