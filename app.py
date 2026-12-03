from pathlib import Path
from datetime import date
from html import escape
import re

import pandas as pd
import plotly.express as px
import plotly.graph_objects as go
import streamlit as st

from src.data import (
    DataValidationError,
    add_display_archetype,
    deck_key,
    load_label_overrides,
    load_tournament_file,
    save_label_overrides,
)
from src.analytics import (
    MatchupResult,
    calculate_matchups,
    calculate_win_rate_by_archetype,
    calculate_win_rate_over_time,
)
from src.database import query_deck_cards, query_decks, query_match_results, sync_local_data

ROOT = Path(__file__).parent
LABELS_PATH = ROOT / "data" / "archetype_labels.json"
DATA_PATH = ROOT / "data"
DATABASE_PATH = DATA_PATH / "mtg_standard_analyst.sqlite3"

st.set_page_config(page_title="MTG Standard Metagame", layout="wide")
st.title("MTG Standard Metagame Analytics")
st.caption("Análisis local de listas publicadas guardadas en la carpeta de datos.")

if "database_initialized" not in st.session_state:
    _, startup_errors = sync_local_data(DATA_PATH, DATABASE_PATH)
    st.session_state.startup_errors = startup_errors
    st.session_state.database_initialized = True
if st.session_state.get("startup_errors"):
    with st.expander("Archivos de datos que no se pudieron cargar"):
        for error in st.session_state.startup_errors:
            st.warning(error)
if "label_overrides" not in st.session_state:
    try:
        st.session_state.label_overrides = load_label_overrides(LABELS_PATH)
    except DataValidationError as exc:
        st.session_state.label_overrides = {}
        st.error(str(exc))

with st.sidebar:
    st.caption("Los torneos se guardan en SQLite local. Al iniciar, se sincronizan los archivos de `data`.")
    st.header("Filtros del dashboard")
    period_label = st.selectbox(
        "Periodo del torneo",
        ["7 días", "15 días", "30 días", "2 meses naturales", "3 meses naturales"],
        index=2,
    )
    category_label = st.selectbox(
        "Tipo de torneo",
        ["Ambos", "Standard Challenge", "Standard Showcase Challenge"],
        index=0,
    )
    archetype_limit = st.selectbox(
        "Arquetipos por presencia",
        ["Todos", 5, 10],
        help="Se aplica a Evolución, Win Rate y Mapa de calor.",
    )
    st.header("Importar torneo")
    uploaded = st.file_uploader("Archivo CSV o JSON", type=["csv", "json"])
    if uploaded is not None and st.button("Importar archivo", type="primary"):
        try:
            incoming = load_tournament_file(uploaded)
            if incoming["tournament_id"].nunique() != 1:
                raise DataValidationError(
                    "Desde el panel lateral importa un torneo por archivo. "
                    "Para cargar varios, guarda sus archivos en data."
                )
            filename = Path(uploaded.name).name
            if filename.lower() == "archetype_labels.json":
                raise DataValidationError("Ese nombre está reservado para las etiquetas manuales.")
            destination = DATA_PATH / filename
            old_content = destination.read_bytes() if destination.exists() else None
            destination.write_bytes(uploaded.getvalue())
            _, errors = sync_local_data(DATA_PATH, DATABASE_PATH)
            upload_errors = [error for error in errors if filename in error]
            if upload_errors:
                if old_content is None:
                    destination.unlink(missing_ok=True)
                else:
                    destination.write_bytes(old_content)
                sync_local_data(DATA_PATH, DATABASE_PATH)
                raise DataValidationError(" ".join(upload_errors))
            st.session_state.startup_errors = errors
            st.session_state.imported_deck_count = len(incoming)
            st.rerun()
        except DataValidationError as exc:
            st.error(str(exc))
        except OSError as exc:
            st.error(f"No se pudo guardar o importar el archivo: {exc}")

    imported_count = st.session_state.pop("imported_deck_count", None)
    if imported_count is not None:
        processed = "1 lista procesada" if imported_count == 1 else f"{imported_count} listas procesadas"
        st.success(f"Archivo guardado e importado. {processed}.")

data = query_decks(DATABASE_PATH)
if data.empty:
    st.info(
        "No se encontraron torneos válidos en la carpeta `data`. Guarda allí un CSV o JSON "
        "con las listas publicadas, o impórtalo desde el panel lateral. No se consultan datos de MTGO automáticamente."
    )
    with st.expander("Formato de importación"):
        st.code(
            "tournament_id,tournament_date,tournament_type,deck_id,player,placement,archetype,decklist,source_url\n"
            "<id>,YYYY-MM-DD,<tipo>,<id-mazo>,<jugador>,<posición>,<arquetipo>,<lista>,<url>",
            language="csv",
        )
    st.stop()

