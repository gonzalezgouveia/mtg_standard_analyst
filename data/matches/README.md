# Partidos suizos del piloto Standard

`standard_pilot_swiss_matches.csv` reúne los emparejamientos suizos de dos eventos de MTGO disputados el 20 y 21 de noviembre de 2026. Esta nota deja el procedimiento, las fuentes y los controles necesarios para que una persona o un futuro proceso de Python pueda auditar el archivo.

## Fuentes y alcance

MTGO (Magic: The Gathering Online, también llamado Magic Online) es el mismo servicio oficial. MyMTGO es un proyecto independiente que sirvió directamente los cruces suizos; su tracker recoge emparejamientos del cliente de MTGO. Para información sobre el proyecto y sus condiciones, véanse [privacidad de MyMTGO](https://mymtgo.com/privacy) y sus [eventos Standard](https://mymtgo.com/challenges/standard).

| Evento | MyMTGO, fuente de cruces | MTGO oficial, referencia del evento | CSV local de listas |
|---|---|---|---|
| Standard Challenge 32, 20/11/2026 | [MyMTGO](https://mymtgo.com/challenges/standard/12858925) | [MTGO](https://www.mtgo.com/decklist/standard-challenge-32-2026-11-2012858925) | [`data/standard_challenge_32_2026-11-20.csv`](../standard_challenge_32_2026-11-20.csv) |
| Standard Showcase Challenge, 21/11/2026 | [MyMTGO](https://mymtgo.com/challenges/standard/12858912) | [MTGO](https://www.mtgo.com/decklist/standard-showcase-challenge-2026-11-2112858912) | [`data/standard-showcase-challenge-2026-11-2112858912.csv`](../standard-showcase-challenge-2026-11-2112858912.csv) |

MTGO oficial se consultó para contrastar el cuadro eliminatorio (Top 8); **no se extrajeron de allí las filas suizas de este CSV**. Los CSV locales de listas son la fuente de `deck_id` y `archetype` de cada lado. Los arquetipos de MyMTGO no se usan. El cuadro eliminatorio no forma parte del CSV: los balances finales de las 64 listas locales se reconciliaron al sumar ese cuadro.

## Procedimiento de extracción y auditoría

Históricamente se guardó localmente el HTML público de cada evento para trabajar y contrastar los resultados: [`data/preview/mymtgo-12858925.html`](../preview/mymtgo-12858925.html) y [`data/preview/mymtgo-12858912.html`](../preview/mymtgo-12858912.html). En esas copias, un `<script data-page="app" type="application/json">` incluye datos de página. La estructura observada contiene `props.rounds`; cada elemento tiene etiquetas como `round` y `playoff` y una colección `rows`. Una fila puede incluir `loginId`, `playerName`, `score`, `bye` y `opponent.loginId`/`opponent.playerName`.

Esto describe el HTML inspeccionado, **no una API oficial ni un contrato estable**. Para una auditoría manual, abre el evento en MyMTGO, entra en **Event results** y elige Round 1, Round 2, etc. El **MTGO Bracket** sirve para cotejar el Top 8, que queda fuera de este archivo suizo.

La transformación reproducible es:

1. Leer el JSON embebido en el HTML y recorrer `props.rounds` y sus `rows`.
2. Incluir solo rondas con `playoff=false`; excluir byes y filas sin rival identificable.
3. Interpretar el marcador de cada lado y comprobar que el marcador reportado desde la fila del oponente está invertido. No asumir que el primer jugador de una fila tiene una orientación fija entre rondas.
4. Deduplicar por evento, ronda y pareja ordenada de IDs numéricos de MyMTGO. La clave ordenada identifica el cruce aunque aparezca desde ambos lados; preservar por separado la orientación elegida para player A/player B, el marcador correspondiente y el resultado del encuentro.
5. En cada evento por separado, cruzar `playerName` con el campo de jugador de la lista local sin distinguir mayúsculas. Copiar de esa lista `deck_id` y `archetype`; no inferirlos del sitio de cruces. Cuando no existe una lista publicada coincidente, dejar vacíos los campos de deck y arquetipo de ese lado. Si el CSV local no trae arquetipo, dejarlo vacío.
6. Cubrir todas las parejas suizas de todos los arquetipos, no solo Jund, y conservar una fila por cruce único.

El CSV preparado se guarda en SQLite al iniciar la aplicación, después de sincronizar los metadatos de torneos. La carpeta se procesa como entrada local; no hay descarga remota ni automatización de red. El importador vuelve a validar el snapshot completo, los resultados y marcadores, los cruces duplicados, los torneos/fechas y cada enlace opcional a una lista local. Si una parte falla, se rechaza el archivo completo. El detalle del esquema y las transacciones está en [el esquema SQLite](../../docs/database_schema.md#encuentros-suizos-extensión-posterior-al-mvp).

## Columnas del CSV

La cabecera actual es:

`tournament_id, tournament_date, phase, round, player_a_name, player_a_login_id, player_a_deck_id, player_a_archetype, player_b_name, player_b_login_id, player_b_deck_id, player_b_archetype, player_a_games_won, player_b_games_won, result, source_url, official_event_url`

- `tournament_id`, `tournament_date`, `phase` y `round` identifican evento, fecha, fase suiza y ronda.
- Para cada lado, `*_name` y `*_login_id` identifican al jugador en MyMTGO; `*_deck_id` y `*_archetype` proceden del CSV local de listas y quedan vacíos si no hubo vínculo.
- `player_a_games_won` y `player_b_games_won` son juegos ganados en el match, no el resultado del torneo ni el número de partidas ganadas por evento.
- `result` expresa el resultado del encuentro (`player_a_win`, `player_b_win` o `draw`); un empate requiere marcadores de juegos iguales. El marcador de juegos está en las dos columnas anteriores y no sustituye al resultado del encuentro.
- `source_url` apunta a MyMTGO, fuente de los cruces. `official_event_url` apunta a la página oficial de MTGO usada como referencia para el evento y el cuadro eliminatorio, no como origen de las filas suizas.

## Estado de importación y límites

El archivo local `standard_pilot_swiss_matches.csv` está importado en la base SQLite del propietario. El snapshot registra 122 cruces del Challenge del 20 de noviembre (6 rondas) y 513 del Showcase del 21 de noviembre (8 rondas): 635 encuentros. Se vinculan 64 listas publicadas únicas y 438 participaciones en encuentros desde esas listas (182 y 256 por evento). Los rivales sin lista local permanecen como participantes y sus encuentros no se excluyen. Con las etiquetas originales y solo esos dos eventos, Jund Sacrifice tiene 26 victorias, 10 derrotas, 36 resultados decisivos, 0 empates y un Win Rate de 72,2 %, desde cinco listas vinculadas. Es la comprobación de aceptación de ANA-004; cada resultado se cuenta por lista vinculada.

La importación conserva por encuentro el marcador de juegos y el resultado del match por separado. El dashboard agrega el Win Rate por arquetipo según los resultados de listas activas y sus filtros; empates quedan aparte del denominador. Un arquetipo sin victorias o derrotas en la selección muestra «Sin datos». Los cruces guardados no incluyen byes, abandonos, rondas eliminatorias ni encuentros que la fuente no publicase; por eso el conjunto no debe tratarse como el registro completo de cada participante. Los login IDs son identificadores de MyMTGO, no identidades globales entre torneos.

## Controles de cobertura del archivo

Los controles siguientes se calcularon sobre el CSV local actual. “Resultados desde lado de una lista local” cuenta registros de resultado asociados a un lado con lista local vinculada; aquí también se presenta como apariciones de jugador vinculadas.

| Evento | Rondas suizas | Cruces únicos | Listas locales vinculadas | Resultados desde lado local vinculado | Apariciones de jugador vinculadas |
|---|---:|---:|---:|---:|---:|
| Challenge, 20/11 | 6 | 122 | 32 | 182 | 182 |
| Showcase, 21/11 | 8 | 513 | 32 | 256 | 256 |
| **Total** | — | **635** | **64** | **438** | **438** |

Como control opcional de ejemplo, **Jund Sacrifice** suma 26 victorias y 10 derrotas en 5 listas locales vinculadas dentro de estos cruces. Es solo una comprobación de ese subconjunto, no un resumen del universo completo del evento. Las cifras de victorias y derrotas son resultados de match; no deben confundirse con los marcadores de juegos.

Ejemplo verificable: en ronda 1 del Showcase, `ultrasuperbob` venció 2–1 a `Cachorrowo`.
