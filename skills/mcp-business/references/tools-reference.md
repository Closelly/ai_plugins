# MCP Business — referencia de tools

JSON en `content[0].text`. Tenant fijado por la sesión OAuth.

## get_business

- **Scope:** `mcp.clients.students.read`
- **Input:** (ninguno)
- **Success:**

```json
{
  "id": 106,
  "name": "Demo",
  "formal_name_business": "...",
  "sub_domain": "demo",
  "active": true,
  "created_at": "2024-01-01T00:00:00.000Z"
}
```

- **Errors:** `insufficient_scope`, `forbidden_tenant`, `mcp_disabled`

## list_courses

- **Scope:** `mcp.clients.progress.read`
- **Input:** (ninguno)
- **Success:**

```json
{
  "business_id": 106,
  "total": 5,
  "courses": [
    {
      "id": 123,
      "name": "Nombre del curso",
      "active": true,
      "students_count": 40,
      "completed_count": 12,
      "average_progress": 46.8,
      "metrics": { "total": 40, "not_started": 18, "in_progress": 10, "completed": 12, "completion_percentage": 30.0, "average_progress": 40.0 }
    }
  ]
}
```

## list_groups

- **Scope:** `mcp.clients.students.read`
- **Input:** `page`, `per_page`, opcional `student_id` (solo grupos de ese estudiante)
- **Qué es:** grupos = categorías **no de sistema** del business.
- **Success:**

```json
{
  "business_id": 106,
  "pagination": { "page": 1, "per_page": 50, "total": 8 },
  "groups": [{ "id": 12, "name": "Ventas", "description": "...", "students_count": 40 }]
}
```

## search_students

- **Scope:** `mcp.clients.students.read` (+ `mcp.clients.pii.read` para PII y valores de campos personalizados)
- **Input:** `page`, `per_page`, `student_id` (ID técnico de Closelly), `query`, `email`, `active`, `course_id`, `progress_status`, `min_progress`, `max_progress`, `group_id`, `is_test`, `front_user_type`, `last_activity_from`, `last_activity_to` (ISO8601), `custom_field` + `custom_field_value`, `include_summary`
- **Success sin PII:**

```json
{
  "business_id": 106,
  "pagination": { "page": 1, "per_page": 20, "total": 50 },
  "items": [{ "id": 1, "business_id": 106, "active": true }]
}
```

- **Success con PII:** mismos campos + `name`, `email`
- **Con `include_summary: true`:** cada item agrega `front_user_type`, `is_test`, `last_connection`, `count_connections`, `usage_time_seconds`, `device`, `language`, `groups[]`; `custom_fields[]` solo con PII.
- `progress_status`: `completed` | `in_progress` | `not_started`
- `custom_field` acepta nombre o título de un campo permitido; filtra por igualdad exacta de `custom_field_value`. No buscar por identificadores gubernamentales; usar el ID técnico interno.

## get_student

- **Scope:** `mcp.clients.students.read` (+ `mcp.clients.pii.read` para contacto y `custom_fields`)
- **Input (required):** `student_id`; opcional `include`
- **`include`:** `profile`, `contact`, `custom_fields`, `groups`, `sessions_summary`, `progress_summary`, `learning_summary`, `challenges`, `sence`, `devices`. Atajos: `360` / `all` (todas las secciones). Default: secciones núcleo (profile, custom_fields, groups, sessions_summary, progress_summary). No se devuelven enlaces de acceso.
- **Success (núcleo):**

```json
{
  "business_id": 106,
  "student_id": 42,
  "profile": {
    "id": 42, "business_id": 106, "active": true, "created_at": "...",
    "front_user_type": "front_user", "is_test": false, "language": "es",
    "timezone": "America/Santiago", "device": "android", "last_connection": "...",
    "first_connection_date": "...", "count_connections": 12, "usage_time": 3600.0
  },
  "groups": [{ "id": 12, "name": "Ventas", "description": "..." }],
  "sessions_summary": {
    "sessions_count": 12, "first_connection": "...", "last_connection": "...",
    "usage_time_seconds": 3600.0, "distinct_active_days": 7
  },
  "progress_summary": { "courses": [] }
}
```

