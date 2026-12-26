<h1 align="center">AI Coding Rules</h1>

<p align="center">
  <a href="README.md">简体中文</a> · <a href="README.en.md">English</a> · <a href="README.zh-TW.md">繁體中文</a> · <strong>Español</strong> · <a href="README.ja.md">日本語</a>
</p>

<p align="center"><strong>Menos desvíos para la IA, más control sobre el desarrollo</strong></p>

<p align="center">
  <a href="https://github.com/TaoJinGe/AI-Coding-Rules/releases"><code>v2.6.4</code></a> &nbsp;
  <a href="LICENSE"><code>MIT License</code></a> &nbsp;
  <code>AI Coding</code> &nbsp;
  <code>Vibe Coding</code> &nbsp;
  <code>GitHub Template</code>
</p>

---

v2.6.4 es la versión formal de mantenimiento de v2.6.3. Añade dos interruptores de automatización de versiones, activados por defecto y desactivables por separado en la tabla de propiedades de docs/RULES.md: una actualización autorizada de versión formal ejecuta CI local automáticamente por defecto y, al aprobar la verificación, confirma y envía la versión, crea la etiqueta, publica en GitHub Releases y sube artefactos aplicables dentro de la autorización. También aclara que el desarrollo ordinario no dispara un release y que desactivar el envío automático de versión prevalece sobre la vinculación al push, y corrige la documentación inconsistente de los interruptores en cinco idiomas y una prueba de regresión fallida. La capacidad es un flujo de reglas, no una implementación obligatoria de servicios de CI o publicación; los interruptores nunca amplían la autorización. El programa sigue realizando solo comprobaciones estructurales deterministas y no puede probar autenticidad de citas ni autorización semántica.

## Empieza aquí

Una plantilla gratuita de GitHub para agentes de programación con IA. Crea tu propio proyecto con navegación precisa, conocimiento persistente y cambios verificados. La plantilla no requiere instalación; el ensamblador de inicialización usa la biblioteca estándar de Python 3.8+ y notifica un bloqueo si no está disponible.

1. En la página GitHub de este repositorio, pulsa **Use this template → Create a new repository**.
2. Escribe el nombre de tu proyecto, elige público o privado y créalo. Es un repositorio independiente, no un fork.
3. Obtén la URL con **Code** en tu nuevo repositorio, clónalo y abre el proyecto con tu herramienta de IA.
4. Envía la primera tarea real (objetivo y plataforma) a un agente con acceso, o solicita inicializar:

```text
Lee AGENTS.md e inicializa este proyecto en español.
```

El agente selecciona módulos con manifiesto fijo, ensambla texto exacto, verifica, limpia originales intactos innecesarios, crea mapas reales y el README.md del idioma seleccionado (idiomas adicionales solo si se solicitan explícitamente), configura About aplicable, archiva, hace commit/push y verifica. Si solo se pidió inicializar se detiene; de lo contrario continúa la tarea ya autorizada. Primera tarea real o inicialización explícita solo autoriza estas operaciones, bajo límites del usuario/herramienta; no commits/push/releases/despliegues posteriores. GitHub no ejecuta inicialización; agentes que no leen AGENTS.md necesitan instrucción.

Genera por defecto solo README.md en el idioma seleccionado, sin otros archivos de idioma ni navegación sin uso; genera archivos de idioma y navegación adicionales solo cuando el usuario pida explícitamente README multilingües. Conserva personalizaciones y usa hechos confirmados. About es un campo en idioma público o bilingüe breve.

## Actualizar un proyecto inicializado

Actualizar reglas es independiente de inicializar y no reconstruye el proyecto. Sin comprobación de red ni actualización automática por defecto. Consulta [Releases](https://github.com/TaoJinGe/AI-Coding-Rules/releases) para versiones formales, notas o suscribirte a avisos.

```text
Comprueba la última versión formal de AI Coding Rules (https://github.com/TaoJinGe/AI-Coding-Rules/releases). Si hay nueva versión, lee su procedimiento de actualización en mi idioma y fusiona de forma segura AGENTS.md y docs/RULES.md del proyecto conservando todas las propiedades y personalizaciones. No reinicialices, edites otros archivos ni hagas commit/push automático; informa conflictos primero.
```

Proyectos con versiones anteriores pueden usar la instrucción. Solo comprobar no cambia archivos; verifica base anterior fiable y commit de la nueva etiqueta formal antes de actualizar, informa conflictos. Usuarios nuevos inicializan como arriba sin instalar Skill ni herramientas extra.

## ¿Por qué usarlo?

- Reduce lecturas innecesarias y contexto mediante índices.
- Protege funciones existentes rastreando dependencias antes de cambiar.
- Conserva decisiones y tareas entre sesiones y agentes.
- Delega comprobaciones deterministas a herramientas y anomalías a la IA.

## Cómo funciona

- **Rules** (`RULES.md`) — ¿Qué reglas debe seguir la IA?
- **code-map** — ¿Dónde está el código y qué hace?
- **flow-map** — ¿Qué funciones y dependencias afecta el cambio?
- **design/product** — ¿Qué hacer y por qué?
- **design/technical** — ¿Cómo y por qué se implementa?
- **todo** — ¿Qué falta y qué se verificó?
- **Comprobaciones** — ¿Son coherentes reglas mecánicas y referencias?

Reglas → mapas/diseño pertinentes → impacto → todo → implementación y pruebas → sincronización → comprobaciones → archivo.

## Estructura tras inicializar

```text
AGENTS.md
README.md
LICENSE
docs/
├── RULES.md
├── code-map/
│   └── INDEX.md
├── flow-map/
│   └── INDEX.md
├── todo/
│   └── completed/
│       └── 001-initialization.md
└── design/
    ├── product/
    │   └── .gitkeep
    └── technical/
        └── .gitkeep
```

Ambos mapas empiezan en `INDEX.md`; el agente crea índices hijos según directorios y dominios reales, máximo 300 líneas por archivo y división recursiva sin límite fijo. Lee solo índices pertinentes.

languages/ contiene cinco núcleos y módulos por producto/plataforma/capacidad; bootstrap/ manifiesto y ensamblador/verificador. Lee solo idioma y módulos aplicables, copia texto exacto, limpia originales intactos y directorios vacíos después de verificar. Conserva solo AGENTS.md raíz y docs/RULES.md como reglas. Mapas, todo y diseño siguen necesidades reales. Actualizar reglas solo modifica dos archivos sin reinicializar.

Crea `docs/design/prototypes/` cuando necesites prototipos de páginas; usa temporales de herramientas o `.tmp/` para desechables y limpia de forma segura. Separa código de producción de referencias y conserva solo archivos raíz necesarios. Revisa reglas en nuevas tareas, compactación y recuperación sin releer mecánicamente toda una tarea continua.

## Compatibilidad y límites

Sin tecnología de proyecto obligatoria; mixtos seleccionan varios, desconocidos usan reglas comunes. El ensamblador usa biblioteca estándar Python 3.8+, no dependencia de ejecución del proyecto. Informa bloqueos; no garantiza cumplimiento absoluto, ahorro de tokens ni ausencia de errores.

[Reglas comunes en español](languages/es/RULES.md) · [Selección y ensamblaje](bootstrap/README.es.md)

## Licencia

[MIT](LICENSE)
