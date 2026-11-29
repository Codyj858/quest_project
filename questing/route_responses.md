# Questing API verification – unit-3-core-resource

## Auth

### Register user
POST /auth/register
- 201
- Body: { "id": 6, "username": "testuser5", ... }

### Login user
POST /auth/login
- 200
- Body: { "access_token": "..." }

...

## Quests CRUD (owner)

### Create quest
POST /quests
- 201
- Body: { "id": 12, "user_id": 6, ... }

### Read quest (owner)
GET /quests/12
- 200
- Body: { ... }

### Update quest
PATCH /quests/12
- 200
- Body: { ... }

### Delete quest
DELETE /quests/12
- 204

### Read deleted quest
GET /quests/12
- 404 QUEST_NOT_FOUND

...