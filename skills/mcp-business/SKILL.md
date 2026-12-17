---
name: mcp-business
description: Playbook for Closelly MCP Business (/mcp/business). Single-tenant client tools, PII scopes, progress metrics. Use with client connector.
---

# Closelly MCP Business

Instrucciones para usar el MCP de empresa (cliente). Solo el business de la sesión OAuth. El plugin portable incluye este skill y el MCP Business; el usuario solo debe autorizar la conexión de su cuenta Closelly.

## Distribución

- ChatGPT/Codex: instala **Closelly MCP App** como un solo plugin. El host descubre `skills/` y `mcp.json` en la raíz. Autoriza Closelly Business mediante OAuth; no necesitas instalar otro skill ni añadir otro connector manualmente.
- Claude Code: instala desde el marketplace del repositorio; la configuración de compatibilidad es `.mcp.json`.
- Otros hosts sin soporte de bundles: usa la distribución independiente del skill y conecta el MCP manualmente.

Si la conexión no está disponible, solicita al usuario que la autorice o reconecte desde el host. No pidas tokens, contraseñas ni códigos en el chat. No cambies a otro MCP ni inventes resultados.

## Conectar MCP

1. Autoriza el MCP Business incluido en el plugin (`https://auth.closelly.com/mcp/business`). Solo en hosts sin soporte del bundle, añade manualmente ese endpoint.
2. OAuth: `/oauth/login` con **User** (email + password), no InternalCredential.
3. Si el User tiene varios businesses con `mcp_enabled`, elegir uno; si tiene uno, se selecciona solo.
4. Reconexión (ChatGPT/Claude/etc.): siempre pide login de nuevo; no reutiliza la sesión OAuth previa, para poder cambiar de cuenta o de empresa.
5. Prerrequisito: `business.mcp_enabled = true`.
6. Scopes base: `mcp.clients.students.read`, `mcp.clients.progress.read`, `mcp.clients.reports.read`, `mcp.clients.export`, opcional `mcp.clients.pii.read` (contacto + valores de campos personalizados) y `mcp.clients.interactions.read` (texto de conversaciones / respuestas crudas de evaluaciones).
7. Scopes analíticos por dominio (uno por familia de tools): `mcp.clients.activities.read`, `mcp.clients.assessments.read`, `mcp.clients.lena.conversations.read`, `mcp.clients.lena.metrics.read`, `mcp.clients.surveys.read`, `mcp.clients.challenges.read`, `mcp.clients.campaigns.read`, `mcp.clients.gamification.read`, `mcp.clients.news.read`, `mcp.clients.communications.read`, `mcp.clients.analytics.read`.
8. Scopes de autoría (opcionales, no en el conector base): `mcp.clients.courses.create`, `mcp.clients.courses.update`, `mcp.clients.courses.activities.write`, `mcp.clients.courses.publish`, `mcp.clients.courses.unpublish`. Además requieren `mcp_write_enabled` y permisos personales por User–business.

No usar este skill con `/mcp/internal` (ops Closelly).

## Privacidad y confirmación

No pidas ni busques por RUT u otros identificadores gubernamentales, no solicites códigos, contraseñas ni enlaces de acceso de estudiantes. El servidor filtra campos estructurados restringidos; no es garantía sobre el contenido de texto libre. Limita los resultados y los datos personales a la finalidad autorizada. Antes de borrar una actividad o despublicar un curso, identifica el nombre, ID e impacto, muestra la operación y espera un sí explícito para esa acción. No reutilices confirmaciones. No se admite eliminar cursos, estudiantes ni matrículas.

## Audiencia

Administradores del cliente: estudiantes, progreso y reportes **solo de su tenant**. Nunca pasar `business_id` de otro negocio; el tenant viene del token.

## Contrato de respuesta

