# AI Coding Rules

[简体中文](README.md) · [English](README.en.md) · [繁體中文](README.zh-TW.md) · **Español** · [日本語](README.ja.md)

**Reglas sencillas para AI Coding y Vibe Coding**

Una plantilla gratuita de GitHub para agentes de programación con IA. Crea tu propio proyecto con navegación precisa, conocimiento persistente y cambios verificados. No requiere instalar software.

## Empieza aquí: crea tu propio repositorio

1. En la página GitHub de este repositorio, pulsa **Use this template → Create a new repository**.
2. Escribe el nombre de tu proyecto, elige público o privado y créalo. Es un repositorio independiente, no un fork.
3. Obtén la URL con **Code** en tu nuevo repositorio, clónalo y abre el proyecto con tu herramienta de IA.
4. Envía esta instrucción a un agente con acceso de lectura y escritura:

```text
Lee AGENTS.md e inicializa este proyecto en español.
```

El agente instala las reglas en español, las verifica, elimina solo copias de idioma no modificadas de la plantilla, crea índices reales e informa. Aprueba la incorporación antes del desarrollo funcional. GitHub no ejecuta esto automáticamente. Si la herramienta no lee AGENTS.md automáticamente (p. ej. Claude Code), pídeselo expresamente; en chat sin acceso al proyecto, proporciona archivos o usa un agente con acceso.

## ¿Por qué usarlo?

- Reduce lecturas innecesarias y contexto mediante índices.
- Protege funciones existentes rastreando dependencias antes de cambiar.
- Conserva decisiones y tareas entre sesiones y agentes.
- Delega comprobaciones deterministas a herramientas y anomalías a la IA.

## Cómo funciona

- **ROOT + TREE** — ¿Dónde está el código y qué hace?
- **FLOW_ROOT + FLOW_TREE** — ¿Qué funciones y dependencias afecta el cambio?
- **design/product** — ¿Qué hacer y por qué?
- **design/technical** — ¿Cómo y por qué se implementa?
- **todo** — ¿Qué falta y qué se verificó?
- **Comprobaciones** — ¿Son coherentes reglas mecánicas y referencias?

Reglas → mapas/diseño pertinentes → impacto → TODO → implementación y pruebas → sincronización → comprobaciones → archivo.

## Estructura tras inicializar

```text
AGENTS.md
README.md
LICENSE
docs/
├── RULES.md
├── root/
├── tree/
├── flow-root/
├── flow-tree/
├── todo/
│   └── completed/
└── design/
    ├── product/
    └── technical/
```

La plantilla incluye cinco paquetes de reglas en languages/ y cinco README. Solo se instala el idioma elegido en AGENTS.md y docs/RULES.md; las demás copias no modificadas se limpian una vez. Índices, TODO y diseño empiezan vacíos; módulos reales según necesidades. El README público y la interfaz pueden localizarse independientemente.

## Compatibilidad y límites

Independiente de la tecnología: web, escritorio, móvil, backend, bibliotecas, CLI y proyectos mantenidos. Para agentes con acceso a archivos (Codex, Cursor, Claude Code; pide leer AGENTS.md cuando sea necesario). Sin runtime ni scripts obligatorios: reutiliza herramientas y crea comprobaciones recurrentes solo si aportan valor. Las reglas orientan, no garantizan cumplimiento, menor uso de tokens ni ausencia de errores. Los demos pequeños pueden simplificar el flujo.

[Leer las reglas completas en español](languages/es/RULES.md)

## Licencia

[MIT](LICENSE)
