## 12. Public GitHub README localization 

- Public README localization is independent of working language and enabled by default at initialization: README.md (Simplified Chinese source), README.en.md, README.zh-TW.md, README.es.md, README.ja.md. Respect explicit opt-outs or other languages/base; do not duplicate the base. Preserve established naming and languages.
- Keep navigation order and relative links consistent, mark current language, sync feature/install/use/config/security content from the chosen base, check links and missing translations. Do not change software UI languages without authorization merely because README is translated.
- AI Coding Rules upstream always maintains five complete translations; derived projects default to five and may explicitly opt out. Preserve custom READMEs, translate confirmed facts only and do not fabricate functionality, downloads or progress.
- Use the real project name as README title and describe its actual purpose. Use consistent language navigation and real relevant version, license and CI badges; omit unconfigured or unverified badges. GitHub About description is a single field without native language switching; use the confirmed public language or concise bilingual text within platform limits, with five-language details in README. Do not rename the repository or change visibility, homepage or topics without separate authorization.

- For the template's five-language convention, default order is 简体中文 · English · 繁體中文 · Español · 日本語; other projects may adjust for agreed languages.
- Center the language navigation at the top of each version, bold the current language, use clickable relative links for others, and support mutual switching.
- Update the agreed base first, then sync enabled translations; the agreed base governs discrepancies.
