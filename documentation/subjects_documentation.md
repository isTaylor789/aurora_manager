# Subjects — Documentación de API

> **Estado:** ✅ Capa terminada y probada
> **Fecha:** 2026-05-25

---

## Endpoints

### `POST /api/v1/subjects/create`

Crear una nueva materia.

**Body (JSON):**
```json
{
  "name": "Matemáticas",
  "description": "Materia de álgebra y cálculo",
  "user_id": 1
}
```

**Response — `201 Created`:**
```json
{
  "success": true,
  "status": 201,
  "message": "Subject created successfully",
  "data": {
    "id": 1,
    "name": "Matemáticas",
    "description": "Materia de álgebra y cálculo",
    "created_at": "2026-05-25T18:15:06.728980Z",
    "updated_at": "2026-05-25T18:15:06.728980Z"
  },
  "meta": null,
  "timestamp": "2026-05-25T18:15:06.743676"
}
```

---

### `GET /api/v1/subjects/list/user/{user_id}/page/{page}`

Listar materias paginadas (8 por página). Los parámetros van por **ruta**.

**Ejemplo:**
```bash
curl -s -X GET "http://localhost:8000/api/v1/subjects/list/user/1/page/1"
```

**Response — `200 OK`:**
```json
{
  "success": true,
  "status": 200,
  "message": "Subjects retrieved successfully",
  "data": {
    "subjects": [
      {
        "id": 2,
        "name": "Física",
        "description": "Materia de mecánica clásica",
        "created_at": "2026-05-25T18:15:18.315119Z",
        "updated_at": "2026-05-25T18:15:18.315119Z"
      },
      {
        "id": 1,
        "name": "Matemáticas",
        "description": "Materia de álgebra y cálculo",
        "created_at": "2026-05-25T18:15:06.728980Z",
        "updated_at": "2026-05-25T18:15:06.728980Z"
      }
    ]
  },
  "meta": {
    "page": 1,
    "page_size": 8,
    "total_items": 2,
    "total_pages": 1
  },
  "timestamp": "2026-05-25T18:15:31.477870"
}
```

---

### `GET /api/v1/subjects/{id}`

Obtener detalle de una materia por ID.

**Ejemplo:**
```bash
curl -s -X GET "http://localhost:8000/api/v1/subjects/1"
```

**Response — `200 OK`:**
```json
{
  "success": true,
  "status": 200,
  "message": "Subject retrieved successfully",
  "data": {
    "id": 1,
    "name": "Matemáticas",
    "description": "Materia de álgebra y cálculo",
    "created_at": "2026-05-25T18:15:06.728980Z",
    "updated_at": "2026-05-25T18:15:06.728980Z"
  },
  "meta": null,
  "timestamp": "2026-05-25T18:26:16.507529"
}
```

---

### `PUT /api/v1/subjects/{id}/update`

Actualizar una materia.

**Body (JSON):**
```json
{
  "name": "Matemáticas Avanzadas",
  "description": "Actualizado",
  "user_id": 1
}
```

**Response — `200 OK`:**
```json
{
  "success": true,
  "status": 200,
  "message": "Subject updated successfully",
  "data": {
    "id": 1,
    "name": "Matemáticas Avanzadas",
    "description": "Actualizado",
    "created_at": "2026-05-25T18:15:06.728980Z",
    "updated_at": "2026-05-25T18:27:20.034570Z"
  },
  "meta": null,
  "timestamp": "2026-05-25T18:27:20.052852"
}
```

---

### `DELETE /api/v1/subjects/delete`

Eliminar una materia (borrado en cascada de sus topics).

> ⚠️ Los datos se envían por **body**, no por ruta.

**Body (JSON):**
```json
{
  "id": 2,
  "user_id": 1
}
```

**Response — `200 OK`:**
```json
{
  "success": true,
  "status": 200,
  "message": "Materia eliminada correctamente",
  "data": {
    "message": "Materia eliminada correctamente"
  },
  "meta": null,
  "timestamp": "2026-05-25T18:29:25.220039"
}
```

---

## Arquitectura de la capa

| Capa | Responsabilidad |
|------|----------------|
| **Controller** (`src/controllers/subject.py`) | Solo valida entrada y retorna respuesta |
| **Service** (`src/services/classes/subject_service.py`) | Orquesta: llama al repository y convierte entidades → DTOs |
| **Repository** (`src/repositories/classes/subject_repository.py`) | Paginación, consultas y toda la lógica de persistencia |
| **DTOs** (`src/dto/subject_dtos.py`) | Validación de entrada/salida con Pydantic |

## Pruebas realizadas

- ✅ Creación de 2 subjects (`Matemáticas`, `Física`)
- ✅ Listado paginado (ruta: `/list/user/{user_id}/page/{page}`)
- ✅ Obtención por ID (`GET /{id}`)
- ✅ Actualización por ID (`PUT /{id}/update`)
- ✅ Eliminación por body (`DELETE /delete`)
- ✅ Borrado en cascada verificado (subject `id=2` eliminado correctamente)
