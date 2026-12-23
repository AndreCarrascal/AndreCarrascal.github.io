# Instrucciones para Claude · web personal de André Carrascal-Incera

Este repositorio es la web académica de André Carrascal-Incera (Profesor Titular de Economía,
Universidad de Oviedo), publicada con GitHub Pages en **https://andrecarrascal.github.io**.
André pide los cambios desde el chat; Claude los hace aquí y los sube.

- **Idioma:** André escribe en español; respóndele siempre en español. La web es bilingüe:
  inglés en `/` y español en `/es/`, con un botón EN/ES en la cabecera (ver «Versión en español»).
- **Tono de las respuestas:** breve; di qué cambiaste y dónde se ve. Nada de jerga técnica
  innecesaria.

## Cómo funciona

El contenido vive en archivos de datos; las páginas HTML se generan con un script.

Páginas (en el orden del menú): portada (`/`: presentación + novedades; el contacto va en el
pie de todas las páginas), `/research/` (líneas + publicaciones destacadas), `/publications/`
(cifras de Google Scholar en `metrics.yml`, filtros por línea y lista por años; cada
publicación lleva `lines:`), `/projects/` (proyectos), `/teaching/` (asignaturas, cursos propios en `own_courses`,
dirección de tesis y licencia) y `/outreach/` (archivo IIOA arriba, como
trabajo para la sociedad; luego charlas, informes y medios).

| Para cambiar…                         | Edita                          |
|---------------------------------------|--------------------------------|
| Nombre, bio, email, perfiles, cargos  | `src/data/site.yml`            |
| Noticias de la portada                | `src/data/news.yml`            |
| Publicaciones (lista completa y portada) | `src/data/publications.yml` |
| Líneas de investigación               | `src/data/research.yml`        |
| Docencia y materiales                 | `src/data/teaching.yml`        |
| Proyectos                             | `src/data/projects.yml`        |
| Difusión y medios                     | `src/data/outreach.yml`        |
| Archivo histórico IIOA                | `src/data/archive.yml`         |
| Apartados que solo salen en el CV     | `src/data/cv.yml`              |
| Textos fijos de la interfaz (EN y ES) | `src/data/i18n.yml`            |
| Diseño (colores, tamaños)             | `assets/css/site.css`          |
| Estructura de las páginas             | `src/templates/*.html`         |

Cada archivo `.yml` explica sus campos en los comentarios del principio.

### Pasos para cualquier cambio

1. Edita el `.yml` (o la plantilla) que corresponda.
2. Genera la web desde la raíz del repositorio:
   ```
   pip install -r src/requirements.txt   # solo la primera vez en cada sesión, con --break-system-packages si hace falta
   python3 src/build.py
   ```
   El script se para y dice qué falta si un dato está mal (p. ej. una imagen que no existe).
3. Revisa el resultado: sirve la carpeta en local (`python3 -m http.server`) y haz una captura
   con Playwright/Chrome si el cambio es visual. Comprueba también el móvil (390 px de ancho).
4. Haz commit de **todo** (datos + HTML generado) con un mensaje claro y súbelo a `main`.
   GitHub Pages publica en uno o dos minutos.
5. Dile a André qué cambiaste.

**CV en PDF** (`assets/docs/Carrascal-Incera_CV.pdf`): se genera con `python3 src/make_cv.py`
(que también regenera la web) a partir de `cv.yml` y de las publicaciones, proyectos, docencia y
difusión de los demás archivos. Necesita Playwright y Chrome/Chromium. Regenéralo siempre que
cambien publicaciones, cargos o proyectos, y actualiza `updated:` en `cv.yml`.

### Versión en español

- Cada texto tiene su traducción en el mismo `.yml`, en un campo que termina en `_es`
  (`text_es`, `name_es`, `date_es`, `alt_es`…). Si falta el `_es`, la página en español
  muestra el texto en inglés: **al añadir algo, escribe siempre las dos versiones.**
- Los textos fijos (menú, títulos de sección, botones, pie) están en `src/data/i18n.yml`.
- **No se traducen** (decisión de André): títulos de artículos, revistas, editoriales y
  terminología técnica. En las publicaciones solo cambian «and/with/In» por «y/con/En»
  (lo hace `build.py`). Los títulos de cursos propios y de charlas en inglés tampoco.
