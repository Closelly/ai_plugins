# ChatGPT / Codex

## Instalar desde GitHub

```bash
codex plugin marketplace add Closelly/ai_plugins
```

En ChatGPT desktop (Work mode / Codex), el catálogo del repo vive en `.agents/plugins/marketplace.json`. Tras añadir el marketplace, instala `closelly-ai-plugins` desde el directorio de plugins y reinicia la app.

La UI muestra **Closelly MCP App** (`agents/openai.yaml`). Invoca con **`/closelly`** o **`/LENA`**.

Instalación local para desarrollo:

1. Clona este repositorio.
2. Confirma que `.agents/plugins/marketplace.json` apunta a `"path": "./"`.
3. Añade el marketplace local:

```bash
codex plugin marketplace add ./
```

## Actualizar

```bash
codex plugin marketplace upgrade closelly-ai-plugins
```

Si instalaste desde git, vuelve a sincronizar el ref (por ejemplo `main` o una etiqueta `vX.Y.Z`) y reinicia ChatGPT/Codex.

## Desinstalar

```bash
codex plugin marketplace remove closelly-ai-plugins
```

Quita también el plugin de `~/.codex/config.toml` si quedó habilitado.

## ZIP de release

El workflow de release (desde plugin.json, sin tag manual) publica: `closelly-ai-plugins-<version>.zip`.

## MCP Business (bundle Codex / ChatGPT)

El formato Agent Plugins descubre `skills/` y `mcp.json` junto a `plugin.json`. El server `closelly-business` usa Streamable HTTP y OAuth con registro dinámico (DCR). El usuario instala un solo plugin y autoriza su cuenta Closelly cuando el host lo solicite; no necesita añadir un connector separado. El tenant sale del token y requiere `business.mcp_enabled = true`. La configuración de compatibilidad `.mcp.json` permanece para clientes antiguos.

### Directorio público

Usa el [ZIP de Marketplace](chatgpt-marketplace.md), no el ZIP general de release. El portal convierte la declaración MCP en una integración; no se debe incluir un binding `.app.json` en el ZIP de autor. Completa OAuth y verifica los cinco skills y las tools descubiertas en una sesión de prueba.

### Iconos

Los PNG de `assets/logo.png` (512×512), `assets/logo-dark.png` y `assets/icon.png` (256×256) son los activos de la ficha.
