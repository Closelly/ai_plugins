# MCP Business

Este plugin documenta y conecta el **MCP Business** de Closelly.

## Coexistencia por host

| Archivo | Host | Estado |
| --- | --- |
| `.mcp.json` | Claude Code | Publicado. OAuth al primer uso de tools. |
| `mcp.json` en la raíz (Agent Plugins) | ChatGPT / Codex | Publicado (1.9.0+). `streamable-http` + OAuth DCR. |
| `config/mcp.business.json` | Documentación portable | Publicado. Alineado a `mcp.json`. |
| `skills/mcp-business/agents/openai.yaml` | ChatGPT / Codex UI | Publicado. Incluye `dependencies.tools`. |
| `commands/closelly.md`, `commands/LENA.md` | `/closelly`, `/LENA` | Publicado. |
| `.app.json` + `"apps"` | Binding generado por el portal / privado | No incluir en el ZIP público. |
| Claude.ai / Cowork custom connector | Claude.ai | Siempre **manual** (Settings → URL). |

`extensions.com.closelly.mcp.remote.enabled` es `true` (bundle ChatGPT/Codex activo).

## Connector canónico

| Campo | Valor |
| --- | --- |
| Nombre | `closelly-business` |
| URL | `https://auth.closelly.com/mcp/business` |
| Auth | OAuth 2.0 (User email + password) |
| Login | `https://auth.closelly.com/oauth/login` |
| ChatGPT/Codex client registration | DCR (`registration_endpoint` del AS) |
| Skill | `skills/mcp-business/` (consulta), `skills/create-courses/` (autoría), `skills/instructional-design/` (diseño) |
| Config | `mcp.json` (ChatGPT/Codex) / `.mcp.json` (Claude Code) / `config/mcp.business.json` |

El tenant sale del token; no se pasa `business_id` de otro negocio. Requiere `business.mcp_enabled = true`.

La plantilla copiable está también en `config/mcp.remote.example.json`. No copies secretos ni tokens Bearer al repositorio.

## Activar en un host

1. Instala este plugin (skills + MCP bundle).
2. **Claude Code:** `.mcp.json` en la raíz; completa OAuth al usar una tool.
3. **ChatGPT / Codex:** el plugin portable incorpora `mcp.json`; completa OAuth DCR al conectar `closelly-business`.
4. **Claude.ai / Cowork:** Settings → custom connector → URL Business (manual).
5. Usa `/closelly` o `/LENA`. Playbook: `skills/mcp-business/SKILL.md`.

El ZIP público se genera sin bindings privados; el portal crea el mapping al configurar el MCP. Ver [preparación de Marketplace](chatgpt-marketplace.md).

## Scopes opcionales de autoría de cursos

`baseScopes` (`.mcp.json`, `mcp.json`, `config/mcp.business.json`) siguen siendo solo lectura/export y **no** se modifican. Los scopes de escritura del skill `create-courses` son opcionales y requieren consentimiento explícito del usuario/admin:

| Scope | Uso |
| --- | --- |
| `mcp.clients.courses.create` | Crear cursos |
| `mcp.clients.courses.update` | Editar cursos, secciones y orden |
| `mcp.clients.courses.activities.write` | Crear/editar actividades y vincularlas a cursos |
| `mcp.clients.courses.publish` | Validar y publicar actividades/cursos |
| `mcp.clients.courses.unpublish` | Solicitar código y despublicar (OTP humano) |

El plugin no los solicita automáticamente. Se listan en `plugin.json` → `extensions.com.closelly.mcp.business.optionalScopes` solo como documentación.
