# create-courses — checklist operativo

Esqueleto de flujo. Los campos de cada objeto **no** se definen aquí: se leen de `get_course_authoring_schema`. Las tools disponibles se leen de `get_course_authoring_capabilities` y `tools/list`.

> Diseño pedagógico: ver [`../../instructional-design/SKILL.md`](../../instructional-design/SKILL.md). Este checklist solo cubre la persistencia MCP.

## 0. Pre-vuelo

- [ ] Connector `closelly-business` conectado (OAuth de User, `business.mcp_enabled = true`).
- [ ] `tools/list` incluye las tools de autoría. Si no, informar y parar.
- [ ] Scopes de escritura concedidos por consentimiento explícito. Si no, informar cuáles faltan; no solicitarlos automáticamente.

## 1. Contexto

| Paso | Tool | Resultado |
|------|------|-----------|
| 1.1 | `get_business` | Confirmar tenant |
| 1.2 | `list_courses` | Evitar duplicados; obtener ids |
| 1.3 | `get_course_detail` | Solo si se edita un curso existente |

## 2. Descubrimiento de autoría

| Paso | Tool | Resultado |
|------|------|-----------|
| 2.1 | `get_course_authoring_capabilities` | Tools habilitadas, scopes, límites |
| 2.2 | `get_course_authoring_schema` | Schema real de curso/sección/actividad |

Registrar qué operaciones están disponibles y recortar el plan a ellas.

## 3. Brief

- [ ] Si falta diseño pedagógico: seguir `instructional-design` (entrevista + plan) y obtener confirmación.
- [ ] Reunir campos obligatorios según el schema real.
- [ ] Recortar `content_type` al catálogo real de `get_course_authoring_schema`.

## 4. Plan y aprobación

- [ ] Mostrar árbol propuesto: curso → secciones → actividades.
- [ ] Obtener aprobación explícita antes de escribir.

## 5. Escritura (orden)

| Orden | Tool | Scope referencial |
|-------|------|-------------------|
| 1 | `create_course` | `mcp.clients.courses.create` |
| 2 | `create_course_section` | `mcp.clients.courses.update` |
| 3 | `create_course_activity` | `mcp.clients.courses.activities.write` |
| 4 | `add_activity_to_course` | `mcp.clients.courses.activities.write` |
| 5 | `reorder_course_content` | `mcp.clients.courses.update` |
| edición | `update_course`, `update_course_section`, `update_course_activity` | según tool |

- [ ] Verificar con `get_course_detail` tras cada bloque.
- [ ] Ante fallo parcial: releer estado antes de reintentar (sin duplicar).

## 6. Validación

- [ ] `validate_course_for_publication` (`mcp.clients.courses.publish`).
- [ ] Sin bloqueantes antes de continuar. Advertencias: decisión del usuario.

## 7. Publicación (confirmación explícita)

- [ ] Resumen de lo que se publicará y quién lo verá.
- [ ] "Sí" explícito del usuario.
- [ ] `publish_course_activity` (las que apliquen) → `publish_course`.
- [ ] Verificar estado final con `get_course_detail`.

## 8. Despublicación o eliminación de actividad

- [ ] Leer curso, actividad si aplica, IDs y versión del recurso.
- [ ] Mostrar la consecuencia concreta y esperar confirmación explícita.
- [ ] Para despublicar, `unpublish_course` con `confirmed: true` y `expected_version` vigente; nunca solicitar OTP.
- [ ] Para una actividad individual, usar `delete_course_activity` solo si está disponible y se confirmó esa actividad.
- [ ] Verificar estado con `get_course_detail`; si cambia el alcance o la versión, volver a confirmar.

## Fuera de alcance

- Eliminar cursos, secciones, alumnos o matrículas.
- Matricular o asignar usuarios.
- Solicitar scopes automáticamente o modificar la conexión OAuth.

## Contexto, testers y complementarios

| Paso | Tool | Notas |
|------|------|-------|
| Retomar curso | `get_course_authoring_log` | Leer bitácora completa |
| Registrar decisión | `append_course_authoring_log` | summary + details opcionales |
| Testers | `search_students` → `set_course_test_users` | Solo is_test; no matrícula general |
| Complementarios | `prepare` purpose `complement_material` → `set_course_complement_materials` | Lista completa; [] limpia |
| Cerrar | `update_course` patch `opened` | Requiere actividades publicadas |
| Mover/reordenar | `add_activity_to_course` / `reorder_course_content` | IDs inexistentes → not_found |
