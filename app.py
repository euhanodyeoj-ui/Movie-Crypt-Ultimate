
from pathlib import Path
import html
import random
import re

import pandas as pd
import streamlit as st

st.set_page_config(
    page_title="Movie Crypt Ultimate",
    page_icon="📼",
    layout="wide",
    initial_sidebar_state="collapsed",
)

DATA_PATH = Path(__file__).with_name("movie_library.csv")
TMDB_IMG_BASE = "https://image.tmdb.org/t/p/w500"


def clean_text(value, default=""):
    if value is None:
        return default
    text = str(value).strip()
    if text.lower() in {"nan", "none", "<na>"}:
        return default
    return text


def esc(value):
    return html.escape(clean_text(value))


def poster_url(row):
    direct = clean_text(row.get("Cover URL", ""))
    if direct.startswith("http"):
        return direct.replace("/w342/", "/w500/")

    formula = clean_text(row.get("Cover Image", ""))
    match = re.search(r'https?://[^"\)]+', formula)
    if match:
        return match.group(0).replace("/w342/", "/w500/")

    path = clean_text(row.get("Poster Path", ""))
    if path.startswith("/"):
        return f"{TMDB_IMG_BASE}{path}"
    return ""


@st.cache_data(show_spinner=False)
def load_data():
    df = pd.read_csv(DATA_PATH, keep_default_na=False)
    for col in df.columns:
        if df[col].dtype == object:
            df[col] = df[col].astype(str).fillna("")

    for col in ["Year", "Runtime (min)"]:
        if col in df.columns:
            df[col] = pd.to_numeric(df[col], errors="coerce")
    for col in ["TMDB Rating", "My Rating (1-5)"]:
        if col in df.columns:
            df[col] = pd.to_numeric(df[col], errors="coerce")

    df["Poster Display URL"] = df.apply(poster_url, axis=1)
    if "Title" in df.columns:
        df = df[df["Title"].astype(str).str.strip() != ""].copy()
    return df


df = load_data()