- **Con `include: ["360"]`:** además `contact`, `learning_summary` (cursos/medallas), `challenges` (`resume` + `items`) (Lena), `sence` (usuario + implementaciones/declaraciones), `devices` (summary + items).
- **Con PII:** `profile` agrega `name`, `lastname`, `email`, `phone`; se incluye `custom_fields[]` / `contact`.
- Las conversaciones se consultan mediante sus tools dedicadas, no en el perfil 360.
- **Errors:** `{ "error": "Student not found" }`

## get_student_activity

- **Scope:** `mcp.clients.progress.read`
- **Input (required):** `student_id`; opcional `from_date`, `to_date` (ISO8601), `event_types`, `page`, `per_page`
- **Qué es:** timeline transversal (metadatos por evento, **sin** texto de conversaciones).
- **event_types:** `session`, `course_viewed`, `activity_initiated`, `activity_completed`, `conversation`
- **Success:**

```json
{
  "business_id": 106,
  "student_id": 42,
  "from_date": null,
  "to_date": null,
  "event_types": ["session"],
  "pagination": { "page": 1, "per_page": 50, "total": 3 },
  "events": [
    {
      "student_id": 42,
      "event_type": "session",
      "timestamp": "2026-08-11T12:00:00Z",
      "entity_type": null,
      "entity_id": 987,
      "metadata": { "duration_seconds": 300.0, "total_requests": 3 }
    }
  ]
}
```

- **Errors:** `{ "error": "Student not found" }`, `invalid_argument` (fecha inválida)

## get_student_progress

- **Scope:** `mcp.clients.progress.read` (+ PII opcional para bloque `student`)
- **Input (required):** `student_id`; opcional `course_id`
- **Success:**

```json
{
  "business_id": 106,
  "student_id": 1,
  "active": true,
  "courses": [
    {
      "course_id": 15,
      "course_name": "...",
      "status": "in_progress",
      "progress_percent": 42.0,
      "assignment_date": "...",
      "initiated_date": "...",
      "completed_date": null,
      "last_activity_at": "...",
      "completed_activities": 3,
      "pending_activities": 2,
      "initiated_activities": 1
    }
  ]
}
```

- **Errors:** `{ "error": "Student not found" }`

## get_progress

- **Scope:** `mcp.clients.progress.read`
- **Input:** opcional `course_id`
- **Success (business):**

```json
{
  "business_id": 106,
  "unit": "enrollments",
  "total_students": 129,
  "total_enrollments": 153,
  "students_with_enrollments": 94,
  "active_students_count": 69,
  "inactive_students_count": 60,
  "as_of": "2026-08-11T12:00:00Z",
  "definitions": {},
  "metrics": {
    "total": 153,
    "not_started": 83,
    "in_progress": 43,
    "completed": 27,
    "completion_percentage": 17.65,
    "average_progress": 31.7
  }
}
```

- **Success (curso):** `business_id`, `course_id`, `unit`, `as_of`, `metrics`
- **Errors:** `{ "error": "Course not found" }`

## get_course_progress_summary

- **Scope:** `mcp.clients.progress.read`
- **Input (required):** `course_id`
- **Success:** `enrolled`, `not_started`, `in_progress`, `completed`, `average_progress`, `completion_percentage`, `stale_in_progress`, `last_activity_at`, `progress_distribution` (rangos 0 / 1-25 / 26-50 / 51-75 / 76-99 / 100), `metrics`
- **Errors:** `Course not found`

## get_course_detail

- **Scope:** `mcp.clients.progress.read`
- **Input (required):** `course_id` (descubrir con `list_courses`)
- **Success:** `export_structure` del curso + `business_id` + `metrics`
- **Errors:** `Course not found`, scopes/tenant

