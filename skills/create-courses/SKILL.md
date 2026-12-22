---
name: create-courses
description: Playbook de Closelly MCP App para crear, editar, validar y publicar cursos con el connector /mcp/business. Descubre capacidades y schemas reales antes de escribir. Requiere scopes de autoría opcionales (consentimiento explícito). Invoca con /closelly o /LENA.
license: MIT
metadata:
  plugin_name: closelly-ai-plugins
  plugin_version: "1.17.0"
  plugin_display_name: Closelly MCP App
  mcp_server: closelly-business
  mcp_url: https://auth.closelly.com/mcp/business
  invoke: "/closelly or /LENA"
  extends: mcp-business
---

# Closelly MCP App — Crear cursos

Playbook de **autoría de cursos** sobre el mismo connector de `mcp-business` (`closelly-business`, `https://auth.closelly.com/mcp/business`). Comandos: **`/closelly`** o **`/LENA`**. Solo opera sobre el business de la sesión OAuth. No uses `/mcp/internal`.

Este skill **extiende** [`../mcp-business/SKILL.md`](../mcp-business/SKILL.md): connector, OAuth, contrato de respuesta y tools de lectura (`get_business`, `list_courses`, `get_course_detail`, ...) se describen allí y no se repiten.

## Reglas obligatorias

1. **Descubrir antes de actuar.** El primer paso de toda tarea de autoría es `get_course_authoring_capabilities`; después `get_course_authoring_schema` para el tipo de objeto que se va a escribir. Usa **solo** los nombres de tool, campos, enums y límites que esas respuestas y el `tools/list` del connector devuelvan. **No inventes** tools, campos, tipos de actividad ni valores.
2. **Si una tool no está en `tools/list`** (backend aún no desplegado, tenant sin la capacidad o scope no concedido), dilo y detente en ese paso. No simules la operación con otra tool.
3. **Diseño pedagógico:** si el usuario pide diseñar brief, curriculum, objetivos o actividades sin un plan ya aprobado, sigue [`../instructional-design/SKILL.md`](../instructional-design/SKILL.md) y vuelve aquí solo para persistir tras confirmación.
4. **Despublicar o eliminar una actividad solo con confirmación humana específica.** Describe el cambio, curso, actividad (si aplica), identificadores e impacto. Espera un sí explícito antes de ejecutar. Nunca solicites OTP ni credenciales.
5. **Fuera de alcance, sin excepción:** eliminar cursos, secciones o alumnos y matricular/asignar usuarios. Para esas operaciones fuera de alcance, remite al backoffice. Eliminar una actividad individual solo si existe `delete_course_activity` y tras confirmar.
6. **No pedir ni auto-solicitar scopes de escritura.** El plugin conecta solo con scopes base de lectura. Si falta un scope, informa cuál falta y que el usuario/admin debe dar consentimiento explícito reconectando el connector; no intentes forzar el flujo OAuth ni reutilizar credenciales.
7. **El tenant sale del token.** Nunca pases `business_id` de otro negocio.
8. **Confirmación humana antes de lo irreversible o visible a estudiantes:** `publish_course_activity`, `publish_course`, `unpublish_course`, `delete_course_activity`. Muestra el resumen de lo que cambiará y espera un "sí" explícito en ese turno.

## Scopes (opcionales, fuera de los base)

No están en `baseScopes` de `.mcp.json` / `mcp.json` / `config/mcp.business.json`. Se piden solo cuando el usuario quiere escribir.

| Scope | Familia de tools (referencial) |
|-------|--------------------------------|
| `mcp.clients.courses.create` | `create_course` |
| `mcp.clients.courses.update` | `update_course`, `create_course_section`, `update_course_section`, `reorder_course_content`, `list_course_test_users`, `set_course_test_users`, `set_course_complement_materials`, `append_course_authoring_log` |
| `mcp.clients.courses.activities.write` | `create_course_activity`, `update_course_activity`, `delete_course_activity`, `add_activity_to_course` |
| `mcp.clients.courses.publish` | `validate_course_for_publication`, `publish_course_activity`, `publish_course` |
| `mcp.clients.courses.unpublish` | `unpublish_course` |

La tabla es orientativa. La fuente de verdad del scope exigido por cada tool es `get_course_authoring_capabilities`. Un error `insufficient_scope` significa: informar el scope faltante y detenerse (no reintentar en bucle).

Lectura base (`mcp.clients.progress.read`, `mcp.clients.students.read`) sigue sirviendo para `list_courses` y `get_course_detail`.

## Tools de autoría

Inventario orientativo. Verifícalo contra `tools/list`.

