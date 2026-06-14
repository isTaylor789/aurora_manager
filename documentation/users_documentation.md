# Users — Documentación de API

> **Estado:** ✅ Capa terminada
> **Fecha:** 2026-05-25

---

## Endpoints

### `POST /api/v1/users/create`

```bash
curl -s -X POST http://localhost:8000/api/v1/users/create \
  -H "Content-Type: application/json" \
  -d '{
    "name": "Maverick",
    "surname": "Torres",
    "nickname": "maverick_dev",
    "email": "maverick@email.com",
    "password": "MiPassword123"
  }' | jq .
```

---

### `GET /api/v1/users/profile/{identify}`

```bash
curl -s -X GET "http://localhost:8000/api/v1/users/profile/1" | jq .
```

---

### `POST /api/v1/users/login`

```bash
curl -s -X POST http://localhost:8000/api/v1/users/login \
  -H "Content-Type: application/json" \
  -d '{
    "email": "maverick@email.com",
    "password": "MiPassword123"
  }' | jq .
```

---

### `PUT /api/v1/users/update`

```bash
curl -s -X PUT http://localhost:8000/api/v1/users/update \
  -H "Content-Type: application/json" \
  -d '{
    "email": "maverick@email.com",
    "password": "MiPassword123",
    "name": "Maverick Updated",
    "surname": "Torres Updated",
    "nickname": "maverick_new"
  }' | jq .
```

---

### `DELETE /api/v1/users/delete`

```bash
curl -s -X DELETE http://localhost:8000/api/v1/users/delete \
  -H "Content-Type: application/json" \
  -d '{
    "user_id": 1,
    "password": "MiPassword123"
  }' | jq .
```

---

## Arquitectura de la capa

| Capa | Responsabilidad |
|------|----------------|
| **Controller** (`src/controllers/user.py`) | Valida entrada y retorna respuesta |
| **Service** (`src/services/classes/user_service.py`) | Orquesta lógica de negocio |
| **Repository** (`src/repositories/classes/user_repository.py`) | Persistencia y consultas |
| **DTOs** (`src/dto/user_dtos.py`) | Validación de entrada/salida con Pydantic |