## get_reports_summary

- **Scope:** `mcp.clients.reports.read`
- **Input:** (ninguno para el dashboard). Opcional para el bloque `engagement`: `from_date`, `to_date` (ISO8601), `group_by` (`student` | `company`), `company_field`, `exclude_test_users`, `page`, `per_page`.
- **Success (dashboard):** `courses_count`, `students_count`, `active_students_count`, `inactive_students_count`, `total_enrollments`, `students_with_enrollments`, `students_without_recent_activity`, `progress`, `progress_by_course`, `definitions`, `as_of`
- **Con parámetros de engagement:** se agrega `engagement` con señales crudas por estudiante o empresa dentro de la ventana (`sessions_count`, `distinct_active_days`, `courses_started`, `courses_completed`, `activity_completions`, `assessment_completions`, `role_play_completions`, `lena_users`, `conversations_count`, `active_users`). El backend **no** calcula un lead score; expone señales para que el LLM las combine.
- `group_by: "company"` agrupa por el campo personalizado `company_field` (o dominio de email como fallback) y devuelve `total_companies` + `groups[]`.

```json
{
  "engagement": {
    "group_by": "company",
    "company_field": "Empresa",
    "total_companies": 3,
    "groups": [
      { "company": "CCU", "registered_users": 7, "active_users": 2, "sessions_count": 15,
        "courses_started": 2, "courses_completed": 1, "lena_users": 2, "role_play_completions": 1 }
    ],
    "definitions": {}
  }
}
```

## export_course_progress

- Scope: `mcp.clients.export`; input `course_id`, opcional `format: "json"`, `include_activity_detail`, `include_lena_conversations` (solo conteo), `exclude_test_users`.
- Retorna metadatos de descarga JSON v2; todos los registros autorizados, únicamente campos tipados de aprendizaje.
- No acepta incluir contacto, respuestas crudas, mensajes, archivos ni evidencias. IDs técnicos, estados, progreso, scores, fechas y métricas. Archivo con `rows[]`, `total`, `business_id`, `course_id`, `schema_version: 2`.
- URL firmada hasta una hora. El acceso depende de poseer la URL; bucket privado, limpieza programada y ciclo de vida de respaldo. No compartir el enlace fuera de la tarea.

## export_business_progress

- Scope: `mcp.clients.export`; input opcional `course_id`, `format`, `exclude_test_users`.
- JSON v2 de todas las matrículas del alcance autorizado; mismas restricciones y metadatos que export_course_progress.

## get_student_activity_progress

- **Scope:** `mcp.clients.activities.read`
- **Input (required):** `student_id`; opcional `course_id`, `from_date`, `to_date` (ISO8601), `page`, `per_page`
- **grain/unit:** `activity_attempt` / `activity_records`
- **`result`:**

```json
{
  "pagination": { "page": 1, "per_page": 50, "total": 12 },
  "activities": [
    {
      "front_users_activity_id": 987,
      "student_id": 42,
      "course_id": 15,
      "section_id": 3,
      "activity_id": 210,
      "activity_title": "...",
      "activity_type": "ContentAssistantQuiz",
      "status": "completed",
      "result_activity": "approved",
      "initiated_at": "...",
      "completed_at": "...",
      "last_interaction_at": "...",
      "attempts": 2,
      "duration_seconds": 300,
      "score_percentage": 90.0,
      "points_possible": 100,
      "points_earned": 90
    }
  ]
}
```

- **Errors:** `{ "error": "Student not found" }`, `insufficient_scope`, `invalid_argument`

## get_conversational_assessment