overrides = st.session_state.label_overrides
today = date.today()
if period_label.endswith("días"):
    days = int(period_label.split()[0])
    start_date = today - pd.Timedelta(days=days - 1)
else:
    months = int(period_label.split()[0])
    first_month = today.replace(day=1)
    start_date = (pd.Timestamp(first_month) - pd.DateOffset(months=months - 1)).date()

data["_tournament_date"] = pd.to_datetime(data["tournament_date"], errors="coerce").dt.date
filtered_data = data[data["_tournament_date"].between(start_date, today)].copy()
if category_label != "Ambos":
    filtered_data = filtered_data[filtered_data["tournament_category"] == category_label]
filtered_data = filtered_data.drop(columns="_tournament_date")
view = add_display_archetype(filtered_data, overrides)
all_view = add_display_archetype(data.drop(columns="_tournament_date"), overrides)
visible_archetypes: set[str] | None = None
if archetype_limit != "Todos":
    ranking = (
        view.groupby("archetype_display", as_index=False)
        .size()
        .sort_values(["size", "archetype_display"], ascending=[False, True])
    )
    visible_archetypes = set(ranking.head(archetype_limit)["archetype_display"])
loaded_keys = {deck_key(row) for _, row in all_view.iterrows()}
orphaned_labels = set(overrides) - loaded_keys
if orphaned_labels:
    st.info(
        f"Se conservaron {len(orphaned_labels)} etiquetas manuales de listas que ya no están "
        "en los datos actuales; revísalas si actualizaste un torneo."
    )

st.caption(
    f"Periodo: {start_date:%Y-%m-%d} a {today:%Y-%m-%d} · Tipo: {category_label}. "
    f"Cobertura: {len(view)} mazos publicados en {view['tournament_id'].nunique()} torneo(s); "
    "no representa necesariamente a todos los participantes."
)
if not filtered_data.empty and "imported_at" in filtered_data.columns:
    latest_import = pd.to_datetime(
        filtered_data["imported_at"], utc=True, errors="coerce"
    ).max()
    if pd.notna(latest_import):
        local_import_time = latest_import.to_pydatetime().astimezone()
        st.caption(
            "Última importación aceptada de los torneos seleccionados: "
            f"{local_import_time:%d/%m/%Y %H:%M} (hora local)."
        )
elif not filtered_data.empty:
    st.caption(
        "La fecha de última importación no está disponible en la consulta actual. "
        "Reinicia Streamlit para cargar la versión actualizada."
    )
if view.empty:
    st.info("No hay listas para el periodo y el tipo de torneo seleccionados.")
selected_tournament_ids = sorted(view["tournament_id"].unique().tolist())
all_match_rows = query_match_results(DATABASE_PATH)
match_rows = all_match_rows[all_match_rows["tournament_id"].isin(selected_tournament_ids)]
presence_tab, evolution_tab, win_rate_tab, heatmap_tab = st.tabs(
    ["Presencia", "Evolución", "Win Rate", "Mapa de calor"]
)

