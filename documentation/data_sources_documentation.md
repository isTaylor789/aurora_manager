# Data Sources — Documentación de API

> **Estado:** ✅ Capa terminada y probada
> **Fecha:** 2026-06-02

---

## Endpoints

### `GET /api/v1/data-sources/list/user/{user_id}/page/{page}`

Listar documentos fuente paginados (8 por página). Parámetros por **ruta**.

```bash
curl -s -X GET "http://localhost:8000/api/v1/data-sources/list/user/1/page/1" | jq .
```

**Reglas:**
- `user_id` requerido (>0)
- `page` requerido (≥1, default 1)
- El campo `status` NUNCA se expone en la respuesta

---

### `GET /api/v1/data-sources/{id}`

Obtener detalle de un documento fuente por ID.

```bash
curl -s -X GET "http://localhost:8000/api/v1/data-sources/1" | jq .
```

**Reglas:**
- `id` requerido (>0)

---

### `PUT /api/v1/data-sources/{id}/update-name`

Actualizar solo el nombre del archivo. El ID va por **ruta**, los datos por **body**.

```bash
curl -s -X PUT http://localhost:8000/api/v1/data-sources/1/update-name \
  -H "Content-Type: application/json" \
  -d '{
    "file_name": "nuevo-nombre.pdf",
    "user_id": 1
  }' | jq .
```

**Reglas:**
- `file_name` requerido (1-255 caracteres)
- `user_id` requerido (>0), verifica propiedad del recurso
- Solo se actualiza `file_name`, cualquier otro campo se ignora

---

### `GET /api/v1/data-sources/{id}/download`

Descargar el PDF original desde SeaweedFS para visualizarlo. El archivo se sirve en memoria (streaming), no se almacena localmente.

```bash
# Abre el PDF en el navegador (inline)
curl -s -O "http://localhost:8000/api/v1/data-sources/1/download"

# O para verlo en el navegador directamente
curl -s "http://localhost:8000/api/v1/data-sources/1/download" | zathura -
```

**Reglas:**
- `id` requerido (>0), ID del data source
- Retorna `Content-Type: application/pdf` con `Content-Disposition: inline`
- El PDF se obtiene desde SeaweedFS S3 usando el `file_path` almacenado en la BD
- No requiere `user_id` porque es solo lectura del archivo original

---

### `DELETE /api/v1/data-sources/delete`

Eliminar un documento fuente. Los datos se envían por **body**.

```bash
curl -s -X DELETE http://localhost:8000/api/v1/data-sources/delete \
  -H "Content-Type: application/json" \
  -d '{
    "id": 1,
    "user_id": 1
  }' | jq .
```

**Reglas:**
- `id` requerido (>0), ID del documento a eliminar
- `user_id` requerido (>0), verifica propiedad del recurso
- Hard delete: borra el documento y todas sus cards asociadas por cascade

---

## DTOs de entrada

| DTO | Campo | Tipo | Validación |
|-----|-------|------|------------|
| `ListDTO` | `user_id` | int | >0 |
| | `page` | int | ≥1, default 1 |
| `RouteIdDTO` | `id` | int | >0 |
| `UpdateDataSourceNameDTO` | `file_name` | str | 1-255 chars |
| | `user_id` | int | >0 |
| `DeleteDTO` | `id` | int | >0 |
| | `user_id` | int | >0 |

## DTO de salida — `DataSourceResponseDTO`

```json
{
  "id": 1,
  "file_name": "apunte-calculo.pdf",
  "file_path": "/seaweed/abc123.pdf",
  "created_at": "2026-05-25T18:15:06.728980Z",
  "updated_at": "2026-05-25T18:15:06.728980Z"
}
```

> ⚠️ El campo `status` (PENDING/PROCESSING/READY/FAILED) existe en la entidad pero se filtra explícitamente en la capa de presentación.

---

## Arquitectura de la capa

| Capa | Responsabilidad |
|------|----------------|
| **Controller** (`src/controllers/data_source.py`) | Valida entrada y retorna respuesta |
| **Service** (`src/services/classes/data_source_service.py`) | Orquesta: llama al repository y convierte entidades → DTOs |
| **Repository** (`src/repositories/classes/data_source_repository.py`) | Paginación, consultas y toda la lógica de persistencia |
| **DTOs** (`src/dto/data_source_dtos.py`) | Validación de entrada/salida con Pydantic |

## Bugs corregidos (Junio 2026)

- `find_by_id()` retornaba `Result` de SQLAlchemy en vez del modelo `DataSource`
- `find_by_id_and_user()` mismo error
- DELETE endpoint usaba `"Body"` (mayúscula) como source de validación, causando `RuntimeError`

## Pruebas realizadas

- ✅ Listado paginado por usuario (`/list/user/{user_id}/page/{page}`)
- ✅ Obtención por ID (`GET /{id}`)
- ✅ Actualización de nombre (`PUT /{id}/update-name`)
- ✅ Eliminación por body (`DELETE /delete`)
- ✅ Paginación y metadata correctas (8 por página)
- ✅ Filtro del campo `status` en la respuesta