- Scope `mcp.clients.assessments.read`; requerido `student_id`, `activity_id`; opcional `access_level: basic | analytic | detailed` (default basic).
- Basic: métricas y puntuaciones de criterios. Analytic: feedback y reporte textual filtrados. Detailed: preguntas y feedback filtrados de un intento concreto; consultar conversación asociada por su ID si está autorizada.
- Analytic/detailed requieren `mcp.clients.interactions.read` y filtro aprobado/configurado. Si `privacy_status` indica filtro no disponible, el resultado baja a basic. No devolver ayuda basada en texto oculto.

## search_lena_conversations

- Scope `mcp.clients.lena.conversations.read`. Filtros: `student_id`, `course_id`, `activity_id`, `surface`, `channel`, `from_date`, `to_date`, `page`, `per_page`.
- Solo listado básico: IDs técnicos, superficie, canal, fechas y conteos; no resumen ni texto.

## get_lena_conversation

- Scope `mcp.clients.lena.conversations.read`. Input `conversation_id`, `access_level: basic | analytic | detailed` (default basic), `page`, `per_page` (máximo 20 para mensajes).
- Basic: métricas; analytic: resumen filtrado; detailed: mensajes filtrados y paginados. Los dos niveles de texto requieren también `mcp.clients.interactions.read` y configuración aprobada. Si el filtro falla, devuelve basic con `privacy_status: filter_unavailable` y sin texto. No obtener texto por otro medio.

## get_lena_metrics

- **Scope:** `mcp.clients.lena.metrics.read`
- **Input:** opcional `from_date`, `to_date`, `course_id`
- **grain/unit:** `conversation` / `conversations`
- **`result`:** `unique_students`, `conversations`, `student_turns`, `lena_turns`, `with_score`, `by_surface`, `by_channel`, `by_sentiment`, `by_outcome`

## list_surveys

- **Scope:** `mcp.clients.surveys.read`
- **Input:** opcional `page`, `per_page`
- **grain/unit:** `survey` / `surveys`
- **`result`:** `pagination`, `surveys[]` (`survey_id`, `course_id`, `title`, `questions_count`, `assigned`, `started`, `completed`, `created_at`)

## get_survey_summary

- **Scope:** `mcp.clients.surveys.read`
- **Input (required):** `survey_id`
- **Qué es:** definición y resumen de participación. **No** expone respuestas abiertas individuales.
- **grain/unit:** `survey` / `survey`
- **`result`:** `survey_id`, `course_id`, `title`, `assigned`, `started`, `completed`, `response_rate`, `questions[]` (`question_id`, `index`, `question`, `question_type`, `options`, `topics`)
- **Errors:** `Survey not found`

## list_challenges

- **Scope:** `mcp.clients.challenges.read`
- **Input:** opcional `status`, `page`, `per_page`
- **grain/unit:** `challenge` / `challenges`
- **`result`:** `pagination`, `challenges[]` (`challenge_id`, `name`, `description`, `status`, `published_at`, `closed_at`, `duration_days`, `assigned`, `participating`, `completed`)

## get_challenge_summary

- **Scope:** `mcp.clients.challenges.read` (+ `mcp.clients.pii.read` para nombre/email de participantes)
- **Input (required):** `challenge_id`; opcional `page`, `per_page`
- **Qué es:** detalle por participante **sin** el contenido de las evidencias.
- **grain/unit:** `challenge_submission` / `participants`
- **`result`:** `challenge_id`, `name`, `status`, `reward`, `states` (conteo por estado), `pagination`, `participants[]` (identidad + `status`, fechas de flujo, `evaluation_comment`, `total_attempts`, `points_earned`, `is_winner`, recompensa)
- **Errors:** `Challenge not found`

## list_campaigns

- **Scope:** `mcp.clients.campaigns.read`
- **Input:** opcional `status`, `page`, `per_page`
- **grain/unit:** `campaign` / `campaigns`
- **`result`:** `pagination`, `campaigns[]` (`campaign_id`, `name`, `status`, `active`, `missions_count`, `teams_count`, `participants_count`, `end_date`)

## get_campaign_summary

