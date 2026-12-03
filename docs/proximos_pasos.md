# Próximos pasos

El MVP local de MTG Standard Analyst está cerrado y validado. Puede servir como **versión 1.0.0** y punto de comparación para las próximas entregas. Las versiones de abajo son orientativas. El rediseño y la demo pueden avanzar por separado. La actualización programada depende de que la extracción por fechas funcione bien bajo demanda.

## Hitos propuestos

### 1. Rediseñar el dashboard · v1.1.0 (versión orientativa)

**Estado:** La vista local ya incorpora Presencia y Evolución. DASH-004 sigue pendiente en el backlog.

Presencia muestra una tabla de arquetipos con Meta Share, Top 8 y Win Rate suizo agregado, y permite abrir una ficha con la lista de mejor puesto que tenga cartas estructuradas. El alcance del rediseño está en DASH-004.

### Encuentros suizos y Win Rate · DAT-004

**Estado:** DAT-004 y el Win Rate agregado de ANA-004 están hechos. ANA-005 y ANA-006 están implementados en local y siguen en curso en el backlog.

La pestaña Win Rate añade el gráfico y la tabla por fecha del torneo. Mapa de calor compara el Win Rate del arquetipo de la columna contra el de la fila, con un rango de fechas propio y un indicador de cobertura de cruces.

El CSV local de MyMTGO contiene 635 cruces suizos de dos torneos. La base los conserva por evento con los dos participantes, marcadores de juegos, resultado y procedencia, incluidos los rivales sin lista local. No incluye byes, abandonos ni eliminatorias. La fuente y el alcance están en [`data/matches/README.md`](../data/matches/README.md).

### 2. Traer torneos por fechas bajo demanda · v1.2.0

Probar dos rangos de fechas con Standard Challenge y Standard Showcase Challenge. Usar MTGO como referencia y contrastar la cobertura, la estabilidad y las condiciones de uso de la fuente candidata. La primera entrega puede ser un comando local que prepare archivos para revisar. Un botón en el dashboard puede ejecutar ese mismo proceso más adelante.

**Listo cuando** puedas elegir fechas, revisar qué torneos se encontraron y cuáles fallaron, e importar los válidos. Repetir un rango debe conservar los datos aceptados y evitar duplicados.

### 3. Publicar una demo gratuita de solo lectura · v1.3.0

La opción más directa es **Streamlit Community Cloud**, que permite publicar el dashboard de Python desde GitHub. La demo puede arrancar con un conjunto de datos revisado y mantener las importaciones y etiquetas en la instalación local. El almacenamiento del servidor no tiene persistencia garantizada. **GitHub Pages** es una alternativa si quieres practicar diseño web y construir una interfaz que lea datos preparados por Python. [Streamlit Community Cloud](https://docs.streamlit.io/deploy/streamlit-community-cloud) · [Persistencia de archivos](https://docs.streamlit.io/develop/concepts/connections/connecting-to-data) · [GitHub Pages](https://docs.github.com/en/pages/getting-started-with-github-pages/creating-a-github-pages-site)

**Listo cuando** otra persona pueda abrir el enlace, usar los filtros y entender de qué fecha son los datos y qué cobertura tienen.

### 4. Programar las actualizaciones · v1.4.0

Probar la extracción con una ejecución manual en GitHub Actions y, cuando sea fiable, programarla semanal o diariamente. Consultar varios días recientes permite recoger resultados publicados con retraso. En Streamlit se actualizaría el conjunto de datos publicado. En GitHub Pages, el mismo flujo generaría los datos y volvería a publicar el sitio. [Programación en GitHub Actions](https://docs.github.com/en/actions/reference/workflows-and-actions/events-that-trigger-workflows#schedule)

**Listo cuando** la demo se actualice sin que nadie tenga que abrirla, se vea el resultado de cada ejecución y se conserve la última versión válida si falla la fuente.

## Forma de trabajo y aprendizaje con IA

Crear un hito en GitHub por entrega, dividirlo en tareas pequeñas y trabajar cada cambio en una rama. Definir el problema y la comprobación antes de pedir a la IA que proponga opciones o implemente. Revisar los resultados con el piloto antes de integrar y etiquetar la entrega validada. Registrar en el diario una decisión, la aportación de la IA y cómo comprobaste el resultado.

## Ideas para más adelante

- Añadir un histórico por rotación de Standard para comparar periodos con contexto.
- Mostrar la procedencia y la cobertura de las listas con más detalle, para interpretar mejor las comparaciones entre torneos.