st.markdown(
    """
<style>
[data-testid="stAppViewContainer"] {
    background:
      radial-gradient(circle at 16% 7%, rgba(151, 20, 28, .44), transparent 28%),
      radial-gradient(circle at 84% 4%, rgba(244, 184, 66, .14), transparent 26%),
      radial-gradient(circle at 40% 108%, rgba(88, 0, 20, .45), transparent 32%),
      linear-gradient(180deg, #050405 0%, #13090b 48%, #050405 100%);
    color: #f8ead0;
}
.block-container { padding-top: 1rem; max-width: 1180px; }
[data-testid="stSidebar"] { background: #12080a; }
.crypt-title {
    font-size: clamp(2.1rem, 8.5vw, 5.4rem);
    line-height: .84;
    font-weight: 950;
    letter-spacing: .04em;
    color: #f7d37e;
    text-shadow: 0 0 14px rgba(151,20,28,.95), 4px 4px 0 #25080b, 0 0 34px rgba(247,211,126,.25);
    text-transform: uppercase;
    margin-bottom: .1rem;
}
.subtitle { color: #cdbd9f; margin-bottom: .8rem; }
.neon-strip {
    border-top: 1px solid rgba(247,211,126,.35);
    border-bottom: 1px solid rgba(151,20,28,.65);
    background: linear-gradient(90deg, rgba(151,20,28,.20), rgba(247,211,126,.10), rgba(151,20,28,.20));
    padding: 8px 12px;
    border-radius: 999px;
    color: #f7d37e;
    font-size: .82rem;
    letter-spacing: .08em;
    text-transform: uppercase;
    margin: 8px 0 14px 0;
}
.stat-card, .panel-card {
    background: linear-gradient(135deg, rgba(59,30,23,.92), rgba(16,8,8,.96));
    border: 1px solid rgba(247,211,126,.28);
    border-radius: 16px;
    padding: 12px 14px;
    box-shadow: 0 10px 26px rgba(0,0,0,.42);
}
.stat-number { font-size: 1.55rem; color: #f7d37e; font-weight: 900; }
.stat-label { color:#cdbd9f; font-size:.78rem; text-transform: uppercase; letter-spacing:.08em; }
.movie-card, .grid-card, .picker-card, .vhs-case {
    background: linear-gradient(145deg, rgba(36,22,22,.98), rgba(10,7,7,.98));
    border: 1px solid rgba(247,211,126,.24);
    box-shadow: inset 0 -8px 0 rgba(69,35,24,.45), 0 12px 28px rgba(0,0,0,.5);
}
.movie-card {
    border-left: 10px solid rgba(151,20,28,.72);
    border-radius: 18px;
    padding: 12px;
    margin-bottom: 14px;
}
.grid-card { border-radius: 16px; padding: 9px; margin-bottom: 14px; min-height: 100%; }
.movie-title { font-size: 1.05rem; font-weight: 900; color:#fff2c7; line-height:1.1; margin-bottom: 3px; }
.big-title { font-size: clamp(1.4rem, 6vw, 2.4rem); font-weight: 950; color:#fff2c7; line-height:1.0; }
.meta { color:#d1c0a1; font-size:.85rem; margin-bottom: 4px; }
.genre { color:#f2b74a; font-size:.82rem; margin: 6px 0; }
.overview { color:#ddcfb8; font-size:.82rem; line-height:1.35; }
.badge { display:inline-block; padding:3px 8px; border-radius:999px; background:rgba(151,20,28,.75); color:#ffe6b0; font-size:.75rem; margin: 4px 4px 4px 0; }
.badge.gold { background:rgba(247,183,74,.22); color:#f7d37e; border: 1px solid rgba(247,211,126,.25); }
.grid-title { font-size: .86rem; font-weight: 900; color:#fff2c7; line-height:1.12; margin-top: 7px; }
.grid-meta { color:#d1c0a1; font-size:.74rem; line-height:1.2; margin-top: 3px; }
.grid-genre { color:#f2b74a; font-size:.72rem; line-height:1.2; margin-top: 4px; }
.no-poster {
    aspect-ratio: 2 / 3;
    width: 100%;
    border-radius: 12px;
    background: repeating-linear-gradient(45deg, #0b0808, #0b0808 10px, #140b0d 10px, #140b0d 20px);
    border: 1px solid rgba(255,255,255,.12);
    display:flex;
    align-items:center;
    justify-content:center;
    text-align:center;
    color:#9e9078;
    font-weight:900;
}
.vhs-shelf {
    background: linear-gradient(180deg, rgba(73,36,21,.85), rgba(28,13,8,.98));
    border: 1px solid rgba(247,211,126,.20);
    border-radius: 18px;
    padding: 12px;
    margin-bottom: 18px;
    box-shadow: inset 0 -12px 0 rgba(0,0,0,.35), 0 16px 30px rgba(0,0,0,.42);
}
.shelf-label { color:#f7d37e; font-weight:900; letter-spacing:.07em; text-transform:uppercase; margin-bottom: 8px; }
.vhs-case {
    border-radius: 12px;
    padding: 8px;
    min-height: 100%;
    border-left: 8px solid rgba(151,20,28,.78);
}
.vhs-spine-title { color:#fff2c7; font-weight:900; font-size:.82rem; line-height:1.05; margin-top:6px; }
.vhs-spine-meta { color:#cdbd9f; font-size:.7rem; }
.picker-card { border-radius: 22px; padding: 16px; }
.warning { color:#f7d37e; background:rgba(151,20,28,.22); border:1px solid rgba(247,211,126,.20); padding:10px 12px; border-radius:14px; }
img { border-radius: 12px; }
.stButton button { border-radius: 999px; font-weight: 900; }
@media (max-width: 640px) {
    .block-container { padding-left: .65rem; padding-right: .65rem; }
    .movie-card { padding: 9px; margin-bottom: 12px; border-radius: 14px; }
    .movie-title { font-size: .96rem; }
    .overview.hide-mobile { display: none; }
    .neon-strip { font-size:.70rem; }
}
</style>
""",
    unsafe_allow_html=True,
)


def genre_values_from(dataframe):
    return sorted({g.strip() for cell in dataframe.get("Genre", pd.Series(dtype=str)).astype(str) for g in cell.split(",") if g.strip()})


