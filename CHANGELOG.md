# Changelog

El versionado sigue [Semantic Versioning](https://semver.org/).

## 1.18.3

- Quita `claude-directory/.claude-plugin/icon.png`. El directorio de Claude rechazó 1.18.2 porque la revisión automática no puede comprobar esa imagen. El icono de la ficha se sube en el portal.
- En esa carpeta, los skills dejan de nombrar archivos o extensiones de imagen y fuente. El mensaje de rechazo cuenta esas menciones junto con el icono.
- El paquete del directorio queda en Markdown, JSON y licencia. La raíz conserva el icono para el marketplace de Claude Code.

## 1.18.2

- Agrega `claude-directory/`, el paquete que el directorio de Claude puede leer sin organización Verified: Markdown, JSON, licencia e icono PNG.
- El manifest de ese paquete declara `privacyPolicyUrl`. `.mcp.json` deja solo `type` y `url`.
- El resto del repositorio, incluidos ChatGPT, los ejemplos interactivos y el script de empaquetado, no entra en esa carpeta.

## 1.18.1

- Quita `icon` de `.claude-plugin/plugin.json`. El sync de marketplaces de Claude lo marca como clave desconocida y lo descarta.
- Deja el logo de la ficha de Claude en `.claude-plugin/icon.png`, la ruta que el directorio busca cuando el manifest no declara `icon`.

## 1.18.0

- Nombre visible del plugin: **Closelly Plugin** en Claude Marketplace y en ChatGPT/Codex.
- La clave del connector MCP pasa de `closelly-business` a `closelly-mcp` en `mcp.json`, `.mcp.json`, skills y el validador del paquete. La URL y OAuth siguen en `https://auth.closelly.com/mcp/business`.
- El icono de la ficha de Claude sigue declarado en `icon` de `.claude-plugin/plugin.json` como `./assets/logo.png`.

## 1.17.0

- Alinea el skill Business con el backend propuesto: no buscar por identificadores gubernamentales ni devolver enlaces de auto-login; filtra identificadores estructurados.
- Sustituye el flujo OTP de despublicación por confirmación humana, versión y permisos; no modifica eliminación de datos personales interna. Requiere desplegar el PR de backend antes de instalar esta versión.
- Implementa el contrato de exportación Business v2 (métricas minimizadas, descarga temporal privada) y los niveles basic, analytic y detailed de interacciones; requiere backend y configuración de privacidad desplegados.

## 1.16.0

- Configuración portable MCP Business (Streamable HTTP, OAuth DCR con endpoints explícitos) y cinco skills en un mismo paquete.
- Ficha de Marketplace y ocho casos de revisión; ZIP público separado, validador y lista de pendientes antes de enviar.
- Conserva la compatibilidad Claude Code; no amplía scopes de escritura, PII o interacciones.

## 1.15.0

- Rehabilita `ContentTextEvidence` (Pregunta abierta) en catálogo MCP y skills de autoría.

## 1.14.0

- Catálogo de autoría MCP: sin `ContentArticle` ni evidencias texto/audio; sí `ContentImageEvidence` / `ContentVideoEvidence`.
- Skills `create-activities` e `instructional-design` alineados con el schema.

## 1.13.0

- Sincroniza skill `mcp-business` con backend: 57 tools (login_url por defecto, usuarios test del curso, documentos complementarios, bitácora `authoring_log`, reorder estricto).
- Actualiza `create-courses` / authoring-flow con testers, complementarios, bitácora, cerrar/editar/mover.
- Inventario alineado a MCP Business actual (scopes `courses.update` / activities.write / AUTHORING_READ).

## 1.12.0 - 2026-11-11

### Added

- Skill `closelly-interactive` con el contrato de escenario fijo horizontal o vertical y los dos paquetes de ejemplo copiados íntegramente del backend (PR #1034, commit `64456814a2d4717ca418638909b2d5641abdccac`).
- Skill `create-activities`: formatos reales por actividad, tarjetas de contenido PNG/SVG, video educativo con Remotion y audio MP3. Incluye diseño aportado por el usuario, voz en off y subtítulos, con verificación de la capacidad real de audio del agente.
- Referencia de plugins/plantillas oficiales de Remotion con métricas públicas de adopción consultadas el 11 de noviembre de 2026.

### Changed

- Routing de `/closelly` y `/LENA`, catálogo de skills y enlaces entre diseño, producción de recursos y persistencia MCP.
- Catálogo pedagógico alineado con el editor actual: tarjetas `ContentCanvas`, Genially `ContentPresentation` e interactivos `ContentIframe`. Las medidas recomendadas se distinguen de los límites del producto.
- Versión 1.12.0 alineada en manifests, marketplace y metadata. Los ejemplos incluyen assets HTML/CSS/JavaScript y audio.

## 1.11.0 - 2026-11-06

### Added

- Skill portable `skills/create-courses/` para autoría de cursos con Closelly MCP Business: flujo operativo (descubrimiento → plan → crear/editar → validar → publicar/despublicar), `agents/openai.yaml`, assets y `references/authoring-flow.md`.
- Cubre las tools `get_course_authoring_capabilities`, `get_course_authoring_schema`, `create_course`, `update_course`, `create_course_section`, `update_course_section`, `create_course_activity`, `update_course_activity`, `add_activity_to_course`, `reorder_course_content`, `validate_course_for_publication`, `publish_course_activity`, `publish_course`, `request_course_unpublish_code`, `unpublish_course`. El skill obliga a descubrir capacidades y schemas reales antes de escribir.
- Scopes opcionales (no base, consentimiento explícito): `mcp.clients.courses.create|update|activities.write|publish|unpublish`. Documentados en README, `docs/mcp-remote.md` y `plugin.json` (`optionalScopes`).
- Skill `skills/instructional-design/`: diseñador instruccional amable (entrevista, plan 45–60 min, catálogo pedagógico ↔ `content_type`, plantilla de outline, handoff a `create-courses`).
- `/closelly` y `/LENA` enrutan diseño pedagógico a `instructional-design` y autoría MCP a `create-courses`; `mcp-business` y manifests listan ambos skills.

### Security

- Despublicar solo con código OTP entregado por una persona; el skill nunca lo obtiene de Gmail, Docs ni otra fuente.
- Sin borrado de cursos ni matriculación de usuarios.
- Escritura MCP solo tras confirmaciones de brief/plan (instructional-design) y del flujo OTP/publicación de `create-courses`.

### Changed

- Versión 1.11.0 en manifests y marketplaces. `baseScopes` y la conexión OAuth existentes no cambian.
- `create-courses` deja el marcador pendiente del prompt de Luis y apunta al skill `instructional-design`.

## 1.10.0 - 2026-10-26

### Fixed

- ChatGPT marketplace: el avatar quedaba en blanco porque `assets/logo.png` era un PNG blanco no cuadrado. Ahora `logo.png` / `icon.png` / `icon-small.png` / `logo-dark.png` son el mark colorido cuadrado.
- ChatGPT/Codex: el MCP no se cableaba al instalar porque `extensions.com.openai` en root `plugin.json` solo tenía `interface` y **reemplaza** el overlay `.codex-plugin` (se perdía `mcpServers`). Ahora declara `"mcpServers": "./.mcp.json"` dentro de `extensions.com.openai`.
- Alinea `.mcp.json` / `mcp.json` al shape de plugins oficiales OpenAI (`type: http` + `oauth_resource` + OAuth DCR).

### Changed

- Versión 1.10.0 en manifests y marketplaces.
- Docs `chatgpt-codex.md` y `troubleshooting.md` con la regla del overlay OpenAI y el requisito de logo cuadrado colorido.

## 1.9.0 - 2026-10-16

### Fixed

- ChatGPT/Codex marketplace: el install solo cargaba skills porque faltaba el entrypoint portable `mcp.json` (Agent Plugins). Ahora el MCP Business se declara en `mcp.json` con `type: streamable-http` y OAuth DCR.
- Claude Code: `.claude-plugin/plugin.json` y el marketplace declaran explícitamente `mcpServers: ./.mcp.json` y `skills`.

### Changed

- `.codex-plugin/plugin.json` apunta `mcpServers` a `./mcp.json`.
- `config/mcp.business.json` alineado al shape portable (`streamable-http` + `extensions.com.openai.auth`).
- `plugin.json` incluye `extensions.com.openai.interface` para hosts portables.

## 1.8.0 - 2026-10-15

### Added

- Icono Closelly: `assets/logo.png`, `assets/icon.png`, `assets/logo-dark.png`, `assets/icon-small.png`.
- Claude: campo `icon` en `.claude-plugin/plugin.json`.
- ChatGPT/Codex: `logo`, `logoDark`, `composerIcon`, `brandColor` en `.codex-plugin/plugin.json` y skill `openai.yaml`.
- Release automático desde `plugin.json` al push a `main` (sin crear tag manual): verifica que no exista el release y publica el ZIP.
- Check de PR `pr-version`: falla si la versión en `plugin.json` no cambió respecto a `main`.
- Documentación del flujo en `docs/release.md`.

## 1.7.0 - 2026-10-15

### Added

- ChatGPT/Codex: `"mcpServers": "./.mcp.json"` en `.codex-plugin/plugin.json` para conectar el MCP Business al instalar el plugin (opción bundle portable).
- Auth OpenAI en `.mcp.json`: `extensions.com.openai.auth` with `client.mode: dcr` (el AS de Closelly expone `registration_endpoint`).
- `dependencies.tools` del MCP en `skills/mcp-business/agents/openai.yaml`.

### Changed

- `extensions.com.closelly.mcp.remote.enabled` pasa a `true` con status `chatgpt-codex-mcp-servers-bundled`.
- Docs de coexistencia: ChatGPT/Codex ya no exigen Custom Connector manual ni `.app.json` para usar el MCP; `.app.json` queda opcional.

## 1.6.0 - 2026-10-14

### Added

- Tools SENCE en el skill Business: `list_sence_implementations`, `get_sence_implementation`, `get_sence_implementation_syncs`, `get_sence_implementation_declarations` (scope `mcp.clients.progress.read`).
- Vista 360 de `get_student` (`include: ["360"]` / secciones challenges, rooms, sence, devices, login_url).
- Ejemplos SENCE y export structure alineados con el playbook del backend.

### Changed

- Inventario documentado: **35 tools** (antes 31).
- Comparación vs MCP Internal: exports unificados (`export_course_progress` / `export_business_progress`); se elimina la referencia obsoleta a `get_course_full_export`.
- Skill resincronizada desde `.agents/skills/mcp-business/` del backend Closelly (rutas `references/` del plugin).

## 1.5.0 - 2026-09-02

### Changed

- Nombre visible del plugin: **Closelly MCP App** (deja de usarse "Closelly Business" / "Closelly AI Plugins" en la UI).
- Comandos de invocación: **`/closelly`** y **`/LENA`** (`commands/closelly.md`, `commands/LENA.md`).

## 1.4.0 - 2026-09-02

### Added

- `.mcp.json` en la raíz para Claude Code (mismo connector OAuth que `config/mcp.business.json`). OAuth de User al primer uso de tools.
- `skills/mcp-business/agents/openai.yaml` con metadatos de UI para ChatGPT/Codex.

### Changed

- Documentación de coexistencia: ChatGPT App (`.app.json`) queda pendiente; Claude.ai/Cowork sigue siendo connector custom manual; Claude Code usa `.mcp.json`.
- `extensions.com.closelly.mcp.remote.enabled` permanece `false` (no hay `mcpServers` ni apps en `.codex-plugin/plugin.json`).

## 1.3.0 - 2026-09-02

### Removed

- Skill `diagnose-plugin` (no forma parte del estándar de plugins y no aporta contexto de MCP Business).

## 1.2.0 - 2026-09-02

### Changed

- El paquete queda solo con markdown y JSON (sin scripts, tests ni workflow de validación).
- El release de GitHub Actions genera un único `closelly-ai-plugins-<version>.zip`.

## 1.1.0 - 2026-09-02

### Added

- Skill `mcp-business` portada del playbook de backend (tools, scopes OAuth, PII, analytics y exports).
- Config documentada del connector MCP Business en `config/mcp.business.json` (`https://auth.closelly.com/mcp/business`, OAuth).
- Referencias `tools-reference.md` y `examples.md` como único directorio físico `skills/mcp-business/`.

### Changed

- `extensions.com.closelly.mcp` documenta el endpoint y la skill de Business; `remote.enabled` sigue en `false` (sin auto-activar `mcp.json`).

## 1.0.0 - 2026-09-02

### Added

- Identidad portable `closelly-ai-plugins` sincronizada en `plugin.json`, `.codex-plugin/plugin.json` y `.claude-plugin/plugin.json`.
- Catálogos `.agents/plugins/marketplace.json` y `.claude-plugin/marketplace.json`.
- Releases SemVer.
- Plantilla de MCP remoto desactivada.
