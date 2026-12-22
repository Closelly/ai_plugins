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
6. Scopes base: `mcp.clients.students.read`, `mcp.clients.progress.read`, `mcp.clients.reports.read`, `mcp.clients.export`, opcional `mcp.clients.pii.read` (contacto + valores de campos personalizados) y `mcp.clients.interactions.read` (niveles de texto filtrado).
7. Scopes analíticos por dominio (uno por familia de tools): `mcp.clients.activities.read`, `mcp.clients.assessments.read`, `mcp.clients.lena.conversations.read`, `mcp.clients.lena.metrics.read`, `mcp.clients.surveys.read`, `mcp.clients.challenges.read`, `mcp.clients.campaigns.read`, `mcp.clients.gamification.read`, `mcp.clients.news.read`, `mcp.clients.communications.read`, `mcp.clients.analytics.read`.
8. Scopes de autoría (opcionales, no en el conector base): `mcp.clients.courses.create`, `mcp.clients.courses.update`, `mcp.clients.courses.activities.write`, `mcp.clients.courses.publish`, `mcp.clients.courses.unpublish`. Además requieren `mcp_write_enabled` y permisos personales por User–business.

No usar este skill con `/mcp/internal` (ops Closelly).

## Privacidad y confirmación

No solicites identificadores gubernamentales; usa el ID técnico interno, no solicites códigos, contraseñas ni enlaces de acceso de estudiantes. El servidor filtra campos estructurados restringidos; no es garantía sobre el contenido de texto libre. Limita los resultados y los datos personales a la finalidad autorizada. Antes de borrar una actividad o despublicar un curso, identifica el nombre, ID e impacto, muestra la operación y espera un sí explícito para esa acción. No reutilices confirmaciones. No se admite eliminar cursos, estudiantes ni matrículas.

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
| PII (contacto) y valores de campos personalizados en consultas individuales / participantes autorizados | `mcp.clients.pii.read` (adicional) |
| Niveles `analytic` / `detailed` de evaluaciones y conversaciones | `mcp.clients.interactions.read` (adicional, con filtro aprobado) |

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

Las tools `export_course_progress` y `export_business_progress` generan un archivo JSON **versión 2** con todas las matrículas del alcance solicitado y columnas permitidas. No hace falta filtrar el resultado en el skill; el backend construye una proyección tipada antes de escribirlo.

- Campos permitidos: IDs técnicos (estudiante, curso y actividad), estados, progreso, puntuaciones, puntos, intentos, duración, fechas y conteos. El ID técnico permite relacionar los datos con consultas individuales autorizadas.
- No incluye nombres, contactos, identificadores gubernamentales, campos personalizados, certificados, enlaces de acceso, credenciales, respuestas crudas, evidencias ni texto de conversaciones.
- `export_course_progress(course_id, include_activity_detail?, include_lena_conversations?, exclude_test_users?)`: detalle de métricas de actividad y conteo de conversaciones opcional. No admite exportar mensajes o respuestas crudas.
- `export_business_progress(course_id?, exclude_test_users?)`: todas las matrículas del tenant o un curso autorizado.
- Respuesta: `download_url`, `expires_at`, `expires_in_seconds`, `rows`, `format`, `schema_version`. Archivo: `{schema_version: 2, business_id, course_id, as_of, unit: "enrollments", rows: [...], total}`.
- La descarga es una URL GET firmada de hasta 60 minutos, que quien la posee puede usar durante su vigencia. No publicarla ni compartirla fuera de la tarea autorizada. El servidor requiere un bucket privado aprobado, cifrado, limpieza programada y lifecycle de respaldo. Si no está disponible, informar el error; no usar otro almacenamiento ni un enlace inventado.
- Descargar el JSON para análisis programático si el host permite hacerlo, y generar informes/CSV/XLSX únicamente para el usuario autorizado. No copiar el JSON completo en la conversación.

## Conversaciones y evaluaciones: acceso por niveles

`search_lena_conversations` lista solo métricas y metadatos básicos. Usa `get_lena_conversation(conversation_id, access_level, page?, per_page?)` o `get_conversational_assessment(student_id, activity_id, access_level)`.

| Nivel | Datos | Permiso |
|---|---|---|
| `basic` (default) | IDs técnicos, conteos, estados y puntuaciones | Scope de la herramienta |
| `analytic` | Resúmenes/feedback filtrados de una interacción concreta | Scope de herramienta + `mcp.clients.interactions.read` + filtro aprobado |
| `detailed` | Mensajes filtrados (hasta 20 por página) o preguntas/feedback de evaluación filtrados | Mismos permisos, solicitud explícita y filtro aprobado |

Nunca busques transcripciones por vías alternativas (perfil 360, exportaciones, otro MCP). Si `privacy_status` indica `filter_unavailable` o `summary_unavailable`, usa solo los datos básicos devueltos e informa que el texto no está disponible. No intentes reconstruir datos ocultos. El filtrado reduce riesgo, no convierte datos en anónimos ni garantiza detección de toda información sensible.

## Tools (resumen)

Inventario actual: **57 tools** (35 lectura + 22 autoría).

| Tool | Uso | Respuesta clave |
|------|-----|-----------------|
| `get_business` | Tenant de la sesión | `id`, `name`, `cif`, `sub_domain`, `active` |
| `list_courses` | Descubrir cursos e ids | `courses[]` con `id`, `students_count`, `average_progress` |
| `list_groups` | Descubrir grupos (categorías no de sistema) | `groups[]` con `id`, `name`, `students_count` |
| `search_students` | Listar / buscar FrontUsers | filtros `student_id`, `query`, `active`, `course_id`, `progress_status`, `group_id`, `is_test`, `front_user_type`, `last_activity_from/to`, `custom_field`; `include_summary`; sin PII por defecto |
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
| `get_conversational_assessment` | Resultado de evaluación | métricas; feedback/preguntas filtrados en niveles superiores |
| `search_lena_conversations` | Buscar conversaciones LENA (sin transcripción) | `conversations[]` con turnos, sentimiento, outcome |
| `get_lena_conversation` | Detalle de una conversación LENA | `access_level`, mensajes filtrados y paginados solo en detailed |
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
- Business: export v2 de métricas minimizadas y enlace temporal. Internal conserva su flujo y contrato propio.
- Sin `json_config` administrativo.