def movie_fields(row):
    title = clean_text(row.get("Title", "Untitled"), "Untitled")
    year = row.get("Year", "")
    year_txt = "" if pd.isna(year) else str(int(year))
    runtime = row.get("Runtime (min)", "")
    runtime_txt = "" if pd.isna(runtime) else f"{int(runtime)} min"
    rating = row.get("TMDB Rating", "")
    rating_txt = "" if pd.isna(rating) else f"⭐ {float(rating):.1f}"
    fmt = clean_text(row.get("Format", ""))
    watched_txt = clean_text(row.get("Watched?", ""), "Unwatched")
    genre = clean_text(row.get("Genre", ""))
    overview = clean_text(row.get("Overview", ""))
    source = clean_text(row.get("TMDB Source URL", ""))
    url = clean_text(row.get("Poster Display URL", ""))
    return title, year_txt, runtime_txt, rating_txt, fmt, watched_txt, genre, overview, source, url


def apply_filters(dataframe, search, watched, selected_genres, genre_match_mode, selected_format, sort_by, ascending):
    filtered = dataframe.copy()
    if search:
        s = search.lower().strip()
        searchable_cols = [c for c in ["Title", "Original Entry", "Genre", "Notes", "Overview"] if c in filtered.columns]
        haystack = filtered[searchable_cols].astype(str).agg(" ".join, axis=1).str.lower()
        filtered = filtered[haystack.str.contains(s, regex=False, na=False)]

    if watched != "All" and "Watched?" in filtered.columns:
        filtered = filtered[filtered["Watched?"].astype(str) == watched]

    if selected_genres and "Genre" in filtered.columns:
        selected = set(selected_genres)
        def genre_matches(cell):
            movie_genres = {g.strip() for g in str(cell).split(",") if g.strip()}
            if genre_match_mode == "All selected":
                return selected.issubset(movie_genres)
            return bool(movie_genres & selected)
        filtered = filtered[filtered["Genre"].apply(genre_matches)]

    if selected_format != "All" and "Format" in filtered.columns:
        filtered = filtered[filtered["Format"].astype(str) == selected_format]

    if sort_by in filtered.columns:
        filtered = filtered.sort_values(sort_by, ascending=ascending, na_position="last")
    return filtered


def render_stats(filtered):
    m1, m2, m3, m4 = st.columns(4)
    with m1:
        st.markdown(f'<div class="stat-card"><div class="stat-number">{len(filtered)}</div><div class="stat-label">Showing</div></div>', unsafe_allow_html=True)
    with m2:
        st.markdown(f'<div class="stat-card"><div class="stat-number">{len(df)}</div><div class="stat-label">Total Movies</div></div>', unsafe_allow_html=True)
    with m3:
        watched_count = int((df.get("Watched?", pd.Series(dtype=str)).astype(str).str.lower() == "watched").sum()) if "Watched?" in df else 0
        st.markdown(f'<div class="stat-card"><div class="stat-number">{watched_count}</div><div class="stat-label">Watched</div></div>', unsafe_allow_html=True)
    with m4:
        avg = df["TMDB Rating"].dropna().mean() if "TMDB Rating" in df.columns else None
        avg_text = "—" if avg is None or pd.isna(avg) else f"{avg:.1f}"
        st.markdown(f'<div class="stat-card"><div class="stat-number">{avg_text}</div><div class="stat-label">Avg TMDB</div></div>', unsafe_allow_html=True)


