# Closelly Plugin

Fuente única, versionada y portable de **Closelly Plugin** para **ChatGPT/Codex**, **Claude Code** y **GitHub Copilot CLI**.

| Campo | Valor |
| --- | --- |
| Nombre visible | Closelly Plugin |
| Identificador | `closelly-ai-plugins` |
| Versión | `1.18.3` |
| Comandos | `/closelly`, `/LENA` |
| Skills | `skills/mcp-business` (consulta), `skills/create-courses` (autoría MCP), `skills/instructional-design` (diseño pedagógico), `skills/closelly-interactive` (ZIP HTML), `skills/create-activities` (recursos y formatos) |
| Config | `plugin.json`, `mcp.json` (ChatGPT/Codex), `.mcp.json` (Claude Code), `config/*.json` |
| MCP Business | `https://auth.closelly.com/mcp/business` (OAuth) |

Este paquete contiene instrucciones Markdown, configuración JSON/YAML y ejemplos estáticos HTML/CSS/JavaScript con audio para crear interactivos.

## Instalar desde GitHub

```bash
# ChatGPT / Codex
codex plugin marketplace add Closelly/ai_plugins

# Claude Code
claude plugin marketplace add Closelly/ai_plugins
claude plugin install closelly-ai-plugins@closelly-ai-plugins

# GitHub Copilot CLI
copilot plugin install Closelly/ai_plugins
```

Tras instalar, usa **`/closelly`** o **`/LENA`**.

Guías: [ChatGPT/Codex](docs/chatgpt-codex.md), [Claude Code](docs/claude-code.md), [Copilot CLI](docs/github-copilot-cli.md).

El directorio de Claude valida la carpeta `claude-directory/`. En el portal, Plugin path debe ser `claude-directory`. Esa carpeta se regenera con `python3 scripts/sync_claude_directory.py`.

## MCP Business

Closelly Plugin da contexto sobre el MCP de clientes:

- URL: `https://auth.closelly.com/mcp/business`
- Auth: OAuth de User (email + password)
- Comandos: `/closelly`, `/LENA` (`commands/`)
- Config portable: `config/mcp.business.json`
- Claude Code: `.mcp.json` en la raíz (OAuth al primer uso de tools)
- ChatGPT UI: `skills/mcp-business/agents/openai.yaml` (nombre Closelly Plugin)
- ChatGPT/Codex MCP: `mcp.json` portable en la raíz (`streamable-http` + OAuth DCR), descubierto junto con los skills
- ZIP público: no incluye `.app.json`; el portal registra la integración MCP desde `mcp.json`.
- Playbook: `skills/mcp-business/SKILL.md`
- Autoría de cursos: `skills/create-courses/SKILL.md` (ver sección siguiente)
- Diseño instruccional: `skills/instructional-design/SKILL.md`

Claude.ai / Cowork: Settings → custom connector con la misma URL (siempre manual).

## Crear cursos (`create-courses`)

Skill portable para crear, editar, validar, publicar y despublicar cursos vía MCP Business. Invoca con `/closelly` o `/LENA` (p. ej. "crea un curso ...").

- Descubre primero `get_course_authoring_capabilities` y `get_course_authoring_schema`; no inventa tools ni campos.
- **Scopes opcionales** (no están en los base; requieren consentimiento explícito al conectar): `mcp.clients.courses.create`, `mcp.clients.courses.update`, `mcp.clients.courses.activities.write`, `mcp.clients.courses.publish`, `mcp.clients.courses.unpublish`. La conexión OAuth y los scopes base de lectura no cambian.
- Despublicar o eliminar una actividad requiere confirmación explícita sobre el recurso y su efecto. No se solicitan códigos OTP.
- No elimina cursos ni matricula usuarios.
- Para brief, curriculum y entregables pedagógicos usa `skills/instructional-design/` y solo después de confirmación persiste con este skill.

## Diseño instruccional (`instructional-design`)

Diseñador instruccional amable de Closelly: entrevista, plan de micro-curso (45–60 min), secciones y actividades mapeadas a `content_type` reales del schema.

- Entregables pedagógicos (storyboard, slides, banco de preguntas, guion LENA) en el chat; payload MCP solo con campos del schema.
- Dos confirmaciones humanas (brief y plan) antes de escribir.
- Handoff a `create-courses` para `create_course` / secciones / actividades / validar / publicar.

## Interactivos (`closelly-interactive`)

Crea un ZIP HTML para **Interactivo Closelly**, con una única orientación fija: horizontal 1600×900 o vertical 900×1600. Incluye el mismo código y audio de los dos ejemplos del backend, copiados del commit del PR #1034 y disponibles en `skills/closelly-interactive/assets/examples/`. [Procedencia y uso](skills/closelly-interactive/references/examples.md).

## Crear actividades y recursos (`create-activities`)

Guía para producir archivos y preparar actividades, con [formatos por tipo](skills/create-activities/references/activity-formats.md): tarjetas PNG/SVG, video, MP3, documentos, preguntas, evidencias e interactivos. Distingue requisitos del producto de recomendaciones de diseño.

Los videos educativos se producen con **Remotion**, usando paleta/diseño del usuario, voz en off generada por el mismo agente con la capacidad de audio disponible y subtítulos sincronizados. Incluye una selección investigada de plantillas y estilos oficiales con métricas de adopción fechadas. La persistencia MCP continúa en `create-courses`.

## Marketplace público de ChatGPT

Instalación única: el ZIP incluye los cinco skills y el MCP Business. Solo requiere autorización OAuth del usuario; no instalar un connector aparte. Consulta [preparación de envío](docs/chatgpt-marketplace.md) para generar y validar el ZIP específico y completar los requisitos pendientes. El ZIP general de release no es el de envío público.

## Release

El versionado vive en `plugin.json`. Al mergear a `main`, el workflow crea el GitHub Release (ZIP) **si esa versión aún no existe**. No hace falta crear un tag a mano. Detalle: [docs/release.md](docs/release.md).

**Cada PR debe subir la versión** en `plugin.json` (y manifests alineados). El check `pr-version` lo valida.

## Arquitectura y mantenimiento

- [Arquitectura](docs/architecture.md)
- [Release](docs/release.md)
- [MCP Business](docs/mcp-remote.md)
- [Solución de problemas](docs/troubleshooting.md)
- [Seguridad](SECURITY.md)
- [Changelog](CHANGELOG.md)