- **Scope:** `mcp.clients.campaigns.read`
- **Input (required):** `campaign_id`
- **grain/unit:** `campaign` / `campaign`
- **`result`:** `campaign_id`, `name`, `status`, `participants_count`, `teams[]` (posición, puntos, miembros), `missions[]` (`status`, fechas)
- **Errors:** `Campaign not found`

## get_campaign_ranking

- **Scope:** `mcp.clients.campaigns.read`
- **Input (required):** `campaign_id`; opcional `include_individual` (`true`|`false`, default `false`)
- **grain/unit:** `ranking_position` / `positions`
- **`result`:** `campaign_id`, `teams[]` (`position`, `last_position`, `points_total`, `points_average`); con `include_individual: true` agrega `individual[]` (`student_id`, `position`, `points`)
- **Errors:** `Campaign not found`

## get_student_gamification

- **Scope:** `mcp.clients.gamification.read`
- **Input (required):** `student_id`
- **grain/unit:** `student` / `student_gamification`
- **`result`:** `balance_points`, `extra_points`, `total_points`, `level` (crown), `medals_count`, `medals[]` (`name`, `medal_type`, `classification`, `assignment_date`, `assignment_route`)
- **Errors:** `Student not found`

## list_news

- **Scope:** `mcp.clients.news.read`
- **Input:** opcional `page`, `per_page`
- **grain/unit:** `article` / `articles`
- **`result`:** `pagination`, `news[]` (`article_id`, `title`, `status`, `published_at`, `views`, `unique_viewers`, `favorites`)

## get_news_engagement

- **Scope:** `mcp.clients.news.read` (+ `mcp.clients.pii.read` para identidad de lectores)
- **Input (required):** `article_id`; opcional `page`, `per_page`
- **grain/unit:** `article_view` / `views`
- **`result`:** `article_id`, `pagination`, `views[]` (identidad + `viewed`, `favorite`, `opened_at`)
- **Errors:** `News not found`

## get_communications_summary

- **Scope:** `mcp.clients.communications.read`
- **Input:** opcional `from_date`, `to_date`, `type_notification`
- **grain/unit:** `communication` / `communications`
- **`result`:** `total`, `sent`, `provider_delivered`, `opened`, `unread`, `failed`, `unique_students_reached`, `by_type`
- **Nota:** `data_quality.status = partial` — la semántica de entrega/apertura refleja el tracking de Notification/OneSignal y no está normalizada por canal.

## search_communications

- **Scope:** `mcp.clients.communications.read`
- **Input:** opcional `student_id`, `from_date`, `to_date`, `type_notification`, `page`, `per_page`
- **Qué es:** metadata de comunicaciones. **No** incluye el contenido del mensaje.
- **grain/unit:** `communication` / `communications`
- **`result`:** `pagination`, `communications[]` (`communication_id`, `student_id`, `type`, `channel`, `model_id`, fechas, `sent`, `provider_delivered`, `read`, `opened`, `request_code`)

## get_engagement_summary

- **Scope:** `mcp.clients.analytics.read`
- **Input:** opcional `from_date`, `to_date` (default: últimos 30 días), `exclude_test_users` (default `true`)
- **Qué es:** KPIs derivados de sesiones existentes (`FrontUsersConnection`).
- **grain/unit:** `student` / `unique_students`
- **`result`:** `eligible_users`, `active_users`, `sessions`, `distinct_active_days`, `total_duration_seconds`, `average_session_duration_seconds`, `dau`, `wau`, `mau`, `sessions_per_active_user`, `dau_mau_stickiness`, `wau_mau_stickiness`
- **`definitions`:** describe DAU/WAU/MAU. **`data_quality.status = partial`** — las sesiones no persisten canal/dispositivo/OS histórico, por eso esas distribuciones se omiten.


## SENCE — implementaciones y declaraciones

Las cuatro tools usan `mcp.clients.progress.read` y siempre quedan limitadas al business de la sesión OAuth.

