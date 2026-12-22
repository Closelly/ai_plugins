# Closelly Plugin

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