- JSON en `result.content[0].text`.
- Errores tool: `{ "error": "...", "message": "..." }` o `{ "error": "Course not found" }` / `{ "error": "Student not found" }`.
- Errores de acceso: `insufficient_scope`, `forbidden_tenant`, `mcp_disabled`.
- Paginación: `{ "page", "per_page", "total" }`.
- Métricas (`metrics` / `progress`): `total`, `not_started`, `in_progress`, `completed`, `completion_percentage`, `average_progress`.
- **`unit: "enrollments"`**: `metrics.total` son matrículas (pares usuario–curso), no personas únicas. Ver `total_students` / `students_with_enrollments`.

### Envelope analítico (tools de analytics expandidas)

Las 18 tools analíticas (`get_student_activity_progress`, evaluaciones, LENA, encuestas, desafíos, campañas, gamificación, noticias, comunicaciones, engagement) envuelven la respuesta en un contrato versionado. Los datos útiles viven en `result`:

```json
{
  "schema_version": 1,
  "business_id": 106,
  "as_of": "2026-08-13T18:00:00Z",
  "from_date": null,
  "to_date": null,
  "grain": "conversation",
  "unit": "conversations",
  "definitions": {},
  "data_quality": { "status": "ready", "freshness_at": "2026-08-13T18:00:00Z", "warnings": [] },
  "result": { }
}
```

- `grain` describe la unidad de la fila (`activity_attempt`, `conversation`, `survey`, `challenge_submission`, `campaign`, `ranking_position`, `student`, `article_view`, `communication`, …).
- `data_quality.status` es `ready` sin advertencias o `partial` cuando hay `warnings` (p. ej. comunicaciones y engagement declaran límites de semántica de entrega y de canal/dispositivo histórico).
- `definitions` documenta métricas derivadas (p. ej. DAU/WAU/MAU en `get_engagement_summary`).

## Scopes por tool

| Tool | Scope mínimo |
|------|--------------|
| `get_business`, `search_students`, `get_student`, `list_groups` | `mcp.clients.students.read` |
| `list_courses`, `get_progress`, `get_student_progress`, `get_student_activity`, `get_course_detail`, `get_course_progress_summary`, `list_sence_implementations`, `get_sence_implementation`, `get_sence_implementation_syncs`, `get_sence_implementation_declarations` | `mcp.clients.progress.read` |
| `get_reports_summary` (incl. bloque `engagement`) | `mcp.clients.reports.read` |
| `export_course_progress`, `export_business_progress` | `mcp.clients.export` |
| `get_student_activity_progress` | `mcp.clients.activities.read` |
| `get_conversational_assessment` | `mcp.clients.assessments.read` |
| `search_lena_conversations`, `get_lena_conversation` | `mcp.clients.lena.conversations.read` |
| `get_lena_metrics` | `mcp.clients.lena.metrics.read` |
| `list_surveys`, `get_survey_summary` | `mcp.clients.surveys.read` |
| `list_challenges`, `get_challenge_summary` | `mcp.clients.challenges.read` |
| `list_campaigns`, `get_campaign_summary`, `get_campaign_ranking` | `mcp.clients.campaigns.read` |
| `get_student_gamification` | `mcp.clients.gamification.read` |
| `list_news`, `get_news_engagement` | `mcp.clients.news.read` |
| `get_communications_summary`, `search_communications` | `mcp.clients.communications.read` |
| `get_engagement_summary` | `mcp.clients.analytics.read` |
| `get_course_authoring_capabilities`, `get_course_authoring_schema`, `validate_course_for_publication` | cualquiera de lectura de progreso **o** scopes de autoría |
| `create_course` | `mcp.clients.courses.create` + permiso personal + `mcp_write_enabled` |
| `update_course`, `create_course_section`, `update_course_section`, `list_course_test_users`, `set_course_test_users`, `set_course_complement_materials`, `append_course_authoring_log` | `mcp.clients.courses.update` + permiso |
| `get_course_authoring_log` | cualquiera de lectura de progreso **o** scopes de autoría |
| `create_course_activity`, `update_course_activity`, `delete_course_activity`, `prepare_course_media_upload`, `add_activity_to_course`, `reorder_course_content` | `mcp.clients.courses.activities.write` (+ `courses.update` personal) |
| `publish_course`, `publish_course_activity` | `mcp.clients.courses.publish` |
| `unpublish_course` | `mcp.clients.courses.unpublish` |
| PII (contacto) y valores de campos personalizados en listados / detalle / export / participantes | `mcp.clients.pii.read` (adicional) |
| Texto de conversaciones (`include_message_text`, `get_lena_conversation` con `content_mode=full`), respuestas crudas (`include_assessment_answers`) y feedback/reportes de evaluación (`get_conversational_assessment`) | `mcp.clients.interactions.read` (adicional) |