### list_sence_implementations

- **Scope:** `mcp.clients.progress.read`
- **Input opcional:** `course_id`, `status` (`preview|open|closed`), `page`, `per_page`.
- **Success:** `business_id`, `pagination`, `implementations[]`.

### get_sence_implementation

- **Scope:** `mcp.clients.progress.read`
- **Input required:** `implementation_id`
- **Success:** metadata + resumen `declarations` + `last_sync` + `last_scheduled_sync`.
- No expone `sence_token`, ZIP/S3 ni `request_meta`.
- Una implementación de otro tenant se responde como `SENCE implementation not found`.

### get_sence_implementation_syncs

- **Scope:** `mcp.clients.progress.read`
- **Input required:** `implementation_id`
- **Input opcional:** `source`, `status`, `from_date`, `to_date`, `page`, `per_page`.
- **Success:** historial `syncs[]` con estado, origen, tiempos, conteos y errores; sin artefactos S3 ni secretos.

### get_sence_implementation_declarations

- **Scope:** `mcp.clients.progress.read`
- **Input required:** `implementation_id`
- **Input opcional:** `status`, `enabled`, `include_pii`, `page`, `per_page`.
- Sin `include_pii`: devuelve IDs técnicos (`sence_user_id`, `front_user_id`) y estado DJ.
- `include_pii: true` requiere además `mcp.clients.pii.read`; agrega nombre, email y UID/identificadores gubernamentales.
- No devuelve `doc_declaration_url`.

## Autoría de cursos (escritura)

Prerrequisitos comunes: `mcp_enabled` + `mcp_write_enabled`, scopes OAuth de la tool, permiso personal en `businesses_users.mcp_permissions`. Errores: `mcp_write_disabled`, `forbidden_permission`, `insufficient_scope`, `conflict`, `validation_error`, `not_found`.

### get_course_authoring_capabilities
- **Scope:** cualquiera de progress.read o scopes de autoría
- **Input:** (ninguno)
- **Success:** `write_enabled`, `permissions`, `supported`, `tools`

### get_course_authoring_schema
- **Input opcional:** `activity_type`
- **Success:** campos de curso/sección/actividad, `activity_types`, `forbidden_update_keys`

### create_course
- **Scope/permiso:** `courses.create`
- **Input:** `name` (req), campos de curso, `idempotency_key`
- **Success:** curso en `preview` con `created_via_mcp: true` y `version`

### update_course
- **Scope/permiso:** `courses.update`
- **Input:** `course_id`, `patch`, `expected_version`
- **Cerrar curso:** `patch.opened=false` → `update_status=close`, `closed=true` (requiere actividades publicadas; si hay deshabilitadas/programadas → `validation_error` y no muta). Reabrir: `opened=true`
- Respuesta incluye `opened`, `closed`, `update_status`
- Rechaza status/publish/delete/enroll en el patch

### create_course_section / update_course_section
- **Scope/permiso:** `courses.update`
- Sección pertenece al curso del tenant
- Campos: `name` (req en create), `description` (opcional = **objetivo de aprendizaje del módulo**; mismo significado que Backoffice Actividades / `design_summary.modules[].objective`), `sence_code`, `position`
- Respuesta `section` incluye `description`
- Crear sección falla si el curso está cerrado (`opened=false`)

### prepare_course_media_upload
- **Scope/permiso:** `courses.activities.write` (+ `courses.update` y `courses.activities.manage`)
- **Input:** `purpose` (`image`|`course_image`|`document`|`video`|`audio`|`zip`|`complement_material`), `filename` (con extensión); opcionales `mime_type`, `course_id`, `activity_id` (si actualizas una actividad existente → `next_tool=update_course_activity`)
- **Success:** `temporary: true`, `upload_url` (PUT firmado temporal), `file_url`, `content` listo, `object_key` bajo `uploads/frontend/.../temporal/mcp/`, `instructions`, `next_arguments`
- **Cómo sube el LLM el archivo:** HTTP PUT del binario a `upload_url` con `Content-Type: application/octet-stream`. Luego pasar `content.url` (o `canvas_cards`) con `file_url` a `create_course_activity` / `update_course_activity`.

