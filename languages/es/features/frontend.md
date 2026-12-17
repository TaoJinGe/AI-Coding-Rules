## 9. Frontend y zonas comunes (si aplica)

- Identifica fuente, plantilla/estilo/script común o privado y generado. Temas, layout, navegación, cabecera/pie/lateral, diálogos, formularios, subida, historial, API, selector de idioma, tarjetas y botones reutilizables tienen impacto amplio; marca páginas afectadas.
- Prefiere estilo privado para cambios locales; común solo para reutilización semántica. No contamines estilos comunes; comprueba dependencias de selectores.
- Sin aprobación no alteres jerarquía DOM común, class/id/data-*, nombres de campos, significado/destino de botones, compatibilidad ni contenido privado en plantilla común.
- Conserva estilo, móvil, diálogos, subida, historial, configuración API, campos/parámetros/rutas de envío, navegación y coherencia entre idiomas; verifica variantes afectadas.
- Pestaña nueva solo en áreas activadas que necesitan preservar página anterior. Navegación normal, login/registro, anclas, tabs, diálogos y flujos continuos mantienen comportamiento. Usa noopener, conserva destinos e idiomas; no es técnica SEO.

- Antes de editar estilos comunes evalúa varias páginas, móvil e interacciones compartidas; verifica primero si bastan estilos privados.
- índice detallado de código debe identificar páginas o áreas controladas por cada zona común.
- Para nueva pestaña usa, cuando proceda, `<a target="_blank" rel="noopener">` o `window.open(url, '_blank', 'noopener')`; verifica comportamiento según tecnología.
- Las cláusulas HTML, DOM, class/id/data-* y navegación de navegador solo aplican a interfaces web reales; GUI nativa conserva principios de áreas compartidas, diseño, componentes y compatibilidad sin inventar estructuras web.