def render_list(filtered, show_overviews=True):
    for _, row in filtered.iterrows():
        title, year_txt, runtime_txt, rating_txt, fmt, watched_txt, genre, overview, source, url = movie_fields(row)
        with st.container():
            st.markdown('<div class="movie-card">', unsafe_allow_html=True)
            img_col, info_col = st.columns([0.85, 1.35], vertical_alignment="top")
            with img_col:
                if url.startswith("http"):
                    st.image(url, use_container_width=True)
                else:
                    st.markdown('<div class="no-poster">NO POSTER<br>FOUND</div>', unsafe_allow_html=True)
            with info_col:
                st.markdown(f'<div class="movie-title">{esc(title)}</div>', unsafe_allow_html=True)
                pieces = [x for x in [year_txt, runtime_txt, rating_txt] if x]
                st.markdown(f'<div class="meta">{" • ".join(pieces)}</div>', unsafe_allow_html=True)
                if fmt:
                    st.markdown(f'<span class="badge gold">{esc(fmt)}</span>', unsafe_allow_html=True)
                if genre:
                    st.markdown(f'<div class="genre">{esc(genre)}</div>', unsafe_allow_html=True)
                if show_overviews and overview:
                    short = overview[:300] + ("…" if len(overview) > 300 else "")
                    st.markdown(f'<div class="overview hide-mobile">{esc(short)}</div>', unsafe_allow_html=True)
                st.markdown(f'<span class="badge">{esc(watched_txt)}</span>', unsafe_allow_html=True)
                if source.startswith("http"):
                    st.link_button("Open on TMDB", source)
            st.markdown('</div>', unsafe_allow_html=True)


def render_grid(filtered, grid_columns=3):
    rows = list(filtered.iterrows())
    for start_idx in range(0, len(rows), grid_columns):
        cols = st.columns(grid_columns, gap="small")
        for col, (_, row) in zip(cols, rows[start_idx:start_idx + grid_columns]):
            title, year_txt, runtime_txt, rating_txt, fmt, watched_txt, genre, overview, source, url = movie_fields(row)
            with col:
                st.markdown('<div class="grid-card">', unsafe_allow_html=True)
                if url.startswith("http"):
                    st.image(url, use_container_width=True)
                else:
                    st.markdown('<div class="no-poster">NO POSTER<br>FOUND</div>', unsafe_allow_html=True)
                st.markdown(f'<div class="grid-title">{esc(title)}</div>', unsafe_allow_html=True)
                meta = " • ".join([x for x in [year_txt, rating_txt] if x])
                if meta:
                    st.markdown(f'<div class="grid-meta">{esc(meta)}</div>', unsafe_allow_html=True)
                if runtime_txt or fmt:
                    st.markdown(f'<div class="grid-meta">{esc(runtime_txt)} {esc(fmt)}</div>', unsafe_allow_html=True)
                if genre:
                    short_genre = genre[:44] + ("…" if len(genre) > 44 else "")
                    st.markdown(f'<div class="grid-genre">{esc(short_genre)}</div>', unsafe_allow_html=True)
                st.markdown(f'<span class="badge">{esc(watched_txt)}</span>', unsafe_allow_html=True)
                if source.startswith("http"):
                    st.link_button("TMDB", source, use_container_width=True)
                st.markdown('</div>', unsafe_allow_html=True)


def render_shelves(filtered, shelf_by="Genre", shelf_columns=4):
    if len(filtered) == 0:
        st.markdown('<div class="warning">No movies match the current filters.</div>', unsafe_allow_html=True)
        return
    if shelf_by == "Decade" and "Year" in filtered.columns:
        temp = filtered.copy()
        temp["Shelf Group"] = temp["Year"].apply(lambda y: f"{int(y)//10*10}s" if not pd.isna(y) else "Unknown")
    elif shelf_by == "Format" and "Format" in filtered.columns:
        temp = filtered.copy()
        temp["Shelf Group"] = temp["Format"].replace("", "Unknown")
    else:
        temp = filtered.copy()
        temp["Shelf Group"] = temp["Genre"].apply(lambda x: clean_text(str(x).split(",")[0], "Unknown")) if "Genre" in temp.columns else "All Movies"

    for group in sorted(temp["Shelf Group"].unique()):
        shelf = temp[temp["Shelf Group"] == group]
        st.markdown('<div class="vhs-shelf">', unsafe_allow_html=True)
        st.markdown(f'<div class="shelf-label">{esc(group)} shelf · {len(shelf)} movies</div>', unsafe_allow_html=True)
        rows = list(shelf.head(24).iterrows())
        for start_idx in range(0, len(rows), shelf_columns):
            cols = st.columns(shelf_columns, gap="small")
            for col, (_, row) in zip(cols, rows[start_idx:start_idx + shelf_columns]):
                title, year_txt, runtime_txt, rating_txt, fmt, watched_txt, genre, overview, source, url = movie_fields(row)
                with col:
                    st.markdown('<div class="vhs-case">', unsafe_allow_html=True)
                    if url.startswith("http"):
                        st.image(url, use_container_width=True)
                    else:
                        st.markdown('<div class="no-poster">NO POSTER<br>FOUND</div>', unsafe_allow_html=True)
                    st.markdown(f'<div class="vhs-spine-title">{esc(title)}</div>', unsafe_allow_html=True)
                    st.markdown(f'<div class="vhs-spine-meta">{esc(year_txt)} {esc(rating_txt)}</div>', unsafe_allow_html=True)
                    st.markdown('</div>', unsafe_allow_html=True)
        if len(shelf) > 24:
            st.caption(f"Showing first 24 from this shelf. Use filters/search to narrow it down.")
        st.markdown('</div>', unsafe_allow_html=True)