### create_course_activity / update_course_activity / delete_course_activity / add_activity_to_course / reorder_course_content
- **Reorder:** `reorder_course_content` exige IDs existentes del curso (responde `not_found` si faltan). Devuelve `sections` y `activities` ordenadas.
- **Scope:** `courses.activities.write` (+ permiso `courses.update` y `courses.activities.manage`)
- Crear deja `enabled: false` (no publica); falla si el curso está cerrado
- **Update de archivos (video/audio/documento/zip/iframe):** `prepare_course_media_upload(activity_id: …)` → PUT → `update_course_activity` con `patch.content.url=file_url`; reprocesa (Vimeo/S3/Interactivo), persiste `content` y borra el temp. Respuesta incluye `activity.content.url`
- **ContentAssistantQuiz (quiz LENA):** `assistant_quiz_questions` obligatorio en create (mismo nivel que `content`); cada ítem `question` (req), `points`, `index`. `content.prompt` / `content.approved_with` opcionales. Update: `patch.assistant_quiz_questions` es lista completa (conservar `id`; omitidas se eliminan). Respuesta: `activity.assistant_quiz_questions` + `activity.content`
- **delete_course_activity:** elimina la actividad (mismo flujo Back Office). Input: `course_id`, `activity_id`; opcional `expected_version`. Pedir confirmación al usuario antes de llamar


### list_course_test_users / set_course_test_users
- **Scope:** `mcp.clients.courses.update` (+ permiso `courses.update`)
- **list Input:** `course_id`
- **set Input:** `course_id`, `front_user_ids` (array; reemplazo completo; `[]` limpia)
- **Reglas:** solo FrontUsers del tenant con `is_test`. Filtrar candidatos con `search_students` + filtro `is_test` y `active`.
- **Output:** `test_users[]` con `id`/`name`/`is_test`. `email` solo con `mcp.clients.pii.read`. En `course_payload` siempre sin PII. `skipped_ids` = ya inscritos (vía grupos); asignar puede reiniciar progreso.

### set_course_complement_materials
- **Scope:** `mcp.clients.courses.update`
- **Input:** `course_id`, `materials` (lista completa `[{url, name, file_type, date?}]`; `[]` limpia)
- **Upload:** `prepare_course_media_upload(purpose: "complement_material", filename, course_id)` → PUT → `file_url` en `materials[].url`
- **Output:** `complement_material` + `course`

### get_course_authoring_log / append_course_authoring_log
- **get Scope:** cualquiera de `AUTHORING_READ_SCOPES`
- **append Scope:** `mcp.clients.courses.update`
- **get Input:** `course_id` → bitácora completa
- **append Input:** `course_id`, `summary` (requerido), `details` (opcional)
- **Entrada:** `{id, at, by_user_id, summary, details?}` append-only en `courses.authoring_log`
- **Uso:** leer al inicio de un chat sobre el curso; append tras decisiones relevantes
- **Límites:** summary ≤ 500 chars, details ≤ 4000; append con lock. `course_payload` solo expone `authoring_log_count`.

### validate_course_for_publication
- **Success:** `ok`, `blockers`, `warnings` sin mutar estado

### publish_course_activity / publish_course
- **Scope/permiso:** `courses.publish`
- Reutiliza validaciones de Back Office (`update_status` / `change_status`)

### unpublish_course

- Scope `mcp.clients.courses.unpublish` + permiso personal + `mcp_write_enabled`.
- Input: `course_id`, `expected_version`, `confirmed: true` únicamente después de confirmar con el usuario.
- Despublica (estado `preview`); no elimina datos ni pide OTP.