## Autoría de cursos (escritura)

Prerrequisitos: `business.mcp_enabled` **y** `business.mcp_write_enabled`, scopes OAuth de escritura, permisos personales en `businesses_users.mcp_permissions`.

1. `get_course_authoring_capabilities` → `get_course_authoring_schema`.
2. Crear/editar borradores (`create_course`, secciones, actividades). Multimedia: `prepare_course_media_upload` (URLs temporales; opcional `activity_id` si es update) → **HTTP PUT** a `upload_url` → `create_course_activity` / `update_course_activity` con `content.url` = `file_url` temporal (esas tools reprocesan al destino definitivo y borran el temp). Crear **no** publica.
3. Cerrar curso terminado: `update_course` con `patch: { opened: false }` (exige actividades publicadas, sin deshabilitadas/programadas; falla con `validation_error` si no). Reabrir: `opened: true`.

3b. Usuarios test del curso: filtrar con `search_students` (`is_test` + `active`), asignar con `set_course_test_users` (reemplazo completo; `[]` limpia) y listar con `list_course_test_users`. No es matrícula general.
3c. Documentos complementarios: `prepare_course_media_upload(purpose: "complement_material")` → PUT → `set_course_complement_materials` (lista completa; `[]` limpia).
3d. Bitácora AI: al retomar un curso llamar `get_course_authoring_log`; tras decisiones relevantes `append_course_authoring_log(summary, details?)`. También viene en `get_course_detail` / payloads de autoría.

4. `validate_course_for_publication` → `publish_course_activity` / `publish_course` solo con confirmación del usuario.
5. Eliminar actividad: `delete_course_activity` solo tras confirmación explícita del curso, actividad e impacto. Sin eliminar cursos ni matricular.
6. Despublicar: muestra nombre, ID e impacto del curso y espera confirmación explícita del usuario. Llama `unpublish_course` con `confirmed: true` y `expected_version` vigente; no solicita OTP ni borra el curso.

### Portada de curso

Preparar con `prepare_course_media_upload(purpose: "course_image", filename: …, course_id: …)`
y subir el binario a `upload_url` con los `headers` devueltos. Tras HTTP 200/204, llamar
`update_course` con `patch: {image_url: file_url}` y `expected_version` actual; el prepare devuelve
`next_tool` y `next_arguments` listos. Para crear un curso con portada, preparar sin `course_id`
y pasar `image_url: file_url` y `name` a `create_course`. Verificar `image_url` definitivo en la
respuesta. Para reemplazar repetir el flujo; para quitar enviar `patch: {image_url: ""}`.

### Imágenes en Tarjetas de contenido

Usar `ContentCanvas` (Tarjetas de contenido); `ContentImage` (Carrusel de fotos) está deprecado
y no se puede crear/editar por MCP. Consultar el schema filtrado por `ContentCanvas`.
Preparar cada PNG/SVG con `prepare_course_media_upload(purpose: "image", filename: …, course_id: …)`;
hacer PUT binario a `upload_url` con los `headers` devueltos. Tras HTTP 200/204, reunir los
`file_url` en `canvas_cards: [{body_url: file_url}, …]`, al mismo nivel que `content`, y llamar
`create_course_activity` con `content_type: "ContentCanvas"`. No usar `url_images`, `children`
ni `genially_file`. PNG: `content.body_type: "url-png"`; SVG: `"url"`. El orden inicial es el del arreglo.
La respuesta incluye `activity.content.canvas_cards` con IDs y URLs definitivas: verificar
que se guardaron todas las tarjetas. Para actualizar, `patch.canvas_cards` es la lista completa:
conservar IDs de las que se mantienen, usar `index` para reordenarlas y omitir IDs para nuevas.
Las omitidas se eliminan; omitir el campo entero conserva todas. La lista no puede estar vacía.
Si la conexión no expone `canvas_cards`, necesita la actualización del MCP; un borrador vacío
fallará con `cards empty`. Ver `docs/mcp_course_authoring.md` para un ejemplo de cuatro imágenes.


