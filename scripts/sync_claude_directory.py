#!/usr/bin/env python3
"""Write the Claude directory plugin folder from the shared skills and commands."""
import json
import re
import shutil
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
DEST = ROOT / "claude-directory"
VERSION = json.loads((ROOT / "plugin.json").read_text())["version"]

README = """# Closelly Plugin

Closelly Plugin conecta una cuenta empresarial autorizada de Closelly con Claude. Incluye cinco skills y el connector remoto MCP Business.

El usuario autoriza OAuth de Closelly. El plugin no pide contraseñas, tokens ni códigos en el chat. Las consultas y los cambios quedan limitados al tenant de la sesión y a los permisos concedidos.

Skills:

- mcp-business: consultas de cursos, estudiantes, avance y reportes.
- create-courses: crear, editar, validar, publicar y despublicar cursos cuando la organización lo habilita y el usuario lo confirma.
- instructional-design: brief, plan de microcurso y actividades, sin escribir en Closelly hasta la confirmación.
- create-activities: recursos y formatos de una actividad.
- closelly-interactive: instrucciones para armar un ZIP de la actividad Interactivo.

Comandos: /closelly y /LENA.

Connector: https://auth.closelly.com/mcp/business

Privacidad: https://closelly.getoutline.com/s/politica-privacidad-mcp
Términos: https://closelly.getoutline.com/s/terminos-y-condiciones-mcp
Soporte: https://closelly.com/en/contact
"""


def strip_frontmatter(text):
    match = re.match(r"^---\n(.*?)\n---\n", text, re.S)
    if not match:
        return text
    kept = []
    for line in match.group(1).splitlines():
        if line.startswith("name:") or line.startswith("description:"):
            kept.append(line)
    return "---\n" + "\n".join(kept) + "\n---\n" + text[match.end():]


def adapt(relative, text):
    if relative == "skills/mcp-business/SKILL.md":
        text = text.replace(
            "- ChatGPT/Codex: instala **Closelly Plugin** como un solo plugin. El host descubre `skills/` y `mcp.json` en la raíz. Autoriza Closelly Business mediante OAuth; no necesitas instalar otro skill ni añadir otro connector manualmente.\n"
            "- Claude Code: instala desde el marketplace del repositorio; la configuración de compatibilidad es `.mcp.json`.\n"
            "- Otros hosts sin soporte de bundles: usa la distribución independiente del skill y conecta el MCP manualmente.\n",
            "- Este paquete incluye el skill y el connector MCP Business en `.mcp.json`. Autoriza Closelly Business mediante OAuth.\n",
        )
    if relative == "skills/closelly-interactive/SKILL.md":
        text = text.replace(
            "Los [ejemplos incluidos](references/examples.md) aplican la misma estructura: `assets/examples/ia-tradicional-vs-generativa/` es horizontal (1600×900) y `assets/examples/example-two/` es vertical (900×1600). Sus archivos se copian sin modificaciones del backend. Puedes usar también la base autocontenida anterior.",
            "Usa la base autocontenida de arriba. Este paquete del directorio no incluye los archivos de ejemplo del repositorio.",
        )
        text = text.replace(
            "- Rutas relativas: `styles.css`, `app.js`, `audio/`, `images/`, `fonts/`.\n"
            "- Extensiones permitidas: `.html`, `.htm`, `.css`, `.js`, `.mjs`, `.json`, `.map`, `.txt`, `.vtt`, `.svg`, `.png`, `.jpg`, `.jpeg`, `.gif`, `.webp`, `.ico`, `.woff`, `.woff2`, `.ttf`, `.otf`, `.mp3`, `.wav`, `.ogg`, `.m4a`, `.mp4`, `.webm`, `.pdf`.\n",
            "- Rutas relativas: hoja de estilos, script, y carpetas de audio, imágenes y fuentes.\n"
            "- Tipos permitidos: HTML, CSS, JavaScript, JSON, mapas, texto, subtítulos, SVG, PNG, JPEG, GIF, WebP, icono, fuentes web, audio, video y PDF.\n",
        )
        text = text.replace(
            "Si el paquete trae fuentes, van en `fonts/`.",
            "Si el paquete trae fuentes, van en la carpeta de fuentes.",
        )
    if relative == "skills/create-activities/references/remotion-options.md":
        text = text.replace(
            " La instalación documentada de los skills es `npx skills add remotion-dev/skills`; usa el flujo de instalación del host cuando corresponda y no confundas documentar una opción con que ya esté instalada.",
            " Usa el flujo de instalación del host cuando corresponda y no confundas documentar una opción con que ya esté instalada.",
        )
    if relative == "skills/create-activities/references/activity-formats.md":
        text = text.replace(
            "acepta `.png` y `.svg`",
            "acepta PNG y SVG",
        )
        text = text.replace(
            "Numerar los archivos para conservar el orden, por ejemplo `tarjeta-01.png`.",
            "Numerar los archivos para conservar el orden, por ejemplo tarjeta-01.",
        )
    return text


