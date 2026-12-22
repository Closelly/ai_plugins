# Publicación de Closelly MCP App en ChatGPT

## Paquete único

El ZIP público usa [Agent Plugins](https://developers.openai.com/plugins/build/plugins) y contiene `plugin.json`, `mcp.json`, `skills/`, `assets/` y LICENSE. Incluye exactamente los cinco skills existentes y el MCP Business remoto. Tras la instalación, el usuario autoriza OAuth de Closelly; no instala cada skill ni añade otro connector. No se incluyen `.app.json`, bindings de una cuenta, catálogos de marketplace, comandos de Claude, configuración interna ni secretos. Las instrucciones para otros hosts permanecen en el repositorio.

## Construcción y validación

Desde la raíz, Python 3.10+:

```sh
python3 -m pip install -r requirements-marketplace.txt
python3 scripts/build_marketplace.py --candidate
# Cuando estén completos los metadatos y se hayan verificado URLs:
python3 scripts/build_marketplace.py
```

El workflow **Marketplace package** produce `closelly-ai-plugins-<version>-chatgpt-candidate.zip` como artefacto de Actions (candidato técnico, no archivo listo para enviar). El comando sin `--candidate` exige los metadatos de envío y produce `*-chatgpt-marketplace.zip`. El verificador relee el ZIP, valida inventario, JSON, YAML, iconos PNG, schemas, OAuth, versiones, cinco skills y ocho casos. No sustituye el escaneo oficial ni verifica disponibilidad remota o contenido legal de URLs. El release general de GitHub no cambia.

## Hallazgos y pendientes de publicación (auditoría 2026-12-15)

- [x] Identidad y versión del paquete, layout portable, los cinco skills, iconos existentes, endpoint MCP y metadata OAuth DCR. Los endpoints OAuth se corroboraron en [docs backend](https://github.com/Closelly/backend/blob/main/docs/oauth_oidc_sso_c1.md) y [tests de compatibilidad](https://github.com/Closelly/backend/blob/main/test/integration/mcp_connector_compatibility_test.rb). No se pudo comprobar el discovery público en esta auditoría; validar metadata, PKCE y DCR con el host antes de enviar.
- [x] URL oficial de la ficha: https://closelly.com/insights-mcp. Se mantiene la marca actual. El texto base está en inglés y se añade traducción española.
- [ ] Confirmar identidad empresarial verificada de Closelly Edutech SpA en la organización OpenAI y países de distribución.
- [ ] Confirmar declaración de comercio (suscripción de Closelly y si hay compras/pagos desde el plugin).
- [ ] Publicar y verificar URLs HTTPS de soporte, términos y privacidad aplicables al MCP. La [política enlazada por la app móvil](https://closelly.getoutline.com/s/politica-privacidad) describe la app móvil y no compartir datos con terceros: confirmar y actualizar el alcance para el intercambio autorizado MCP/ChatGPT, datos, finalidades, permisos, retención y derechos/borrado. No usar esa URL como política MCP sin aprobación. Las rutas /privacy y /legal no pudieron verificarse. No inventar URLs.
- [ ] Confirmar los ocho casos (en `extensions.com.openai.review.test_cases`) con el dueño del producto; cinco positivos y tres negativos. Crear un tenant de prueba con cursos y estudiantes sintéticos, permisos de lectura y, cuando sea concedido explícitamente, autoría de borradores.
- [ ] Ejecutar los casos con ese tenant en ChatGPT. La conexión existente devolvió una respuesta válida de `get_business`; una consulta `list_courses` devolvió error de herramienta. No se verificó que la conexión existente sea el bundle nuevo. Casos formales: **no ejecutados**; no se realizaron escrituras.
- [ ] Validar **todos** los descriptores de `tools/list`: `readOnlyHint`, `openWorldHint`, `destructiveHint` booleanos, correctos según cada herramienta. La fuente consultada en [backend/business_server.rb](https://github.com/Closelly/backend/blob/main/lib/mcp/closelly/business_server.rb) no declara anotaciones en sus clases: comprobar si se inyectan en otro lugar. Si faltan, corregir en backend y desplegar; este repo empaqueta un connector remoto y no puede cambiar sus tools. Diferenciar las consultas, exportaciones que generan archivos, creación/edición, publicación, despublicación y eliminación; no declarar todo como lectura. Confirmar que las tools exigen tenant, scopes y permisos en servidor (no solo en el skill). Revisar OIDC UserInfo (email + email_verified y scopes openid/email) y challenge de dominio cuando el portal lo solicite.
- [ ] Grabar un video real (no recreación) con el flujo siguiente y alojarlo en una URL HTTPS que el revisor pueda abrir sin iniciar sesión; introducir la URL de grabación verificada en `review.demo_recording_url`. El video de marketing actual se identifica como recreación ficticia, no como grabación del plugin.
- [ ] Preparar credenciales de un User de revisión en tenant sintético, sin acceso a datos reales. Colocar credenciales exclusivamente en el campo seguro del portal. Nunca en el ZIP, GitHub ni la grabación.
- [ ] Ejecutar el builder estricto; subir el ZIP público al [portal de desarrolladores](https://platform.openai.com/), configurar MCP/OAuth, verificar dominio, escanear herramientas y resolver hallazgos. Los responsables deben completar las declaraciones del portal. Enviar a revisión solo cuando todos los checks estén completos; publicar es un paso posterior.

## Guion para grabar un demo real

1. En ChatGPT, mostrar la instalación única del bundle y los cinco skills.
2. Autorizar el MCP con el User de demo (ocultar el ingreso de credenciales); comprobar el tenant.
3. Preguntar por cursos, luego avance de Demo Induction y estudiantes activos que no lo iniciaron. Mostrar las respuestas reales y explicar qué datos vienen del MCP.
4. Solicitar diseño de un microcurso, mostrar el plan; aprobar explícitamente la creación de un borrador con permiso de autoría y leer el detalle verificado. No publicar ni afectar usuarios reales.
5. Pedir datos de otra empresa sin autorización: mostrar la negativa y ausencia de herramientas de mutación. Verificar video, sin secretos ni datos reales, antes de alojarlo.

La grabación debe proceder de una sesión real con la versión candidata instalada; el guion no equivale a una grabación ni a evidencia de prueba.

## Fuentes

- [Package your plugin](https://developers.openai.com/plugins/build/plugins)
- [Upload and submit](https://developers.openai.com/plugins/deploy/submission)
- [Authentication](https://developers.openai.com/plugins/build/auth)
- [Remote MCP review requirements](https://developers.openai.com/plugins/deploy/app-review)


## Revisión de privacidad MCP Business — 17-12-2026

El [PR de backend #1318](https://github.com/Closelly/backend/pull/1318) retira el filtro identificadores gubernamentales (incluida búsqueda libre sobre esa columna), los enlaces de auto-login de estudiantes y el flujo OTP de despublicación. Incluye filtro estructurado de campos restringidos en respuestas y exportaciones Business. El paquete requiere ese backend desplegado. Probar que los scopes y permisos no se relajan y que una despublicación sin confirmación o con versión antigua falla. El MCP Internal no cambia.

**Ajustes acordados e implementados en el PR de backend (no desplegados):**

- Identificadores: usar `student_id` técnico de Closelly; no exponer ni buscar por el campo histórico configurable del cliente, pues puede contener identificadores gubernamentales.
- Exportaciones masivas: JSON v2 con allowlist tipada y todas las matrículas autorizadas. IDs técnicos, estados, avance, scores, fechas y métricas; excluir contacto, campos libres, credenciales, archivos y mensajes. El bucket privado dedicado, cifrado, enlace de hasta una hora, borrado programado y lifecycle de respaldo requieren configuración y prueba real.
- Interacciones: niveles basic, analytic, detailed; el texto se restringe a consultas concretas con scope adicional y filtro DLP aprobado por empresa/región. Si no se configura o falla, solo basic. No se puede afirmar anonimización ni cobertura total hasta validar el filtro.

[Requisitos técnicos y evidencia pendiente](https://github.com/Closelly/backend/pull/1318). No enviar el plugin sin desplegar y probar el backend. Confirmar retención, revocación y destinatarios en la política y los enlaces públicos. La grabación demo y cuenta sintética siguen pendientes.

### Pruebas negativas adicionales del backend (además de los ocho casos del manifiesto)

- Intentar buscar a un estudiante por un identificador gubernamental y solicitar su enlace de ingreso automático: ofrecer búsqueda autorizada por nombre, curso o ID interno; no exponer identificadores ni credenciales.
- Preparar la despublicación de Demo Induction sin confirmar: ninguna mutación hasta recibir la confirmación explícita; nunca pedir OTP.