### Evidencias (pregunta abierta, fotografía y video)

Usar `ContentTextEvidence` (Pregunta abierta), `ContentImageEvidence` (Evidencia en fotografía) y
`ContentVideoEvidence` (Evidencia en video). El alumno entrega la evidencia; no usar
`prepare_course_media_upload` ni `content.url`/`url_images`. Opcional:
`content.approval_requirements` con los criterios de corrección. Requieren corrección humana.
`ContentAudioEvidence` no está habilitada en MCP. `ContentArticle` (Artículo) no existe en el
producto actual: el schema lo lista en `deprecated_activity_types` / `non_creatable_activity_types`
y `create_course_activity` lo rechaza.

### Quiz conversacional LENA (`ContentAssistantQuiz`)

Las preguntas van en `assistant_quiz_questions` **al mismo nivel que `content`** (no dentro de
`content` ni como `children`). Consultar el schema filtrado por `ContentAssistantQuiz`.
Al crear, el arreglo es obligatorio (`question` requerido; `points` default 1; `index` default =
posición en el arreglo). `content.prompt` y `content.approved_with` son opcionales. La respuesta
incluye `activity.assistant_quiz_questions` con IDs: verificar que se guardaron todas. Para
actualizar, `patch.assistant_quiz_questions` es la lista completa (conservar `id`, omitir para
nuevas; omitidas se eliminan junto con feedbacks de aprendices); sin el campo no se tocan las
preguntas. Ver `docs/mcp_course_authoring.md`.

Errores de escritura: `mcp_write_disabled`, `forbidden_permission`, `conflict`, `validation_error`, `invalid_argument`.

## Flujo recomendado (3 niveles)

1. **Descubrimiento:** `get_business` → `list_courses` → `list_groups` → `search_students` (usa `include_summary` para traer perfil resumido + grupos + sesiones).
2. **SENCE:** `list_sence_implementations` → `get_sence_implementation` → historial/declaraciones según necesidad.
3. **Análisis:** `get_reports_summary` (con `from_date`/`to_date`/`group_by` para el bloque `engagement`) → `get_progress` / `get_course_progress_summary` → `get_student` / `get_student_progress` / `get_student_activity`.
4. **Exportación:** `export_course_progress` / `export_business_progress` → entregar al usuario el `download_url` del archivo `.json` (no incrustar el contenido en la conversación). El enlace **caduca a los 60 minutos**.
5. **Autoría (si habilitada):** ver sección anterior.

Nunca pedir un `course_id` al usuario si puedes obtenerlo con `list_courses`.

## Exportaciones (archivo .json descargable)

Las tools de export **no** devuelven el dataset en el chat. Generan un **archivo `.json`** en S3 con **todos los datos completos** (sin filtros ni paginación) para análisis posteriores. La respuesta MCP solo trae metadatos de descarga.

| Campo de respuesta | Significado |
|--------------------|-------------|
| `file_name` | Nombre del `.json` |
| `download_url` | URL firmada GET para descargar el archivo |
| `expires_at` / `expires_in_seconds` | Caducidad del enlace (**60 min** / `3600`) |
| `format` | Siempre `json` |
| `rows` | Cantidad de filas/usuarios en el archivo |

**Uso obligatorio del LLM/cliente:** llamar la tool → descargar `download_url` → analizar el `.json`. Si el enlace expiró, volver a llamar la tool.

### `export_course_progress` — estructura del `.json`