| Fase | Tool | Uso |
|------|------|-----|
| Descubrimiento | `get_course_authoring_capabilities` | Qué puede hacer este tenant/sesión: tools habilitadas, scopes concedidos, límites |
| Descubrimiento | `get_course_authoring_schema` | Schema real de curso, sección y actividad (campos, tipos, enums) |
| Curso | `create_course` | Crear curso (borrador) |
| Curso | `update_course` | Editar metadatos del curso |
| Estructura | `create_course_section` / `update_course_section` | Secciones |
| Contenido | `create_course_activity` / `update_course_activity` | Actividades |
| Contenido | `add_activity_to_course` | Vincular una actividad a curso/sección |
| Contenido | `reorder_course_content` | Reordenar secciones y actividades |
| Publicación | `validate_course_for_publication` | Pre-chequeo; devuelve bloqueantes/advertencias |
| Publicación | `publish_course_activity` | Publicar una actividad |
| Publicación | `publish_course` | Publicar el curso |
| Despublicación | `unpublish_course` | Despublicar con confirmación explícita y versión vigente |

Los argumentos exactos de cada tool no se documentan aquí a propósito: se leen de `get_course_authoring_schema` y de la `inputSchema` de `tools/list`.

## Producción de recursos de una actividad

Si ya hay un objetivo o plan y faltan tarjetas, video, audio, documentos o preguntas, usa [create-activities](../create-activities/SKILL.md) para producir los archivos. El ZIP HTML se prepara con [closelly-interactive](../closelly-interactive/SKILL.md). Vuelve a este flujo para persistir los recursos mediante el schema y las herramientas disponibles.

## Diseño instruccional

El playbook pedagógico vive en [`../instructional-design/SKILL.md`](../instructional-design/SKILL.md) (entrevista, catálogo de actividades ↔ `content_type`, plantilla de plan, handoff).

- Si llega un brief incompleto o piden “diseña / estructura / curriculum / actividades”: usa ese skill primero.
- Este skill se limita al flujo operativo MCP: descubrir → persistir lo aprobado → validar → publicar/despublicar.
- No improvises taxonomías ni `content_type` fuera del schema; el catálogo pedagógico es orientativo y se recorta al schema real.

## Flujo operativo (esqueleto)

Detalle y checklist en [references/authoring-flow.md](references/authoring-flow.md).

1. **Contexto (lectura):** `get_business` → `list_courses` (evitar duplicados; nunca pedir `course_id` si se puede listar) → `get_course_detail` si se edita un curso existente.
2. **Descubrimiento de autoría:** `get_course_authoring_capabilities` → `get_course_authoring_schema`. Confirma qué tools y scopes están disponibles. Si falta algo, informa y detente o reduce el alcance.
3. **Brief / plan pedagógico:** si falta diseño, deriva a `instructional-design`; si el usuario ya trae estructura, reúne campos obligatorios del schema real.
4. **Plan MCP:** presenta el plan (curso → secciones → actividades con `content_type` reales) y espera aprobación antes de escribir.
5. **Contexto:** si el curso ya existe, `get_course_authoring_log` al inicio; `append_course_authoring_log` tras decisiones. Testers con `set_course_test_users`. Complementarios con `set_course_complement_materials`.
6. **Crear/editar en orden:** `create_course` → `create_course_section` (por sección) → `create_course_activity` → `add_activity_to_course` → `reorder_course_content`. Para cambios, `update_*`. Tras cada bloque, verifica con `get_course_detail`.
6. **Validar:** `validate_course_for_publication`. Reporta bloqueantes y advertencias; corrige o pide decisión. No publiques con bloqueantes.
7. **Publicar (opcional, con confirmación explícita):** `publish_course_activity` (las que apliquen) → `publish_course`. Verifica el estado final con `get_course_detail`.
8. **Despublicar (solo si se pide):** flujo de confirmación de abajo.

Idempotencia: antes de crear, comprueba con `list_courses`/`get_course_detail` que no existe ya lo que vas a crear. Si una escritura falla a medias, relee el estado antes de reintentar; no dupliques.

## Despublicar o eliminar una actividad

1. Identifica el curso, la actividad cuando corresponda, sus IDs y el estado/versionado actuales.
2. Explica el efecto concreto al usuario y espera una confirmación explícita para esa acción; no infieras el consentimiento de una petición anterior ni lo reutilices.
3. Para despublicar, invoca `unpublish_course` con `confirmed: true` y `expected_version` vigente. No pidas códigos OTP. Si el backend instalado todavía exige OTP, detente e indica que requiere actualización.
4. Para eliminar una actividad individual, solo si existe `delete_course_activity`, usa sus argumentos reales después de confirmar. No elimines cursos, secciones, alumnos ni matrículas.
5. Verifica el resultado. Si cambia la versión o el alcance, relee y vuelve a confirmar.

## Errores y límites

- `insufficient_scope`, `forbidden_tenant`, `mcp_disabled`, `Course not found`: contrato en `mcp-business`. En autoría, `insufficient_scope` → informar scope faltante, sin reintentar.
- Errores de validación del schema: corrige solo el campo señalado; no reintentes con valores inventados.
- No hay tools de borrado ni de matrícula en este skill; no las busques en `tools/list` para usarlas.

## Invocación

`/closelly` y `/LENA` enrutan aquí cuando la petición es crear/editar/publicar/despublicar un curso (ver `commands/`). Para consultas de estudiantes, progreso y analytics usa `mcp-business`.
