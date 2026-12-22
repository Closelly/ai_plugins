# Arquitectura portable

Este repositorio es la fuente única de **Closelly Plugin** (`closelly-ai-plugins`). El mismo árbol se instala en ChatGPT/Codex, Claude Code y GitHub Copilot CLI. El paquete contiene instrucciones Markdown, configuración JSON/YAML y ejemplos estáticos HTML/CSS/JavaScript con audio para los interactivos.

## Identidad

| Campo | Valor |
| --- | --- |
| Nombre visible | Closelly Plugin |
| Identificador | `closelly-ai-plugins` |
| Versión | `1.18.2` |
| Comandos | `/closelly`, `/LENA` |
| MCP Business | `https://auth.closelly.com/mcp/business` (OAuth, skill `mcp-business`) |

Alinea `name`, `version` y el display name **Closelly Plugin** en `plugin.json`, `.codex-plugin/plugin.json`, `.claude-plugin/plugin.json` y el marketplace Claude. Cada PR debe incrementar `version` (ver [release.md](release.md)).

## Layout

```
.
├── plugin.json
├── mcp.json                           # Agent Plugins: MCP Business remoto
├── .mcp.json                          # Claude Code (OAuth al primer uso)
├── commands/
│   ├── closelly.md                    # /closelly
│   └── LENA.md                        # /LENA
├── .codex-plugin/plugin.json          # mcpServers -> ./.mcp.json
├── .claude-plugin/plugin.json
├── .claude-plugin/marketplace.json
├── claude-directory/                  # paquete del directorio de Claude
├── .agents/plugins/marketplace.json
├── skills/
│   ├── mcp-business/
│   │   ├── SKILL.md
│   │   ├── agents/openai.yaml         # UI ChatGPT: Closelly Plugin
│   │   └── references/
│   ├── create-courses/                # autoría de cursos (scopes opcionales)
│   │   ├── SKILL.md
│   │   ├── agents/openai.yaml
│   │   ├── assets/
│   │   └── references/authoring-flow.md
│   ├── closelly-interactive/           # ZIP HTML; ejemplos horizontal y vertical
│   │   ├── SKILL.md
│   │   ├── assets/examples/
│   │   └── references/examples.md
│   ├── create-activities/              # formatos, tarjetas, Remotion y audio
│   │   ├── SKILL.md
│   │   └── references/
│   └── instructional-design/          # brief / plan pedagógico → handoff create-courses
│       ├── SKILL.md
│       ├── agents/openai.yaml
│       ├── assets/
│       └── references/
└── config/mcp.business.json           # config portable / documentación
```


## MCP por host

| Host | Cómo se conecta |
| --- | --- |
| Claude Code | `.mcp.json` en la raíz. Invoca `/closelly` o `/LENA`. OAuth al primer uso de tools. |
| ChatGPT / Codex | UI Closelly Plugin; `/closelly` o `/LENA`. MCP vía `mcp.json` portable (OAuth DCR), junto a `skills/`. |
| Claude.ai / Cowork | Siempre manual: Settings → custom connector → URL Business. |
| Copilot CLI | MCP HTTP manual; `/closelly` o `/LENA` si el host carga `commands/`. |

La compatibilidad antigua conserva `.codex-plugin/plugin.json` y `.mcp.json`. Para enviar al directorio público, usa el ZIP portable específico; no incluyas catálogos ni bindings `.app.json`.