st.markdown('<div class="crypt-title">Movie Crypt Ultimate</div>', unsafe_allow_html=True)
st.markdown('<div class="subtitle">Movie Crypt 2.0 + Horror Night Picker + Retro Video Store Browser.</div>', unsafe_allow_html=True)
st.markdown('<div class="neon-strip">Open late · rewind your tapes · browse the cursed collection</div>', unsafe_allow_html=True)

with st.sidebar:
    st.header("Global filters")
    search = st.text_input("Search", placeholder="Title, genre, notes...")
    watched_values = sorted([x for x in df.get("Watched?", pd.Series(dtype=str)).astype(str).unique() if x])
    watched = st.selectbox("Watched status", ["All"] + watched_values)
    genre_values = genre_values_from(df)
    selected_genres = st.multiselect("Genres", genre_values, help="Choose one or more genres.")
    genre_match_mode = st.radio("Genre match", ["Any selected", "All selected"], horizontal=True)
    format_values = sorted([x for x in df.get("Format", pd.Series(dtype=str)).astype(str).unique() if x])
    selected_format = st.selectbox("Format", ["All"] + format_values)
    sort_by = st.selectbox("Sort by", [c for c in ["Title", "Year", "TMDB Rating", "Runtime (min)"] if c in df.columns])
    ascending = st.toggle("Ascending", value=True)

filtered = apply_filters(df, search, watched, selected_genres, genre_match_mode, selected_format, sort_by, ascending)

tab1, tab2, tab3 = st.tabs(["📼 Movie Crypt 2.0", "🎲 Horror Night Picker", "🏚️ Retro Video Store"])

with tab1:
    st.subheader("Movie Crypt 2.0")
    render_stats(filtered)
    st.write("")
    c1, c2, c3 = st.columns([1.2, 1, 1])
    with c1:
        view_mode = st.radio("View style", ["Poster Grid", "VHS Shelf List"], horizontal=True)
    with c2:
        grid_columns = st.slider("Grid columns", 2, 5, 3)
    with c3:
        show_overviews = st.toggle("Show overviews", value=True)

    if len(filtered) == 0:
        st.markdown('<div class="warning">No movies match the current filters.</div>', unsafe_allow_html=True)
    elif view_mode == "Poster Grid":
        render_grid(filtered, grid_columns)
    else:
        render_list(filtered, show_overviews)

