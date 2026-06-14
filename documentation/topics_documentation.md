# Topics — Documentación de API

> **Estado:** ✅ Capa terminada y probada
> **Fecha:** 2026-05-25

---

## Endpoints

### `POST /api/v1/topics/create`

Crear un nuevo tema.

```bash
curl -s -X POST http://localhost:8000/api/v1/topics/create \
  -H "Content-Type: application/json" \
  -d '{
    "name": "Álgebra Lineal",
    "subject_id": 1
  }' | jq .
```

**Reglas:**
- `name` requerido (1-100 caracteres)
- `subject_id` requerido, debe existir la materia

---

### `GET /api/v1/topics/list/subject/{subject}/page/{page}`

Listar temas paginados por materia (8 por página). Parámetros por **ruta**.

```bash
curl -s -X GET "http://localhost:8000/api/v1/topics/list/subject/1/page/1" | jq .
```

---

### `GET /api/v1/topics/{id}`

Obtener detalle de un tema (incluye datos de la materia padre).

```bash
curl -s -X GET "http://localhost:8000/api/v1/topics/1" | jq .
```

---

### `PUT /api/v1/topics/update`

Actualizar un tema. Los datos se envían por **body**.

```bash
curl -s -X PUT http://localhost:8000/api/v1/topics/update \
  -H "Content-Type: application/json" \
  -d '{
    "id": 1,
    "name": "Álgebra Lineal Avanzada"
  }' | jq .
```

---

### `DELETE /api/v1/topics/{id}/delete`

Eliminar un tema por ID en la **ruta**.

```bash
curl -s -X DELETE "http://localhost:8000/api/v1/topics/2/delete" | jq .
```

---

## Arquitectura de la capa

| Capa | Responsabilidad |
|------|----------------|
| **Controller** (`src/controllers/topic.py`) | Solo valida entrada y retorna respuesta |
| **Service** (`src/services/classes/topic_service.py`) | Orquesta: llama al repository y convierte entidades → DTOs |
| **Repository** (`src/repositories/classes/topic_repository.py`) | Paginación, consultas y toda la lógica de persistencia |
| **DTOs** (`src/dto/topic_dtos.py`) | Validación de entrada/salida con Pydantic |

## Pruebas realizadas

- ✅ Creación de 2 topics (`Álgebra Lineal`, `Cálculo Diferencial`)
- ✅ Listado paginado por subject (`/list/subject/{subject}/page/{page}`)
- ✅ Obtención por ID con subject incluido (`GET /{id}`)
- ✅ Actualización por body (`PUT /update`)
- ✅ Eliminación por ruta (`DELETE /{id}/delete`)
- ✅ Paginación y metadata correctas (8 por página, total_pages, total_items)