with presence_tab:
    st.subheader("Presencia")
    if view.empty:
        st.info("No hay listas para mostrar con estos filtros.")
    else:
        view["_placement"] = view["placement"].map(
            lambda value: int(value)
            if re.fullmatch(r"\s*\d+\s*", str(value or ""))
            else None
        )
        counts = view.groupby("archetype_display", dropna=False).agg(
            Listas=("deck_id", "size"),
            **{
                "Puestos comparables": ("_placement", "count"),
                "Listas en Top 8": (
                    "_placement",
                    lambda placements: int(placements.between(1, 8).sum()),
                ),
            },
        ).reset_index()
        denominator = len(view)
        counts["Meta Share"] = counts["Listas"] / denominator * 100
        counts["% de sus listas en Top 8"] = counts.apply(
            lambda row: row["Listas en Top 8"] / row["Puestos comparables"] * 100
            if row["Puestos comparables"]
            else None,
            axis=1,
        )
        counts["Listas en Top 8"] = counts.apply(
            lambda row: f"{row['Listas en Top 8']} de {row['Puestos comparables']}"
            if row["Puestos comparables"]
            else "Sin datos",
            axis=1,
        )
        match_counts, tournaments_with_matches = calculate_win_rate_by_archetype(
            match_rows, view
        )
        counts = counts.merge(match_counts, on="archetype_display", how="left")
        for column in ("Victorias", "Derrotas", "Empates", "Resultados decisivos"):
            counts[column] = counts[column].fillna(0).astype(int)
        counts["Win rate"] = counts.apply(
            lambda row: (
                f"{row['Victorias'] / row['Resultados decisivos'] * 100:.1f}%".replace(".", ",")
                if row["Resultados decisivos"]
                else "Sin datos"
            ),
            axis=1,
        )
        counts = counts.sort_values(
            ["Meta Share", "archetype_display"], ascending=[False, True], kind="stable"
        )
        display_counts = counts.rename(columns={"archetype_display": "Arquetipo"})[
            [
                "Arquetipo", "Meta Share", "Listas en Top 8", "% de sus listas en Top 8",
                "Win rate", "Victorias", "Derrotas", "Empates",
            ]
        ]
        selection = st.dataframe(
            display_counts,
            use_container_width=True,
            hide_index=True,
            on_select="rerun",
            selection_mode="single-row",
            column_config={
                "Meta Share": st.column_config.NumberColumn(format="%.1f%%"),
                "% de sus listas en Top 8": st.column_config.NumberColumn(format="%.1f%%"),
                "Listas en Top 8": st.column_config.TextColumn(),
                "Win rate": st.column_config.TextColumn(),
            },
        )
        selected_tournaments = set(selected_tournament_ids)
        missing_tournaments = selected_tournaments - tournaments_with_matches
        missing_event_types = (
            filtered_data[filtered_data["tournament_id"].isin(missing_tournaments)]
            .drop_duplicates("tournament_id")["tournament_type"]
            .value_counts()
        )
        missing_summary = ", ".join(
            f"{event_type} ({count})" for event_type, count in missing_event_types.items()
        )
        st.caption(
            f"**Cobertura del win rate:** hay resultados suizos utilizables en "
            f"**{len(tournaments_with_matches)} de los {len(selected_tournaments)} torneos seleccionados**."
            + (f" Sin resultados utilizables: {missing_summary}." if missing_summary else "")
        )
        st.caption(
            f"Meta Share usa {denominator} listas publicadas filtradas. Top 8 cuenta puestos finales explícitos del 1 al 8; "
            "su denominador incluye solo listas con un puesto entero comparable. Las demás se excluyen."
        )

        selected_rows = selection.selection.rows if selection and selection.selection else []
        if selected_rows:
            selected_archetype = display_counts.iloc[selected_rows[0]]["Arquetipo"]
            st.subheader(f"{selected_archetype} · listas con cartas")
            selected_metrics = counts[counts["archetype_display"] == selected_archetype].iloc[0]
            excluded = int(selected_metrics["Listas"] - selected_metrics["Puestos comparables"])
            if excluded:
                st.caption(
                    f"{excluded} de {int(selected_metrics['Listas'])} listas de este arquetipo "
                    "quedan fuera del cálculo de Top 8 por puesto faltante o no comparable."
                )
            candidates = view[view["archetype_display"] == selected_archetype].copy()
            candidates = candidates[candidates["_placement"].notna()].sort_values(
                ["_placement", "tournament_date", "tournament_id", "deck_id", "player"],
                ascending=[True, False, True, True, True], kind="stable",
            )
            featured = None
            for _, candidate in candidates.iterrows():
                cards = query_deck_cards(
                    DATABASE_PATH, candidate["tournament_id"], candidate["deck_id"]
                )
                if not cards.empty:
                    featured = candidate
                    break
            if featured is None:
                st.info("No hay una lista con cartas estructuradas y puesto numérico comparable para este arquetipo en los filtros activos.")
            else:
                player_detail = f" · {featured['player']}" if featured["player"] else ""
                st.caption(
                    f"Puesto {int(featured['_placement'])} · {featured['tournament_date']} · "
                    f"{featured['tournament_type']} · {featured['tournament_id']}{player_detail}"
                )
                cards = query_deck_cards(
                    DATABASE_PATH, featured["tournament_id"], featured["deck_id"]
                )
                for zone, label in (("mainboard", "Mazo principal"), ("sideboard", "Banquillo")):
                    st.markdown(f"**{label}**")
                    zone_cards = cards[cards["zone"] == zone][["quantity", "card_name"]].rename(
                        columns={"quantity": "Cantidad", "card_name": "Carta"}
                    )
                    if zone_cards.empty:
                        st.caption("Sin cartas registradas.")
                    else:
                        st.dataframe(zone_cards, use_container_width=True, hide_index=True)

    with st.expander("Etiquetado manual"):
        st.caption("Las etiquetas se guardan localmente en data/archetype_labels.json.")
        unlabeled = all_view[all_view.archetype_display == "Sin etiquetar"]
        if unlabeled.empty:
            st.write("Todos los mazos tienen una etiqueta de arquetipo.")
        else:
            with st.form("label_form"):
                options = {
                    deck_key(row): f"{row.tournament_id} · {row.deck_id}"
                    for _, row in unlabeled.iterrows()
                }
                key = st.selectbox("Mazo", options=list(options), format_func=lambda item: options[item])
                label = st.text_input("Etiqueta de arquetipo")
                submitted = st.form_submit_button("Guardar etiqueta")
            if submitted:
                if label.strip():
                    overrides[key] = label.strip()
                    save_label_overrides(LABELS_PATH, overrides)
                    st.session_state.label_overrides = overrides
                    st.success("Etiqueta guardada.")
                    st.rerun()
                else:
                    st.warning("Escribe una etiqueta antes de guardarla.")