with tab2:
    st.subheader("Horror Night Picker")
    st.markdown("Use this when you do not want to scroll forever. Pick a mood, press the button, and let the Crypt choose tonight’s movie.")

    pc1, pc2, pc3 = st.columns(3)
    with pc1:
        picker_genres = st.multiselect("Picker genres", genre_values, default=selected_genres, key="picker_genres")
        picker_any_unwatched = st.checkbox("Unwatched only", value=False)
    with pc2:
        max_runtime = st.slider("Max runtime", 60, 240, 140, step=5)
        min_rating = st.slider("Minimum TMDB rating", 0.0, 10.0, 0.0, step=0.5)
    with pc3:
        mood = st.selectbox("Mood shelf", [
            "Anything creepy",
            "Turn the lights off",
            "Short and brutal",
            "High-rated pick",
            "Wildcard chaos",
        ])
        spin = st.button("Pick tonight's movie", use_container_width=True)

    picker_pool = df.copy()
    if picker_genres and "Genre" in picker_pool.columns:
        selected = set(picker_genres)
        picker_pool = picker_pool[picker_pool["Genre"].apply(lambda cell: bool({g.strip() for g in str(cell).split(',') if g.strip()} & selected))]
    if picker_any_unwatched and "Watched?" in picker_pool.columns:
        picker_pool = picker_pool[picker_pool["Watched?"].astype(str).str.lower().ne("watched")]
    if "Runtime (min)" in picker_pool.columns:
        picker_pool = picker_pool[picker_pool["Runtime (min)"].isna() | (picker_pool["Runtime (min)"] <= max_runtime)]
    if "TMDB Rating" in picker_pool.columns:
        picker_pool = picker_pool[picker_pool["TMDB Rating"].isna() | (picker_pool["TMDB Rating"] >= min_rating)]
    if mood == "Short and brutal" and "Runtime (min)" in picker_pool.columns:
        picker_pool = picker_pool.sort_values(["Runtime (min)", "TMDB Rating"], ascending=[True, False], na_position="last").head(75)
    elif mood == "High-rated pick" and "TMDB Rating" in picker_pool.columns:
        picker_pool = picker_pool.sort_values("TMDB Rating", ascending=False, na_position="last").head(75)
    elif mood == "Wildcard chaos":
        picker_pool = picker_pool.sample(frac=1, random_state=random.randint(1, 999999)) if len(picker_pool) else picker_pool

    st.markdown(f'<div class="neon-strip">Picker pool: {len(picker_pool)} movies</div>', unsafe_allow_html=True)

    if spin or "picked_index" not in st.session_state:
        if len(picker_pool):
            st.session_state.picked_index = random.choice(list(picker_pool.index))
        else:
            st.session_state.picked_index = None

    if st.session_state.get("picked_index") in set(picker_pool.index):
        pick = picker_pool.loc[st.session_state.picked_index]
        title, year_txt, runtime_txt, rating_txt, fmt, watched_txt, genre, overview, source, url = movie_fields(pick)
        st.markdown('<div class="picker-card">', unsafe_allow_html=True)
        img_col, info_col = st.columns([0.9, 1.4], vertical_alignment="top")
        with img_col:
            if url.startswith("http"):
                st.image(url, use_container_width=True)
            else:
                st.markdown('<div class="no-poster">NO POSTER<br>FOUND</div>', unsafe_allow_html=True)
        with info_col:
            st.markdown(f'<div class="big-title">{esc(title)}</div>', unsafe_allow_html=True)
            st.markdown(f'<div class="meta">{" • ".join([x for x in [year_txt, runtime_txt, rating_txt] if x])}</div>', unsafe_allow_html=True)
            if genre:
                st.markdown(f'<div class="genre">{esc(genre)}</div>', unsafe_allow_html=True)
            st.markdown(f'<span class="badge">{esc(watched_txt)}</span> <span class="badge gold">{esc(mood)}</span>', unsafe_allow_html=True)
            if overview:
                st.markdown(f'<div class="overview">{esc(overview[:520] + ("…" if len(overview) > 520 else ""))}</div>', unsafe_allow_html=True)
            if source.startswith("http"):
                st.link_button("Open on TMDB", source)
        st.markdown('</div>', unsafe_allow_html=True)
    else:
        st.markdown('<div class="warning">No movie matches these picker filters. Loosen the runtime, genre, watched, or rating filters.</div>', unsafe_allow_html=True)

with tab3:
    st.subheader("Retro Video Store Browser")
    st.markdown("Browse your collection like it is shelved inside a cursed late-night rental store.")
    sc1, sc2 = st.columns([1, 1])
    with sc1:
        shelf_by = st.radio("Organize shelves by", ["Genre", "Decade", "Format"], horizontal=True)
    with sc2:
        shelf_columns = st.slider("Shelf width", 2, 5, 4)
    render_shelves(filtered, shelf_by=shelf_by, shelf_columns=shelf_columns)

st.caption("iPhone tip: run `streamlit run app.py --server.address 0.0.0.0`, then open the Network URL on your phone while connected to the same Wi‑Fi.")