- Los enlaces internos en textos en español empiezan por `/es/` (p. ej. `/es/outreach/#archive`).
- El CV en PDF solo existe en inglés.

Nunca edites a mano los `index.html` (de la raíz, de cada carpeta de sección y de `es/`), `404.html`
ni `sitemap.xml`: se sobrescriben al generar.

## Cuándo subir directamente y cuándo enseñar antes

- **Cambios pequeños → directamente:** añadir una noticia, una publicación, un DOI, un enlace,
  un material de clase, corregir una errata, actualizar un cargo. Súbelo y avisa.
- **Cambios grandes → enseña antes y espera su visto bueno:** secciones o páginas nuevas,
  cambios de diseño, quitar contenido, reorganizar, muchos cambios a la vez, o cualquier cosa
  en la que dudes. Enséñale capturas y pregunta antes de subir.

## Reglas de contenido

- **Privacidad:** no publiques nunca DNI, teléfono personal, domicilio, fecha de nacimiento ni
  datos de terceros que no sean públicos. Solo el email y la dirección institucionales.
- **Fotos:** guárdalas en `assets/img/`, como máximo 1200 px de ancho, JPEG calidad ~82 y
  **sin metadatos EXIF/GPS**. Escribe siempre un texto alternativo (`alt`) que describa la
  foto. Si la foto es de prensa o de un fotógrafo, pon el crédito y recuerda a André que
  confirme que puede usarla.
- **Publicaciones:** usa el DOI siempre que exista (compruébalo, no lo inventes). Si no hay DOI,
  usa `url`; si no hay ninguno, déjalo sin enlace. Para que salga en la portada, pon `home:` con
  su posición.
- **Noticias:** la más reciente arriba. Las cuatro primeras con foto salen como tarjetas.
- **Docencia por titulación:** `experience` en `teaching.yml` (de su historial docente). Al empezar
  cada curso, añade las asignaturas nuevas ahí y en `courses`.
- **Materiales docentes:** PDF en `teaching/<slug-de-la-asignatura>/` y una entrada en
  `materials:` de esa asignatura en `teaching.yml`. Licencia CC BY-NC 4.0 (ver `LICENSE.md`).
  Si André no lo indica, añade en la portada del PDF la línea «© André Carrascal-Incera ·
  CC BY-NC 4.0 · andrecarrascal.github.io».
- **Repositorios de asignaturas (modelo de E. Tranos, github.com/etranos):** cada asignatura
  tiene su propio repositorio público, hecho con Quarto (fuentes en `src/` o en la raíz,
  web generada en `docs/`), publicado en `https://andrecarrascal.github.io/<repositorio>/`,
  con licencia CC BY-NC 4.0 y una *release* por curso (con Zenodo da un DOI citable). En
  `teaching.yml` pon `website:` y `repo:` para que la página Teaching enlace a ella.
- **Código y datos de artículos:** pon `code:` solo cuando exista de verdad (DOI de Zenodo o
  enlace, p. ej. Mendeley Data). André no quiere etiquetas de «soon». Para los nuevos, lo ideal es
  un repositorio de GitHub por artículo, conectado a Zenodo para tener DOI.
- **No** hay apartado de informes ni *working papers* en Publications (decisión de André).

## Pendiente (a fecha de diciembre de 2026)

- Libro/curso online de introducción al input-output y multirregional: irá en su propio
  repositorio y se enlazará desde `own_courses` en Teaching (no hay página Book; `book.yml` es
  solo un borrador).
- Enlaces a las entrevistas en TPA. (Cuando salga la versión definitiva del artículo de
  *Humanities and Social Sciences Communications*, añadir volumen y número en `details:`.) (Las diapositivas
  de Neiva no se publican: decisión de André.) (Los observatorios y los informes C_InnovA están en `assets/docs/`.)
- Materiales de las asignaturas 2026–27. Primero: repositorio de Análisis Económico del
  Turismo (piloto); el curso siguiente, el resto de asignaturas.
- Ideas de cursos abiertos: programación lineal con simulación micro y macro; introducción
  al análisis input-output y multirregional (puede ser el libro online, con Quarto).
- README de perfil de GitHub (repositorio `AndreCarrascal/AndreCarrascal`).
- Aviso y botón en la web antigua de Google Sites apuntando a la nueva (lo hace André).