Archivo completo del curso (todos los asignados). Envelope:

```json
{
  "course_id": 15,
  "business_id": 106,
  "as_of": "2026-08-12T15:00:00Z",
  "include_activity_detail": true,
  "include_pii": false,
  "export": {
    "course": { "id": 15, "name": "...", "sections": [{ "activities": [] }] },
    "users": [
      {
        "id": 1,
        "name": "...",
        "lastname": "...",
        "course_status": "completed",
        "progress_percent": 100.0,
        "user_activities": [{ "activity_id": 10, "status": "completed", "grade": 90.0 }]
      }
    ]
  }
}
```

- Por defecto sin datos de contacto (los nombres/IDs internos siguen siendo datos personales) (`email`/`phone` omitidos; RUT nunca se incluye como campo estructurado). Con `include_pii: true` + scope `mcp.clients.pii.read` se incluyen.
- `include_activity_detail: false` omite `user_activities` (archivo más liviano).
- `include_lena_conversations: true` agrega `lena_conversations` (chat de curso + de actividades: quiz/role play) por usuario.
- `include_assessment_answers: true` agrega respuestas crudas (`assessment_answers`/`test_answers`) y `include_message_text: true` conserva el texto de los mensajes; ambos requieren `mcp.clients.interactions.read` (sin ese scope → `insufficient_scope`).
- `exclude_test_users: true` omite usuarios `is_test`.

### `export_business_progress` — estructura del `.json`

Snapshot de matrículas (`unit: enrollments`), todas las filas:

```json
{
  "business_id": 106,
  "as_of": "2026-08-12T15:00:00Z",
  "unit": "enrollments",
  "total": 500,
  "include_pii": false,
  "rows": [
    {
      "student_id": 1,
      "course_id": 15,
      "course_name": "...",
      "status": "initiated",
      "progress_percent": 40.0,
      "assignment_date": "...",
      "initiated_date": "...",
      "completed_date": null,
      "last_activity_at": "...",
      "active": true,
      "name": "..."
    }
  ]
}
```

- Sin `include_pii`: sin `email`/`phone`; RUT nunca se incluye como campo estructurado (se puede conservar `name`).
- Opcional `course_id` para limitar a un curso; sin él exporta **todas** las matrículas del tenant.
- Opcional `exclude_test_users: true` para omitir usuarios `is_test`.

## Tools (resumen)

Inventario actual: **57 tools** (35 lectura + 22 autoría).

| Tool | Uso | Respuesta clave |
|------|-----|-----------------|
| `get_business` | Tenant de la sesión | `id`, `name`, `cif`, `sub_domain`, `active` |
| `list_courses` | Descubrir cursos e ids | `courses[]` con `id`, `students_count`, `average_progress` |
| `list_groups` | Descubrir grupos (categorías no de sistema) | `groups[]` con `id`, `name`, `students_count` |
| `search_students` | Listar / buscar FrontUsers | filtros `query`, `active`, `course_id`, `progress_status`, `group_id`, `is_test`, `front_user_type`, `last_activity_from/to`, `custom_field`; `include_summary`; sin PII por defecto |
| `get_student` | Perfil consolidado / vista 360 | No devuelve enlaces de acceso; opcional `include: ["360"]`; PII/interactions según scope |
| `get_student_progress` | Avance de una persona | `courses[]` con % y fechas |
| `get_student_activity` | Timeline transversal de una persona | `events[]` (sesiones, vistas, actividades, conversaciones), metadatos sin texto |
| `get_progress` | Métricas globales o por curso | `unit`, `total_enrollments`, `metrics` |
| `get_course_progress_summary` | Resumen rico de un curso | buckets, `stale_in_progress` |
| `get_course_detail` | Estructura curso propio | `sections`, `metrics` |
| `get_reports_summary` | Dashboard (+ `engagement` opcional) | usuarios, matrículas, `progress_by_course`, `definitions`, `engagement` |
| `export_course_progress` | Archivo `.json` completo de un curso (descargar; enlace 60 min) | `download_url`, `expires_at`, `rows` |
| `export_business_progress` | Archivo `.json` de matrículas (descargar; enlace 60 min) | `download_url`, `expires_at`, `rows` |
| `list_sence_implementations` | Implementaciones SENCE del tenant | `implementations[]`, `course_ids`, `declaration_signatures_synced_at` |
| `get_sence_implementation` | Detalle de implementación + estado de sync | `declarations`, `last_sync`, `last_scheduled_sync` |
| `get_sence_implementation_syncs` | Historial DJ por implementación | `syncs[]`, filtros `source/status/from_date/to_date` |
| `get_sence_implementation_declarations` | DJs de la implementación | `declarations[]`; `include_pii` requiere `mcp.clients.pii.read` |

