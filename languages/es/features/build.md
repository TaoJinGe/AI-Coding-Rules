## 11. Backend, compilación e interfaces (si aplica)

- Distingue administración local, compilador, frontend y backend real; separa responsabilidades ajenas de compilación/UI/API/configuración/datos/terceros. Sigue la arquitectura real; no impongas capas extra.
- Aplica sección 4; protege contratos, datos/estado y permisos. Verifica rutas/parámetros/respuestas, migraciones y build; no expongas datos sensibles.
- Usa fuentes y procesos reales; no edites dependencias o generados por defecto.

- Verifica dependencias reales de configuración, build, preview y despliegue; no migres código solo para adaptar estructura de framework.
- No codifiques saldos, precios, IDs de tareas, URL temporales de imágenes, credenciales u otros valores reales de ejecución/sensibles en contenido público o commits; usa origen adecuado.
