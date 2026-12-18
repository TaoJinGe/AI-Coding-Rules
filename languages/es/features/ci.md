## CI local primero
- Antes de un release formal, ejecuta por defecto localmente comprobaciones automáticas, pruebas, compilación, empaquetado y verificación en entorno nativo o equivalente apropiado. Registra comandos reproducibles, resultados, commit, hashes y entorno; no presentes artefactos antiguos como actuales.
- Si el entorno local no puede construir o verificar un destino, complementa con GitHub Actions u otra CI autorizada; respeta protección de ramas y controles de nube obligatorios sin eludirlos por éxito local.
- Tras superar todas las comprobaciones aplicables y obtener permiso de release, sube artefactos reales directamente a GitHub Releases o canal fiable acordado. Ante fallo conserva evidencias y detén el release afectado; reutiliza artefactos verificados e inalterados.
