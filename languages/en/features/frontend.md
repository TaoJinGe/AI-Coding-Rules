## 9. Frontend and shared UI (when applicable)

- Identify source page, shared/private template, shared/private style/script, or generated output before editing. Shared styles, theme variables, layout, navigation/header/footer/sidebar, dialogs, forms, uploads, history, API configuration, language switches/cards/buttons and reusable areas have wider impact; mark and explain affected pages.
- Prefer page-private styles for local changes; shared styles only for semantically consistent reuse. Do not pollute shared styles for one page or alter selectors without checking script/template/external dependencies.
- Do not change shared DOM hierarchy, class/id/data-* attributes, field names, button meaning/target, compatibility or embed private content in shared templates without approval.
- Preserve visual style, mobile layout, dialogs, upload, history, API configuration, field names/parameters/submit paths, navigation and consistent behavior across existing languages; verify affected variants.
- New-tab navigation only for enabled areas that need the original page preserved. Ordinary navigation, login/register, anchors, tabs, dialogs and continuous flows keep existing behavior; no forced new tab for non-enabled areas. Use noopener for new tabs (e.g. rel="noopener"); preserve targets and language consistency. Not an SEO tactic.

- Before editing shared styles, explicitly assess multiple pages, mobile layout and shared interactions; first see whether private page styles suffice.
- detailed code index entries for shared areas must state the pages or areas they control.
- For new tabs use e.g. `<a target="_blank" rel="noopener">` or `window.open(url, '_blank', 'noopener')` where applicable; follow the stack and verify behavior.
- HTML, DOM, class/id/data-* and browser-navigation clauses apply only to real web interfaces; native GUI follows shared-area, layout, component and behavior compatibility principles without inventing web structures.