with evolution_tab:
    st.subheader("Evolución por fecha")
    if view.empty:
        st.info("No hay listas para mostrar en la evolución del periodo seleccionado.")
    else:
        evolution = (
            view.groupby(["tournament_date", "archetype_display"], as_index=False)
            .size()
            .rename(
                columns={
                    "tournament_date": "Fecha",
                    "archetype_display": "Arquetipo",
                    "size": "Listas",
                }
            )
        )
        denominators = view.groupby("tournament_date").size()
        evolution["Denominador"] = evolution["Fecha"].map(denominators)
        evolution["Presencia (%)"] = evolution["Listas"] / evolution["Denominador"] * 100
        if visible_archetypes is not None:
            evolution = evolution[evolution["Arquetipo"].isin(visible_archetypes)].copy()
        evolution["Fecha"] = pd.to_datetime(evolution["Fecha"])
        evolution = evolution.sort_values(["Fecha", "Arquetipo"])
        evolution_chart = px.line(
            evolution,
            x="Fecha",
            y="Presencia (%)",
            color="Arquetipo",
            markers=True,
            custom_data=["Listas", "Denominador"],
            labels={"Fecha": "Fecha del torneo", "Presencia (%)": "Presencia (%)"},
        )
        evolution_chart.update_traces(
            hovertemplate=(
                "%{fullData.name}<br>Fecha: %{x|%Y-%m-%d}<br>Presencia: %{y:.1f}%"
                "<br>Listas: %{customdata[0]} de %{customdata[1]}<extra></extra>"
            )
        )
        st.plotly_chart(evolution_chart, use_container_width=True)
        st.dataframe(
            evolution.assign(Fecha=evolution["Fecha"].dt.strftime("%Y-%m-%d")),
            use_container_width=True,
            hide_index=True,
            column_config={"Presencia (%)": st.column_config.NumberColumn(format="%.1f%%")},
        )