def main():
    if DEST.exists():
        shutil.rmtree(DEST)
    (DEST / ".claude-plugin").mkdir(parents=True)
    (DEST / "skills").mkdir()
    (DEST / "commands").mkdir()

    plugin = {
        "name": "closelly-ai-plugins",
        "displayName": "Closelly Plugin",
        "version": VERSION,
        "description": "Closelly Plugin. Invoca con /closelly o /LENA.",
        "author": {"name": "Closelly Edutech SpA", "url": "https://closelly.com"},
        "homepage": "https://github.com/Closelly/ai_plugins",
        "repository": "https://github.com/Closelly/ai_plugins",
        "license": "MIT",
        "keywords": ["closelly", "lena", "skills", "mcp", "claude"],
        "skills": "./skills/",
        "commands": "./commands/",
        "mcpServers": "./.mcp.json",
        "privacyPolicyUrl": "https://closelly.getoutline.com/s/politica-privacidad-mcp",
        "supportUrl": "https://closelly.com/en/contact",
        "termsOfServiceUrl": "https://closelly.getoutline.com/s/terminos-y-condiciones-mcp",
        "documentationUrl": "https://closelly.com/insights-mcp",
    }
    (DEST / ".claude-plugin" / "plugin.json").write_text(json.dumps(plugin, ensure_ascii=False, indent=2) + "\n")
    shutil.copyfile(ROOT / ".claude-plugin" / "icon.png", DEST / ".claude-plugin" / "icon.png")
    shutil.copyfile(ROOT / "LICENSE", DEST / "LICENSE")
    (DEST / "README.md").write_text(README)
    (DEST / ".mcp.json").write_text(json.dumps({
        "$schema": "https://agent-plugins.org/schemas/1.0.0/mcp.schema.json",
        "mcpServers": {
            "closelly-mcp": {
                "type": "http",
                "url": "https://auth.closelly.com/mcp/business",
            }
        },
    }, indent=2) + "\n")

    for skill in sorted((ROOT / "skills").iterdir()):
        if not skill.is_dir():
            continue
        for path in sorted(skill.rglob("*.md")):
            relative = path.relative_to(ROOT).as_posix()
            text = adapt(relative, path.read_text())
            if path.name == "SKILL.md":
                text = strip_frontmatter(text)
            target = DEST / path.relative_to(ROOT)
            target.parent.mkdir(parents=True, exist_ok=True)
            target.write_text(text)

    examples = DEST / "skills" / "closelly-interactive" / "references" / "examples.md"
    examples.write_text(
        "# Ejemplos\n\n"
        "Este paquete del directorio no incluye los archivos de ejemplo. "
        "Arma el ZIP con la base autocontenida de SKILL.md: una sola orientación, index.html en la raíz, y sin scripts remotos.\n"
    )

    for path in sorted((ROOT / "commands").glob("*.md")):
        text = path.read_text().replace(
            "con los ejemplos de una orientación fija por paquete.",
            "con una sola orientación por paquete.",
        )
        (DEST / "commands" / path.name).write_text(text)

    print(f"wrote {DEST} version {VERSION}")


if __name__ == "__main__":
    main()
