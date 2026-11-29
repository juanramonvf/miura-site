# Miura — sitio oficial

Sitio público estático de Miura y Miura Panel. Se publica en GitHub Pages desde el artefacto de GitHub Actions, con el dominio `miura.srtgateway.ovh`; ningún servidor VPS sirve sus páginas.

## Desarrollo local

Requiere Python 3 y Node.js/npm para las pruebas de navegador.

```sh
python3 scripts/build.py --output dist
python3 scripts/check.py dist
npm ci
npx playwright install chromium
npm run test:e2e
python3 -m http.server 8000 --directory dist
```

El build obtiene la versión, instalador y SHA-256 desde el manifiesto canónico `https://juanramonvf.github.io/miura-panel/updates/stable.json`. Rechaza versiones no estables, URLs fuera del release oficial o versión/hash inválidos. No se mantiene un número de versión manual en este repositorio.

## Contenido y rutas

- `/`: portada Miura; el catálogo `src/apps.json` incluye solo aplicaciones existentes.
- `/panel/`: funciones verificables, capturas del Panel real en modo demo, descarga estable y hash.
- `/help/`, `/news/`: ayuda pública y novedades/versiones.
- `help.html`, `ayuda.html`, `news.html`, `novedades.html` y `changelog.html`: aliases de compatibilidad que conservan el fragmento de URL.
- `README.txt`: resumen de terminal migrado, con instalador y SHA obtenidos del manifest en cada build.
- `CNAME`: dominio GitHub Pages. No sustituye la configuración de Pages ni modifica DNS.

Las capturas se toman del Panel real en modo de demostración, con datos ficticios y sin información de servidores. No deben sustituirse por mockups ni datos de producción.

## Pruebas y publicación

La workflow `.github/workflows/pages.yml` valida cada pull request y despliega únicamente `main` a GitHub Pages. Tras cada release, el procedimiento gestionado espera a que el workflow oficial de `miura-panel` publique y verifique el manifiesto Pages, y después ejecuta `workflow_dispatch` de esta workflow. Ese disparo compara versión/URL/hash y solo construye y despliega si el feed cambió; un feed idéntico omite build y deploy. El schedule de respaldo corre a los minutos 7, 22, 37 y 52 de cada hora, fuera de la ventana de mayor carga al inicio de la hora. GitHub puede retrasar u omitir schedule events; no son una garantía temporal. Las Actions de terceros están fijadas a SHA completos; el workflow limita permisos por job y no usa secretos del repositorio.

Las pruebas Python verifican contenido, rutas locales, HTTPS/hosts permitidos, aliases, CNAME, producto único y pins de Actions. `npm audit` bloquea vulnerabilidades altas; Playwright Chromium comprueba navegación, descarga/hash y ausencia de desbordamiento horizontal en escritorio y móvil.

### Publicación autónoma

Para cambios del sitio, trabaja en el worktree registrado y vinculado; comprueba base, diff e instrucciones. Usa `openclaw_direct__github_publish` con la clave explícita de esa sesión para publicar/editar/aterrizar PR; readiness es observacional y `write=unknown` no equivale a denegación. Si el resultado queda incierto, conserva el `requestId` y reconcilia antes de reintentar. La identidad OAuth gestionada del Gateway puede usar `gh` para el trigger oficial si `github_identity_status` está disponible, `gh api user` confirma `juanramonvf`, el perfil seleccionado coincide y el repo exacto informa `permissions.push=true`; no imprimas ni copies tokens. Para cada release de Miura, espera que el release y el workflow oficial `Miura Pages after immutable release` hayan terminado con éxito y verificado el manifiesto, y ejecuta desde `main`: `gh workflow run pages.yml --repo juanramonvf/miura-site --ref main`. Comprueba el nuevo run `workflow_dispatch`: `feed-gate` debe pasar; si la metadata no cambió, build/deploy deben omitirse; si cambió, ambos deben terminar correctamente. El schedule es respaldo ante un disparo ausente, no la ruta primaria. No insertes tokens en Actions, URLs, comandos o el repositorio. Tras integrar cambios del sitio, verifica los runs y el contenido público (`/panel/`, feed y manifiesto) antes de cerrar el checkpoint.

## Añadir una aplicación real

Añade una entrada en `src/apps.json` solo cuando exista el producto y su repositorio oficial. Incluye rutas y documentación verificables; no registres productos planificados o ficticios.