def render_matchups(
    matches: pd.DataFrame, decks: pd.DataFrame, visible_archetypes: set[str] | None
) -> None:
    st.subheader("Enfrentamientos")
    st.caption("El Win Rate de cada celda corresponde al arquetipo de la columna contra el de la fila. El rango de fechas se aplica solo a esta matriz.")
    if matches.empty:
        st.info("No hay encuentros suizos registrados.")
        return

    match_dates = pd.to_datetime(matches["tournament_date"]).dt.date
    bounds = (match_dates.min(), match_dates.max())
    selected_range = st.date_input(
        "Rango de fechas de los torneos",
        value=bounds,
        min_value=bounds[0],
        max_value=bounds[1],
        format="DD/MM/YYYY",
        key="matchup_date_range",
    )
    if len(selected_range) != 2:
        st.info("Selecciona la fecha de inicio y la de fin.")
        return

    selected = matches[match_dates.between(*selected_range)]
    results, covered = calculate_matchups(selected, decks)
    st.caption(
        f"**Cobertura:** {covered} de {len(selected)} cruces suizos del rango "
        "tienen ambos arquetipos identificados."
    )
    if not results:
        st.info("No hay cruces con ambos arquetipos identificados en este rango.")
        return

    if visible_archetypes is not None:
        results = {
            (opponent, archetype): result
            for (opponent, archetype), result in results.items()
            if opponent in visible_archetypes and archetype in visible_archetypes
        }
        if not results:
            st.info("No hay cruces entre los arquetipos seleccionados en este rango.")
            return

    archetypes = sorted({opponent for opponent, _ in results})
    empty = MatchupResult()
    rates, missing, rate_labels, missing_labels, details = [], [], [], [], []
    for opponent in archetypes:
        rate_row, missing_row, rate_label_row, missing_label_row, detail_row = [], [], [], [], []
        for archetype in archetypes:
            result = results.get((opponent, archetype), empty)
            rate = result.win_rate
            rate_row.append(rate)
            missing_row.append(1 if rate is None else None)
            rate_label = f"{rate:.1f} %".replace(".", ",") if rate is not None else "Sin datos"
            rate_label_row.append(f"{rate_label}<br>n={result.decisive}" if rate is not None else "")
            missing_label_row.append(rate_label if rate is None else "")
            if opponent == archetype:
                # Each decisive mirror match has a winner and a loser of the same archetype.
                breakdown = f"Cruces con una victoria y una derrota del mismo arquetipo: {result.decisive}"
            else:
                breakdown = f"Victorias: {result.wins}<br>Derrotas: {result.losses}"
            detail_row.append(
                f"<b>{escape(archetype)}</b> contra {escape(opponent)}<br>"
                f"Win Rate: {rate_label}<br>Cruces decisivos: {result.decisive}<br>"
                f"{breakdown}<br>Empates: {result.draws}"
            )
        rates.append(rate_row)
        missing.append(missing_row)
        rate_labels.append(rate_label_row)
        missing_labels.append(missing_label_row)
        details.append(detail_row)

    heatmap = dict(
        x=archetypes, y=archetypes, texttemplate="%{text}",
        customdata=details, hovertemplate="%{customdata}<extra></extra>",
        hoverongaps=False, xgap=1, ygap=1,
    )
    chart = go.Figure()
    chart.add_trace(go.Heatmap(
        z=missing, text=missing_labels, colorscale=["#d9dee4", "#d9dee4"], showscale=False,
        textfont={"color": "#182230"}, **heatmap,
    ))
    chart.add_trace(go.Heatmap(
        z=rates, text=rate_labels, zmin=0, zmax=100,
        colorscale=["#eb9283", "#f7f3df", "#75b5d9"],
        textfont={"color": "#182230"}, colorbar={"title": "Win Rate", "ticksuffix": "%"},
        **heatmap,
    ))
    chart.update_xaxes(title="Arquetipo", type="category", tickangle=-45, automargin=True)
    chart.update_yaxes(
        title="Rival", type="category", autorange="reversed", scaleanchor="x", automargin=True,
    )
    chart.update_layout(height=max(450, min(1000, 40 * len(archetypes) + 180)))
    st.plotly_chart(chart, use_container_width=True, key="matchup_heatmap")


with win_rate_tab:
    st.subheader("Win Rate por fecha")
    if view.empty:
        st.info("No hay listas para mostrar con estos filtros.")
    else:
        win_rate_evolution = calculate_win_rate_over_time(match_rows, view).rename(
            columns={"tournament_date": "Fecha", "archetype_display": "Arquetipo"}
        )
        if visible_archetypes is not None:
            win_rate_evolution = win_rate_evolution[
                win_rate_evolution["Arquetipo"].isin(visible_archetypes)
            ]
        st.caption(
            "Resultados suizos de listas vinculadas. El Win Rate divide las victorias "
            "entre la suma de victorias y derrotas. Los empates quedan fuera del cálculo."
        )
        if win_rate_evolution["Win Rate"].notna().any():
            win_rate_chart = px.line(
                win_rate_evolution.assign(Fecha=pd.to_datetime(win_rate_evolution["Fecha"])),
                x="Fecha",
                y="Win Rate",
                color="Arquetipo",
                markers=True,
                custom_data=["Victorias", "Derrotas"],
                labels={"Fecha": "Fecha del torneo", "Win Rate": "Win Rate (%)"},
            )
            win_rate_chart.update_yaxes(range=[0, 100], ticksuffix="%")
            win_rate_chart.update_traces(
                connectgaps=False,
                hovertemplate=(
                    "%{fullData.name}<br>Fecha: %{x|%Y-%m-%d}<br>Win Rate: %{y:.1f}%"
                    "<br>Victorias: %{customdata[0]}<br>Derrotas: %{customdata[1]}<extra></extra>"
                ),
            )
            st.plotly_chart(win_rate_chart, use_container_width=True)
        else:
            st.info("No hay resultados suizos decisivos con estos filtros.")
        st.dataframe(
            win_rate_evolution.assign(
                **{"Win Rate": win_rate_evolution["Win Rate"].map(
                    lambda value: f"{value:.1f} %".replace(".", ",") if pd.notna(value) else "Sin datos"
                )}
            ),
            use_container_width=True,
            hide_index=True,
        )
with heatmap_tab:
    render_matchups(all_match_rows, all_view, visible_archetypes)
