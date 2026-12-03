# Backlog — MTG Standard Metagame

**Versión:** 0.8
**Fecha:** 2 de diciembre de 2026
**Estado:** MVP local cerrado. La planificación resume estatus y evidencia Git; los criterios detallados se conservan debajo.

## Cómo arrancar Streamlit

Desde la terminal de VS Code, en la carpeta del proyecto, ejecuta:

```powershell
.\.venv\Scripts\python.exe -m streamlit run app.py
```

## Planificación

Los enlaces de requisito llevan a sus criterios detallados en este documento. Los hashes abreviados identifican commits locales cuyo contenido se contrastó con el historial; «Sin commit identificado» indica que no hay implementación atribuible en Git.

### MVP — Ocho requisitos P0

Primer dashboard local para analizar el metajuego de Standard con torneos importados.

| ID | Descripción | Tipo | Prioridad | Estatus | Commit verificable |
|---|---|---|---|---|---|
| [ING-001](#ing-001--importar-archivos-manuales-de-torneos-p0) | Importar torneos mediante archivos locales | Ingesta | P0 | Hecho | `398f5f5` |
| [DAT-001](#dat-001--modelo-y-calidad-de-datos-p0) | Normalizar datos y conservar procedencia | Datos | P0 | Hecho | `398f5f5` |
| [DAT-002](#dat-002--carga-local-automática-de-torneos-p0) | Cargar automáticamente archivos locales | Datos | P0 | Hecho | `f90a265` |
| [DAT-003](#dat-003--almacenamiento-relacional-local-sqlite-p0) | Persistir snapshots y listas en SQLite | Datos | P0 | Hecho | `398f5f5` |
| [ANA-001](#ana-001--métricas-de-metajuego-p0) | Calcular presencia y cobertura | Analítica | P0 | Hecho | `ec05af0` |
| [DASH-001](#dash-001--filtro-temporal-p0) | Filtrar por ventanas temporales | Dashboard | P0 | Hecho | `1dd48a1` |
| [DASH-002](#dash-002--filtro-por-tipo-de-torneo-p0) | Filtrar por categoría de torneo | Dashboard | P0 | Hecho | `ec05af0` |
| [DASH-003](#dash-003--dashboard-principal-p0) | Mostrar metajuego y evolución | Dashboard | P0 | Hecho | `ec05af0` |

### Versión 1

Rediseño de Presencia e incorporación de resultados suizos para el Win Rate y el mapa de enfrentamientos.

**Estado:** Cerrada. Sus cinco requisitos están hechos.

| ID | Descripción | Tipo | Prioridad | Estatus | Commit verificable |
|---|---|---|---|---|---|
| [DAT-004](#dat-004--importar-y-persistir-encuentros-suizos-p1-posterior-al-mvp) | Importar y persistir encuentros suizos | Datos | P1 | Hecho | `86fc233` |
| [DASH-004](#dash-004--rediseño-del-dashboard-local-iteración-aprobada) | Rediseñar la vista local aprobada | Dashboard | P1 | Hecho | `86fc233` |
| [ANA-004](#ana-004--win-rate-suizo-por-arquetipo-p1-hecho) | Calcular Win Rate por arquetipo | Analítica | P1 | Hecho | `aa45640` |
| [ANA-005](#ana-005--evolución-del-win-rate-por-arquetipo-p1) | Mostrar el Win Rate por fecha y arquetipo | Analítica | P1 | Hecho | `54b1ed7` |
| [ANA-006](#ana-006--matriz-de-enfrentamientos-suizos-por-arquetipo-p1) | Mostrar una matriz de enfrentamientos suizos por arquetipo | Analítica | P1 | Hecho | `3b75fe3` |

### Versión 1.1

Incorporar más torneos y afinar la lectura del metajuego con mejores agrupaciones, filtros e histórico.

**Orden sugerido:** Empezar por ANA-007 para que el selector de DASH-005 use categorías coherentes. ING-002 requiere validar la fuente antes de implementarse.

| ID | Descripción | Tipo | Prioridad | Estatus | Commit verificable |
|---|---|---|---|---|---|
| [ANA-007](#ana-007--consolidación-manual-de-etiquetas-de-arquetipo-p1) | Consolidar etiquetas variantes en una categoría común | Analítica | P1 | Hecho | Sin commit identificado |
| [DASH-005](#dash-005--selector-compartido-de-arquetipos-por-presencia-p1) | Limitar los arquetipos visibles según su presencia | Dashboard | P1 | Hecho | Sin commit identificado |
| [ING-002](#ing-002--sincronización-manual-desde-la-web-p2-fuera-del-mvp) | Sincronizar torneos desde una fuente web | Ingesta | P2 | To-do | Sin commit identificado |
| [ANA-003](#ana-003--revisión-manual-de-arquetipos-y-subarquetipos-p2) | Clasificar y dividir arquetipos por lista | Analítica | P2 | To-do | Sin commit identificado |
| [HIST-001](#hist-001--histórico-de-standard-p3-fase-avanzada) | Añadir resúmenes históricos | Histórico | P3 | To-do | Sin commit identificado |

### Versiones futuras

| ID | Descripción | Tipo | Prioridad | Estatus | Commit verificable |
|---|---|---|---|---|---|
| [AUTO-001](#auto-001--actualización-diaria-programada-p4) | Programar actualización diaria | Automatización | P4 | To-do | Sin commit identificado |
| [PUB-001](#pub-001--despliegue-público-p4) | Publicar una versión de solo lectura | Publicación | P4 | To-do | Sin commit identificado |
| [ANA-002](#ana-002--analítica-avanzada-y-predicción-p4-por-definir) | Explorar analítica avanzada | Analítica | P4 | Necesita aprobación | Sin commit identificado |

**Vocabulario de estatus:** To-do, In progress, Necesita aprobación, Aprobado, Hecho, Bloqueado, Cancelado. **Tipo** identifica el ámbito indicado por el prefijo del requisito.

## Convenciones

La versión indica en qué entrega se planifica el requisito. La prioridad indica cuánto aporta al objetivo de esa versión. El orden de trabajo y las dependencias indican qué conviene o hace falta resolver primero.

- **P0:** imprescindible para el MVP (clasificación histórica).
- **P1:** imprescindible para el objetivo de la versión.
- **P2:** importante, se puede aplazar.
- **P3:** deseable si hay capacidad.
- **P4:** candidato de evolución posterior, sin compromiso de entrega.
- Las funciones remotas están fuera del MVP aprobado y requieren validar las fuentes antes de priorizarse para una fase posterior.

## MVP — Requisitos y criterios de aceptación

El MVP es una aplicación local para uso personal con SQLite como almacenamiento relacional persistente. Al iniciar se incorporan los CSV/JSON válidos de `data/` y el dashboard consulta esa base. La carga de seis torneos reales está confirmada en SQLite y DASH-003 recoge las comprobaciones completadas del dashboard. El rediseño visual, la consulta remota y la publicación quedan fuera del MVP.

La [revisión de aceptación del MVP](mvp_acceptance.md) reúne la evidencia de los criterios P0. La importación parcial de archivos con varios torneos se corrigió y verificó. Se completaron las comprobaciones del panel de importación, las etiquetas huérfanas y los límites temporales.

La [guía de entrega local](local_delivery.md) explica el arranque, el traslado de datos y la demostración con una base separada.

### ING-001 — Importar archivos manuales de torneos (P0)
**Comprobación manual:** En una copia aislada, el propietario subió un Standard Challenge y un Standard Showcase Challenge desde el panel lateral. Después de cerrar y volver a iniciar Streamlit, ambos seguían disponibles. Se confirmó que los dos CSV seguían en la carpeta de datos y que SQLite conservaba sus 30 y 32 listas, respectivamente.

También se confirmó la subida de un JSON válido de una lista y el aviso de fecha inválida para un JSON rechazado. SQLite conservó la lista válida y el archivo rechazado quedó fuera de la carpeta de importación. El propietario comprobó en el panel el aviso verde «Archivo guardado e importado. 1 lista procesada.».

**Historia:** Como propietario, quiero subir archivos CSV o JSON de listas publicadas para alimentar el sistema sin depender de una integración remota.

**Aceptación:**
- Permite importar archivos CSV y JSON compatibles con el esquema documentado y acumular datos de varios torneos.
- Carga identificador, fecha, tipo de torneo y listas publicadas disponibles.
- Informa de registros procesados y errores.
- No crea duplicados al importar dos veces el mismo torneo.

### DAT-002 — Carga local automática de torneos (P0)
**Estado:** Implementado con persistencia SQLite.

**Historia:** Como propietario, quiero que al abrir la aplicación se lean automáticamente los archivos de torneos de `data/` para tener disponibles los eventos guardados sin volver a importarlos en cada sesión.

**Aceptación:**
- Al iniciar, detecta archivos CSV/JSON de torneos compatibles ubicados en `data/` e incorpora sus registros a SQLite.
- Solo procesa los archivos de metadatos de torneos definidos por el esquema de importación; los CSV auxiliares por carta y las muestras bajo `data/examples/` no se interpretan como archivos de torneo.
- La incorporación de torneos nuevos sigue siendo manual: se añade el archivo a la carpeta local de datos.
- Los archivos auxiliares, como `archetype_labels.json`, no se tratan como archivos de torneos.
- Se informan los archivos inválidos sin impedir que se carguen los demás archivos válidos.
- Repetir el inicio o procesar de nuevo los mismos archivos no crea listas duplicadas.
- La carga automática respeta las validaciones y reglas de análisis documentadas.

### DAT-003 — Almacenamiento relacional local SQLite (P0)
**Estado:** Esquema, sincronización local y conexión con Streamlit implementados. Se verificaron en una base aislada la reimportación idéntica, la persistencia al arrancar otro proceso y la conservación de la versión aceptada ante archivos inválidos, conflictos y fallos de escritura. Pasaron las 18 pruebas del repositorio con los datos locales.

Una prueba de Streamlit confirmó que una etiqueta manual se conserva cuando desaparece su lista y que el aviso sigue visible al abrir otra sesión. Al restaurar la lista se reaplica la etiqueta y desaparece el aviso. Filtrar la lista fuera de la vista no genera un aviso de orfandad.

**Historia:** Como propietario, quiero que el dashboard use un almacenamiento SQLite normalizado para conservar los torneos y evitar repetir metadatos del evento en cada lista.

**Modelo inicial:**
- `tournaments`: clave `tournament_id`; fecha, título/tipo original, categoría normalizada, total real opcional de participantes, fuente y momento de importación.
- `decks`: clave compuesta por torneo y `deck_id`; jugador, posición, arquetipo original y datos disponibles de la lista. Cada lista pertenece a un torneo.
- `deck_cards`: lista, identificador/nombre de carta, zona (principal o banquillo) y cantidad. La muestra de este evento ya proporciona cartas estructuradas para sus 32 listas publicadas.
- No crear una tabla de jugadores separada inicialmente; el jugador se almacena en la lista. Se reconsiderará si se necesita identificar y analizar jugadores entre eventos.
- Una fila de `decks` es una instancia concreta de una lista en un evento. El arquetipo es una etiqueta clasificatoria, no una entidad que identifique o fusione listas. Un jugador en dos torneos tiene dos registros de lista independientes; cada variación de cartas pertenece a su registro.

**Aceptación:**
- Crear o inicializar la base SQLite local de forma reproducible.
- Guardar el total de participantes una vez por torneo; validar que los valores repetidos del archivo de entrada sean consistentes antes de importarlo.
- Relacionar cada lista con su torneo mediante claves y restricciones de integridad.
- Importar un archivo completo dentro de una transacción: un error no deja un torneo parcialmente actualizado.
- Tratar los archivos como snapshots completos de los torneos que contienen. Si el snapshot no cambió, la importación es una operación sin cambios y no duplica filas.
- Si llega una versión completa válida modificada de un torneo, reemplazar en una transacción sus listas y cartas asociadas. Si la validación o escritura falla, mantener intacta la versión previamente almacenada.
- Si varios archivos aportan exactamente el mismo snapshot de un torneo, no duplicarlo. Si aportan snapshots distintos del mismo torneo, informar del conflicto y no escoger automáticamente.
- Si una lista desaparece en el nuevo snapshot, actualizar los datos del torneo sin borrar sus etiquetas manuales; conservarlas y señalarlas como huérfanas para revisión.
- Mantener los CSV/JSON como formatos de entrada y no como tablas operativas del dashboard.
- Preservar las etiquetas manuales existentes durante la transición o migrarlas con sus claves actuales.
- No inventar datos de cartas cuando la fuente no proporcione listas completas.

### DAT-004 — Importar y persistir encuentros suizos (P1, posterior al MVP)

**Estado:** Importador local implementado y piloto de 635 encuentros aplicado a SQLite. Los resultados alimentan el cálculo de ANA-004.

**Alcance:** importar snapshots CSV desde `data/matches/` después de sincronizar los metadatos de la raíz. Guardar participantes por torneo, encuentros por torneo/fase/ronda y procedencia local. Cada cruce se guarda una vez por pareja canónica de login IDs; marcador de juegos y resultado del encuentro son campos distintos. Los deck IDs y arquetipos se vinculan solo cuando se verifican contra las listas de ese torneo. Los rivales sin lista local siguen contando como participantes y los encuentros sobreviven a la retirada/reimportación de una lista.

**Criterios comprobados para el importador y el piloto:**
- El CSV completo, incluido cualquier cruce opcional de lista, se valida antes de una única transacción por archivo y se rechaza completo si una fila falla.
- Snapshots idénticos no duplican filas; los conflictos con otra fuente o snapshots contradictorios se informan y rechazan; archivos válidos independientes se procesan por separado.
- Un error de validación conserva los encuentros aceptados previamente.
- El piloto contiene 635 cruces: 122 Challenge (6 rondas) y 513 Showcase (8 rondas), 64 listas vinculadas y 438 participaciones desde esas listas. Suizo publicado por MyMTGO; Top 8 de MTGO queda fuera del CSV.
- No usar marcador de juegos como resultado del encuentro, ni trasladar etiqueta de una lista/jugador a otra. ANA-004 aplica las etiquetas manuales vigentes al calcular.

**Límites:** son cruces jugados publicados, no un registro exhaustivo de todos los participantes. No se inventan byes, abandonos, rondas ausentes ni eliminatorias. Los login IDs son identificadores de MyMTGO y no se fusionan entre torneos. Esta tarea no habilita descarga remota o automatización de red.

### ANA-004 — Win Rate suizo por arquetipo (P1, hecho)

**Estado:** Hecho. El propietario confirmó el resultado y la presentación en Presencia, incluida la nota de cobertura debajo de la tabla.

**Evidencia de cierre:** La consulta local de los dos torneos del piloto dio para Jund Sacrifice 26 victorias, 10 derrotas y 36 resultados decisivos (72,2 %). Los 635 encuentros suizos persistidos del piloto tienen ganador registrado. La revisión de la vista fue manual.

**Alcance:** calcular y mostrar en Presencia el resultado agregado de las listas por arquetipo para los filtros temporales y de tipo de torneo vigentes. Usar solo cruces suizos importados con rival y resultado decisivo. Determinar el arquetipo efectivo desde la lista del jugador en ese torneo, respetando las etiquetas manuales vigentes y comprobando el vínculo activo de la lista; no inferir el arquetipo del rival ni trasladar un arquetipo global por jugador. Una lista vinculada cuenta su propio resultado aunque no se conozca el mazo rival. Si ambas listas de un cruce están vinculadas y comparten arquetipo, el resultado aporta una observación por cada lista a la métrica general de ese arquetipo; no se calcula un análisis por emparejamientos.

**Criterios de aceptación:**
- El Win Rate de cada arquetipo es `victorias / (victorias + derrotas)`, agregado sobre los encuentros decisivos de las listas vinculadas seleccionadas. La tabla muestra victorias y derrotas en columnas separadas.
- Empates se muestran aparte y no entran en el denominador. Cruces sin rival se excluyen. La ausencia de lista del rival no excluye el resultado de una lista conocida.
- Si ningún resultado decisivo da una base para el arquetipo en los filtros activos, mostrar «Sin datos», nunca cero.
- Mostrar la cobertura del win rate en una línea propia debajo de la tabla de Presencia. Indicar cuántos torneos seleccionados tienen resultados suizos utilizables y señalar cuándo faltan datos.
- Los filtros de fecha y tipo de torneo son los mismos que los de Presencia y usan la fecha del torneo.
- En una consulta o muestra que aísle los dos torneos del piloto, con las etiquetas originales de Jund, comprobar 26 victorias, 10 derrotas, 36 resultados decisivos y 72,2 %.
- Conservar la métrica enfocada en resultados de listas: no deduplicar el resultado cuando las dos listas vinculadas del mismo arquetipo aportan cada una su resultado.

### ANA-005 — Evolución del Win Rate por arquetipo (P1)

**Estado:** Hecho. Depende de [ANA-004](#ana-004--win-rate-suizo-por-arquetipo-p1-hecho). [Comprobaciones](learning_journal.md#entrada-024--win-rate-suizo-y-matriz-de-enfrentamientos-03122026).

**Objetivo:** Añadir una pestaña «Win Rate» junto a «Presencia» y «Evolución», con un gráfico y una tabla por fecha del torneo para consultar cómo cambia el Win Rate suizo de cada arquetipo.

**Criterios de aceptación:**
- Aplicar los filtros vigentes de fecha y tipo de torneo y reutilizar las reglas de ANA-004 para vincular resultados a listas y resolver su arquetipo efectivo.
- Si varios torneos seleccionados coinciden en una fecha, sumar las victorias y derrotas por arquetipo antes de calcular el porcentaje. Mostrar ambos recuentos en la tabla. Los empates quedan fuera del denominador.
- Si un arquetipo no tiene resultados decisivos en una fecha de la selección, mostrar «Sin datos» en la tabla y dejar un hueco en el gráfico.

### ANA-006 — Matriz de enfrentamientos suizos por arquetipo (P1)

**Estado:** Hecho. Depende de los encuentros persistidos por [DAT-004](#dat-004--importar-y-persistir-encuentros-suizos-p1-posterior-al-mvp). [Comprobaciones](learning_journal.md#entrada-024--win-rate-suizo-y-matriz-de-enfrentamientos-03122026).

**Objetivo:** Comparar el rendimiento de cada pareja de arquetipos mediante un mapa de calor cuadrado, con los mismos arquetipos en filas y columnas. Cada celda representa el Win Rate del arquetipo de la columna contra el de la fila.

**Criterios de aceptación**

- Mostrar «Enfrentamientos» en la cuarta pestaña principal, «Mapa de calor», después de «Presencia», «Evolución» y «Win Rate».
- Incluir todas las fechas disponibles por defecto y permitir acotar la selección con un rango de fechas del torneo.
- Usar los cruces suizos persistidos en SQLite que tengan una lista activa y un arquetipo identificado en ambos lados del encuentro. Aplicar las etiquetas manuales vigentes. Un cruce con un solo arquetipo identificado queda fuera de las celdas.
- Sumar las victorias y las derrotas de los cruces seleccionados de cada pareja antes de calcular `victorias / (victorias + derrotas)`. Registrar los empates aparte y excluirlos del denominador.
- Mostrar el porcentaje y el número de cruces decisivos en cada celda, con una escala de color centrada en 50 %. Mostrar en el detalle las victorias, derrotas y empates desde la perspectiva del arquetipo de la columna. Sin cruces decisivos, la celda es gris y muestra «Sin datos».
- Cada cruce decisivo entre arquetipos diferentes aporta resultados recíprocos. En la diagonal, mostrar 50 % si hay cruces decisivos y contar cada cruce una vez para el tamaño de muestra.
- Mostrar la cobertura como cruces del filtro con ambos arquetipos identificados frente a todos los cruces suizos del filtro. Contar cada encuentro una sola vez en la cobertura.
- En una muestra con 7 victorias de Jund, 3 derrotas y 1 empate frente a Azorius, la celda de la columna Jund y fila Azorius muestra 70 %, y la recíproca, 30 %. Ambas muestran 10 cruces decisivos y el detalle registra 1 empate.

### DAT-001 — Modelo y calidad de datos (P0)
**Aceptación:**
- Almacena datos normalizados en SQLite con referencia a la fuente y momento de importación.
- Distingue datos ausentes de valores cero.
- Permite actualizar un torneo existente sin dejar datos parciales ante un fallo.
- Conserva el nombre original del evento y, cuando la fuente lo indique, el total real de participantes. No deduce participantes de sufijos como 16, 32 o 64.
- Guarda el total real de participantes una sola vez como metadato opcional del torneo. El formato de entrada por filas puede repetir el mismo valor para todas las listas; la importación lo normaliza a un único dato de torneo.

### ANA-001 — Métricas de metajuego (P0)
**Aceptación:**
- Calcula presencia de arquetipo como su número de listas dividido por todas las listas publicadas importadas que pasan los filtros.
- Incluye los registros con arquetipo vacío en el denominador y los presenta en una categoría separada «Sin etiquetar».
- En varios torneos suma los recuentos y denominadores; no promedia porcentajes por evento.
- Muestra el recuento y denominador usados junto al porcentaje.
- Recalcula resultados al cambiar filtros.
- Separa la presencia entre listas publicadas de la cobertura del torneo (listas publicadas / participantes reales) cuando el total de participantes esté disponible.
- En la cobertura combinada, suma listas publicadas y participantes solo si se conoce el total de participantes de todos los eventos seleccionados. Si falta alguno, indica que la cobertura conjunta está incompleta.

### DASH-001 — Filtro temporal (P0)
**Comprobación:** El propietario confirmó el límite de 7 días. Una ejecución aislada de Streamlit verificó los de 15 días y 2 y 3 meses naturales, con hoy incluido y los eventos futuros excluidos. Los recuentos de la tabla, la cobertura por torneo y los denominadores de la evolución coincidieron para cada selección.

**Aceptación:**
- Se basa en la fecha del torneo e incluye hoy.
- Opciones: 7 días, 15 días, 30 días, 2 meses naturales y 3 meses naturales.
- Predeterminado: 30 días.
- Todos los indicadores y gráficos respetan el periodo seleccionado.

### DASH-002 — Filtro por tipo de torneo (P0)
**Aceptación:**
- Opciones: Ambos, Standard Challenge y Standard Showcase Challenge.
- Normaliza sufijos numéricos del nombre del evento (por ejemplo, 16, 32 o 64) dentro de su categoría correspondiente, conservando el título original para trazabilidad.
- Predeterminado: Ambos.
- Compatible con el filtro temporal.
- La combinación de torneos usa recuentos de mazos, no promedios simples de porcentajes.

### DASH-003 — Dashboard principal (P0)
**Estado:** Piloto verificado en SQLite y comprobaciones del dashboard completadas. El propietario revisó el piloto y la base de prueba en Streamlit. El arranque sin torneos se comprobó con una ejecución aislada de Streamlit.

**Comprobaciones con el piloto del 20 al 24 de noviembre de 2026:**

- [x] Evolución del 20 de noviembre: denominador de 64 listas al combinar los dos Challenge.
- [x] Filtro de categoría: Ambos devuelve 190 listas, Showcase devuelve las 32 del día 21 y Standard Challenge devuelve 158.
- [x] «Sin etiquetar» el 24 de noviembre: 7 listas sobre 32 (21,9 %).
- [x] Cobertura conjunta: 190 listas sobre 457 participantes (41,6 %).
- [x] Límite temporal con la base de prueba: con Ambos, al cambiar de 30 a 7 días se pasó de 2 listas a 1 y la cobertura pasó de incompleta al 25 %.
- [x] Confirmar el aviso de filtros sin resultados y la cobertura incompleta con la [base de prueba separada](dashboard_validation.md). El propietario comprobó ambos casos en Streamlit.
- [x] Arranque sin torneos: una ejecución aislada de Streamlit creó la base vacía y mostró el aviso inicial sin excepciones.

**Aceptación:**
- Muestra distribución por arquetipo y evolución agrupada por fecha del torneo.
- Si hay varios eventos de la categoría seleccionada en una misma fecha, agrega sus recuentos.
- El gráfico temporal muestra recuentos y porcentajes con el denominador correspondiente, incluida «Sin etiquetar».
- Presenta estado vacío cuando aún no hay datos.
- Muestra fecha de última actualización, número de listas publicadas y cobertura de participantes disponible o incompleta.

### ING-002 — Sincronización manual desde la web (P2, fuera del MVP)
**Historia:** Como propietario, quiero pulsar «Actualizar datos» para buscar torneos nuevos y revisar cambios en los ya registrados.

**Aceptación:**
- La acción se inicia solo por el usuario.
- Descubre torneos disponibles y compara identificadores, sin depender únicamente de la última fecha registrada.
- Inserta nuevos, modifica existentes que hayan cambiado y no duplica los demás.
- Conserva registros válidos ante errores parciales.
- Resume nuevos, actualizados, sin cambios y fallidos.
- Antes de implementarlo, se valida acceso, estabilidad, condiciones de uso y cobertura de la fuente.

## Fases posteriores

### AUTO-001 — Actualización diaria programada (P4)
Reutiliza el proceso de sincronización y registra resultados y errores sin intervención del usuario.

### PUB-001 — Despliegue público (P4)
La aplicación puede alojarse en Internet y ofrecer consultas de solo lectura; las acciones de importación, actualización y administración quedan protegidas. Se evalúan costes, seguridad y licencias de datos.

### HIST-001 — Histórico de Standard (P3, fase avanzada)
Pestaña independiente con resúmenes de arquetipos y evolución por periodos anteriores; no requiere explorar cada mazo en detalle. El almacenamiento en archivos Parquet u otro sistema de archivo se decidirá según necesidades reales.

### ANA-002 — Analítica avanzada y predicción (P4, por definir)
Explorar análisis estadísticos y modelos predictivos una vez validada la calidad y representatividad de los datos.

### ANA-003 — Revisión manual de arquetipos y subarquetipos (P2)
Permitir que el propietario revise la etiqueta publicada de cada mazo y le asigne una categoría analítica propia. La revisión debe admitir tanto combinar nombres distintos en una categoría común como dividir un mismo nombre publicado en varios subarquetipos (por ejemplo, variantes de Azorius Momo), según criterios definidos manualmente.

**Criterios de aceptación:**
- Conservar la etiqueta original de la fuente para trazabilidad.
- Asignar o cambiar la categoría de análisis por mazo, con opción de usar una misma categoría para varios mazos.
- Recalcular recuentos y porcentajes tras una reclasificación, manteniendo la regla del denominador que incluye «Sin etiquetar».
- No inferir subarquetipos automáticamente; la división requiere revisar listas completas o disponer de criterios verificables.

**Dependencia y prioridad:** evolución posterior al MVP. La muestra incluye listas completas de los 32 mazos publicados de este evento, pero no todas las 52 participaciones; cualquier división manual debe basarse en revisar las cartas de cada lista y dejar claro ese límite de cobertura.

### DASH-004 — Rediseño del dashboard local (iteración aprobada)

**Prioridad:** P1.

**Objetivo:** facilitar la preparación de torneos desde el dashboard local.

**Estado:** Hecho. El propietario confirmó la revisión de Presencia en el dashboard local.

**Evidencia de cierre:** El propietario comprobó la ordenación numérica del porcentaje de Top 8, el tratamiento de los puestos ausentes y que la ficha abre la lista mejor clasificada entre las que tienen cartas. Una consulta en solo lectura a SQLite confirmó que el piloto del 20 al 24 de noviembre de 2026 contiene 190 listas publicadas. Para Jund Sacrifice, 3 de 17 listas quedaron en el Top 8 (17,6 %) y su Meta Share fue del 8,9 %.

**Alcance aprobado:** mantener Streamlit, SQLite y Plotly en Evolución. Presencia es la pestaña inicial e incluye una tabla seleccionable con Arquetipo, Meta Share, Listas en Top 8, % de sus listas en Top 8 y Win rate; ordena por Meta Share descendente y desempate alfabético estable. Una fila por arquetipo, incluyendo «Sin etiquetar», y Meta Share sobre todas las listas publicadas en los filtros activos. Listas en Top 8 muestra «N de D» usando solo listas con puesto comparable en ese arquetipo; su porcentaje es una columna numérica ordenable y queda sin datos cuando no hay base comparable. Top 8 cuenta únicamente puestos finales explícitos del 1 al 8, sin inferir resultados de formatos ambiguos. Se aclara junto a la tabla que puestos faltantes/no comparables se excluyen del denominador y, al seleccionar un arquetipo afectado, se indica cuántas listas quedan excluidas. Para el piloto completo, Jund Sacrifice debe mostrar 3 de 17, 17,6 % y Meta Share 8,9 %. La columna Win rate presenta el cálculo de ANA-004 y permanece «Sin datos» cuando no hay resultados decisivos para el arquetipo en los filtros. La selección abre en la misma vista una ficha del arquetipo con la lista con cartas de mejor puesto numérico disponible en los filtros, mostrando posición, fecha, torneo, jugador cuando conste y cantidades por zona. Conserva filtros, etiquetado manual, importador y Evolución. La cobertura de participantes y el detalle general de listas no aparecen en Presencia.

**Criterios de aceptación:**
- La tabla tiene una fila por arquetipo, orden descendente por Meta Share y desempate estable. Incluye «Sin etiquetar» y la cuenta en el denominador. Junto al Win rate se muestran las columnas Victorias, Derrotas y Empates.
- Meta Share se calcula sobre todas las listas publicadas de los filtros activos.
- Listas en Top 8 muestra el recuento y denominador comparable como «N de D». El porcentaje se puede ordenar numéricamente; sin puestos comparables muestra «Sin datos», nunca cero.
- Top 8 incluye solo posiciones finales explícitas del 1 al 8. Se excluyen del denominador los puestos faltantes o no comparables y se informa el total excluido para el arquetipo seleccionado.
- Con el piloto completo, Jund Sacrifice muestra 3 de 17, 17,6 % y Meta Share 8,9 %.
- Win rate muestra el porcentaje de ANA-004 o «Sin datos» si el arquetipo carece de resultados decisivos en los filtros activos.
- La selección abre una ficha en Streamlit con la lista de puesto numérico mejor clasificada que tenga cartas estructuradas dentro de los filtros; el orden de desempate es fecha más reciente y claves estables.
- La ficha etiqueta el logro con puesto real, fecha, torneo y jugador si existe, y muestra cantidades de cartas del mazo principal y banquillo. Si no hay lista comparable con cartas, lo indica explícitamente.
- La selección usa el arquetipo mostrado, incluidas etiquetas manuales, y las cartas se unen por `(tournament_id, deck_id)`.
- Presencia no muestra el panel de cobertura ni el detalle general de listas. Se conservan filtros, etiquetado manual, importador y Evolución.

## Requisitos adicionales de Versión 1.1

### ANA-007 — Consolidación manual de etiquetas de arquetipo (P1)

**Estado:** Hecho. El propietario revisó las agrupaciones en el dashboard local y confirmó el cierre.

**Objetivo:** Reducir el ruido de etiquetas variantes mediante una categoría analítica común.

**Criterios de aceptación**

- Aplicar las correspondencias exactas aprobadas por el propietario. Primero se toma la etiqueta manual de la lista si existe, o la etiqueta de origen en su defecto. La correspondencia se aplica sobre la etiqueta resultante y los vacíos se muestran como «Sin etiquetar».
- Conservar la etiqueta de origen y cada lista publicada con sus cartas como registros separados. Las etiquetas sin correspondencia aprobada conservan su categoría actual.
- Usar la categoría común de forma consistente en Presencia, Evolución, Win Rate y Mapa de calor. La correspondencia se define de forma explícita, sin inferirla a partir de sufijos o cartas.
- Mantener en [ANA-003](#ana-003--revisión-manual-de-arquetipos-y-subarquetipos-p2) la revisión y división por lista. El estudio de subvariantes según sus cartas corresponde a esa revisión.

**Correspondencias aprobadas**

| Etiqueta variante | Categoría común |
|---|---|
| `Boros Momo_Falcon_2 new` | Boros Momo |
| `Dimir Midrange Milkshake_1 new` | Dimir Midrange |
| `Dimir Reanimator_IlNano_4 new` | Dimir Reanimator |
| `Jund Sacrifice_ZNT_2 new` | Jund Sacrifice |
| `Selesnya Offense` | Selesnya Gearhulk |

### DASH-005 — Selector compartido de arquetipos por presencia (P1)

**Estado:** Hecho. El propietario comprobó en el dashboard local las opciones «5» y «10» en Evolución, Win Rate y Mapa de calor y confirmó el cierre.

**Objetivo:** Usar un selector compartido en Evolución, Win Rate y Mapa de calor para concentrar la vista en los arquetipos más presentes.

**Criterios de aceptación**

- Ofrecer «Todos», «5» y «10» en los filtros del dashboard. «Todos» conserva la vista actual de cada pestaña. Presencia muestra todos los arquetipos en las tres opciones.
- Para «5» y «10», usar el mismo conjunto de arquetipos en las vistas participantes. Seleccionarlos por presencia descendente entre todas las listas publicadas que pasan los filtros generales vigentes, con desempate alfabético estable. La clasificación usa la presencia y las vistas mantienen sus porcentajes y denominadores originales al ocultar arquetipos.
- Mantener «Sin etiquetar» en el denominador de presencia. Puede entrar en el conjunto seleccionado si su presencia lo sitúa entre los primeros. Win Rate y Mapa de calor mantienen sus reglas de disponibilidad de resultados. La matriz sigue requiriendo dos arquetipos identificados.
- Aplicar el mismo conjunto a ambos ejes de la matriz. Los filtros generales determinan la clasificación por presencia. El rango propio de Mapa de calor determina los cruces que alimentan las celdas y el denominador de cobertura de la matriz.

## Descubrimiento pendiente para una fase posterior

- Evaluar una extracción bajo demanda por rango de fechas que genere archivos para revisión e importación local. Es una propuesta para la siguiente fase.
- Evaluar MTGpile como posible fuente futura. El piloto utilizó sus fichas públicas para cuatro de los cinco torneos añadidos. Antes de automatizar, comparar con la referencia de MTGO, comprobar la estabilidad de las páginas y revisar sus condiciones de uso.
- Contrastar otras fuentes remotas, disponibilidad, estabilidad y condiciones de uso antes de automatizar.
- Priorizar las mejoras visuales cuando se defina el alcance de una fase posterior.

## Fuera de alcance inicial
- Acceso público en Internet.
- Sincronización diaria desatendida.
- Explorador histórico detallado.
- Modelos predictivos de producción.
- Infraestructura compleja de escalado sin necesidad demostrada.