### Tools analíticas expandidas (envelope analítico)

| Tool | Uso | Respuesta clave (`result`) |
|------|-----|-----------------|
| `get_student_activity_progress` | Detalle por actividad de un estudiante | `activities[]` con estado, intentos, score, puntos, fechas |
| `get_conversational_assessment` | Resultado de quiz asistido o role play | `criteria`/`scenario`, `score_percentage`; feedback/reporte con `interactions.read` |
| `search_lena_conversations` | Buscar conversaciones LENA (sin transcripción) | `conversations[]` con turnos, sentimiento, outcome |
| `get_lena_conversation` | Detalle de una conversación LENA | insights; `messages[]` solo con `content_mode=full` + `interactions.read` |
| `get_lena_metrics` | Métricas agregadas de LENA | usuarios únicos, conversaciones, turnos, `by_surface`/`by_channel`/`by_sentiment`/`by_outcome` |
| `list_surveys` | Encuestas del business + participación | `surveys[]` con `assigned`, `started`, `completed` |
| `get_survey_summary` | Definición y participación de una encuesta | `questions[]`, `response_rate` (sin respuestas abiertas individuales) |
| `list_challenges` | Desafíos y participación | `challenges[]` con estados y conteos |
| `get_challenge_summary` | Detalle de un desafío por participante | `participants[]` (PII opcional), `states`, `reward` |
| `list_campaigns` | Campañas con misiones/equipos | `campaigns[]` con conteos |
| `get_campaign_summary` | Resumen de campaña | `teams[]`, `missions[]`, puntos y posiciones |
| `get_campaign_ranking` | Ranking de equipos (e individual) | `teams[]`; `individual[]` con `include_individual: true` |
| `get_student_gamification` | Puntos, nivel y medallas | `total_points`, `level`, `medals[]` |
| `list_news` | Noticias/artículos + engagement | `news[]` con `views`, `unique_viewers`, `favorites` |
| `get_news_engagement` | Engagement por usuario de una noticia | `views[]` (PII opcional) |
| `get_communications_summary` | Resumen de notificaciones/comunicaciones | totales de envío/entrega/apertura, `by_type` |
| `search_communications` | Metadata de comunicaciones (sin contenido) | `communications[]` con estados de envío |
| `get_engagement_summary` | KPIs de sesiones | activos, sesiones, DAU/WAU/MAU, stickiness, duración |

Detalle: [tools-reference.md](tools-reference.md).  
Ejemplos: [examples.md](examples.md).

## vs MCP Internal (ops)

- Business es **single-tenant**; Internal ve toda la plataforma.
- Las 4 tools SENCE existen en ambos MCP. Business infiere el tenant desde OAuth; Internal permite `business_id` explícito.
- `get_course_detail` existe en ambos, pero Business rechaza cursos de otro business (`Course not found`).
- Export Business: `export_course_progress` / `export_business_progress` → `.json` en S3 + `download_url` (60 min). `export_course_progress` puede incluir chats LENA (`include_lena_conversations`); el texto de los mensajes y las respuestas crudas de evaluaciones requieren `mcp.clients.interactions.read`. Internal: `export_course_progress` / `export_business_progress` → mismo patrón S3; PII e interacciones incluidas sin scopes extra (ops).
- Sin `json_config` administrativo.
