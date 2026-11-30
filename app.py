from __future__ import annotations

import io
import html
import json
import zipfile
from pathlib import Path

import pandas as pd
import plotly.express as px
import plotly.graph_objects as go
import streamlit as st


st.set_page_config(
    page_title="Golfzon | Dashboard Keramaian",
    page_icon="🟢",
    layout="wide",
    initial_sidebar_state="collapsed",
)

st.markdown(
    """
    <style>
      :root { --golf-green: #174b35; --golf-mint: #e8f2eb; --golf-gold: #c9a45c; }
      .stApp { background: #a8b0bd; color: #202622; font-family: "Aptos", "Inter", "Segoe UI Variable", "Segoe UI", system-ui, sans-serif; font-optical-sizing:auto; }
      html, body, [data-testid="stAppViewContainer"] { font-family: "Aptos", "Inter", "Segoe UI Variable", "Segoe UI", system-ui, sans-serif; }
      button, input, textarea { font-family: "Aptos", "Inter", "Segoe UI Variable", "Segoe UI", system-ui, sans-serif; }
      [data-testid="stHeader"] { background: transparent; }
      .block-container { max-width: 1780px; margin: 2.3rem auto; padding: 1.25rem 2.1rem 3rem; background:linear-gradient(125deg,#fff 0%,#fffefa 52%,#fff3bf 100%); border:1px solid rgba(255,255,255,.88); border-radius:34px; box-shadow:0 20px 65px rgba(39,48,61,.18); }
      h1, h2, h3 { color: #202824; letter-spacing: -0.035em; font-weight: 620; line-height:1.2; }
      h2, h3 { margin-top: 0.35rem; }
      [data-testid="stSidebar"], [data-testid="stSidebarCollapsedControl"] { display: none; }
      .top-brand { color: #1f2823; font-size: 1.52rem; font-weight: 760; letter-spacing: -0.045em; padding-top: 0.28rem; }
      .top-subtitle { color: #7b877f; font-size: 0.68rem; letter-spacing: 0.11em; text-transform: uppercase; }
      .page-heading { display:flex; justify-content:space-between; align-items:flex-end; gap:1rem; margin:1.2rem 0 0.85rem; }
      .page-title { color:#171d19; font-size:clamp(2.2rem, 3.4vw, 3.15rem); font-weight:500; letter-spacing:-0.055em; line-height:1.05; }
      .page-description { color:#78847b; font-size:0.96rem; margin-top:0.42rem; }
      .sim-badge { white-space: nowrap; border: 1px solid #e9dfc7; border-radius: 999px; background: #fbf8f0; color: #8a713a; padding: 0.43rem 0.76rem; font-size: 0.72rem; font-weight: 700; letter-spacing: 0.07em; }
      .notice-strip { border:1px solid #ece8dc; border-radius:14px; background:rgba(255,255,255,.68); color:#6e786f; padding:0.62rem 0.9rem; margin:0.1rem 0 1.05rem; font-size:0.84rem; }
      [data-testid="stBaseButton-primary"] { background:#202723 !important; color:#fff !important; border:1px solid #202723 !important; border-radius:999px !important; min-height:2.55rem; font-weight:650; box-shadow:0 3px 8px rgba(25,35,29,.14); }
      [data-testid="stBaseButton-secondary"] { background:transparent !important; color:#526158 !important; border:1px solid transparent !important; border-radius:999px !important; min-height:2.55rem; font-weight:550; }
      [data-testid="stBaseButton-primary"] p { color:#fff !important; }
      [data-testid="stBaseButton-secondary"] p { color:#526158 !important; }
      [data-testid="stBaseButton-secondary"]:hover { background:#e8ede9 !important; border-color:#e0e7e1 !important; color:#1d4c34 !important; }
      [data-testid="stBaseButton-primary"] { background:#202723 !important; color:#fff !important; border:1px solid #202723 !important; border-radius:999px !important; min-height:2.65rem; font-weight:620; box-shadow:0 4px 10px rgba(25,35,29,.17); }
      [data-testid="stBaseButton-secondary"] { background:#e8ede9 !important; color:#56635a !important; border:1px solid #e0e7e1 !important; border-radius:999px !important; min-height:2.65rem; font-weight:560; }
      [data-testid="stBaseButton-primary"] p { color:#fff !important; }
      [data-testid="stBaseButton-secondary"] p { color:#56635a !important; }
      [data-testid="stVerticalBlockBorderWrapper"] { background:rgba(255,255,255,.91); border-color:#ecece7 !important; border-radius:23px !important; box-shadow:0 7px 24px rgba(31,43,35,.055); }
      [data-testid="stMetric"] {
        min-height: 116px; background: rgba(255,255,255,.88); border: 1px solid #ecece5; border-radius: 20px;
        padding: 16px 18px; box-shadow: 0 5px 18px rgba(40,47,41,.055);
      }
      [data-testid="stMetricLabel"] { color: #607568; }
      [data-testid="stMetricValue"] { color: var(--golf-green); }
      .welcome-line { color:#181e1a; font-size:clamp(1.9rem,2.7vw,2.65rem); font-weight:450; letter-spacing:-.055em; margin:.6rem 0 1.1rem; }
      .dark-insight { color:#f7f8f5; background:#242a27; border-radius:22px; padding:1.25rem 1.35rem; min-height:100%; box-shadow:0 10px 28px rgba(27,35,30,.15); }
      .dark-insight .title { color:#fff; font-size:1.16rem; font-weight:650; margin-bottom:.25rem; }
      .dark-insight .muted { color:#aeb8b1; font-size:.82rem; line-height:1.5; }
      .dark-insight .big { color:#fff; font-size:2.4rem; letter-spacing:-.05em; margin:.85rem 0 .1rem; }
      .dark-insight .list { list-style:none; padding:0; margin:.85rem 0 0; }
      .dark-insight .list li { border-top:1px solid #414944; padding:.62rem 0; color:#e2e8e3; font-size:.82rem; }
      .hero-title { color:#141916; font-size:clamp(2.4rem,4vw,3.55rem); font-weight:450; letter-spacing:-.065em; line-height:1.02; margin:.5rem 0 .2rem; }
      .hero-kicker { color:#778078; font-size:.82rem; letter-spacing:.12em; text-transform:uppercase; font-weight:650; }
      .progress-label { display:flex; justify-content:space-between; color:#556057; font-size:.8rem; margin:.75rem 0 .38rem; }
      .progress-track { width:100%; height:17px; overflow:hidden; display:flex; gap:3px; border-radius:99px; background:#eee; }
      .progress-track span { display:block; height:100%; }
      .progress-dark { background:#292b2a; border-radius:99px; }
      .progress-gold { background:#f6d354; border-radius:99px; }
      .progress-hatch { background:repeating-linear-gradient(125deg,#fff 0 5px,#e7e3d5 5px 7px); border-radius:99px; }
      [data-testid="stPlotlyChart"] { background:rgba(255,255,255,.84); border:1px solid rgba(255,255,255,.95); border-radius:0 0 24px 24px; padding:.15rem .5rem .45rem; margin-top:-.85rem; box-shadow:0 12px 36px rgba(42,43,36,.06); }
      [data-testid="stPlotlyChart"] iframe { border-radius:16px; }
      .mini-stat { text-align:center; padding:.35rem .15rem; }
      .mini-stat .value { color:#171b18; font-size:clamp(2rem,3vw,3.2rem); line-height:1; letter-spacing:-.06em; }
      .mini-stat .label { color:#6c746e; font-size:.76rem; margin-top:.35rem; }
      .feature-card { background:rgba(255,255,255,.83); border:1px solid rgba(255,255,255,.95); border-radius:25px; padding:1.2rem 1.25rem; box-shadow:0 12px 36px rgba(42,43,36,.07); height:100%; }
      .feature-card h3 { font-size:1.18rem; font-weight:550; margin:0 0 .2rem; }
      .feature-sub { color:#777e78; font-size:.78rem; }
      .dark-card { background:#292b2a; border-radius:25px; padding:1.3rem; color:#fff; height:100%; box-shadow:0 12px 32px rgba(24,27,24,.18); }
      .dark-card h3 { color:#fff; font-size:1.12rem; font-weight:550; margin:0 0 .35rem; }
      .dark-card .soft { color:#b8beb9; font-size:.78rem; line-height:1.5; }
      .dark-card .large { color:#f6d354; font-size:2.75rem; letter-spacing:-.06em; line-height:1.1; margin:.8rem 0 .2rem; }
      .dark-card .rule { border-top:1px solid #4b4e4c; margin:.8rem 0; }
      .dark-card .row { display:flex; justify-content:space-between; gap:.7rem; color:#f0f1ee; font-size:.83rem; padding:.42rem 0; }
      .warm-card { background:linear-gradient(145deg,#fffef9,#fff4c8); border:1px solid rgba(255,255,255,.9); border-radius:25px; padding:1.2rem 1.25rem; box-shadow:0 12px 36px rgba(42,43,36,.07); height:100%; }
      .section-gap { margin-top:1.35rem; }
      [data-testid="stProgressBar"] > div > div { background:#f2cb53; }
      [data-testid="stAlert"] { border-radius: 12px; }
      [data-testid="stFileUploader"] section { border-radius: 14px; border-color: #a9c2b0; }
      div[data-testid="stRadio"] label { color: #244a38; }
      div[data-testid="stDataFrame"] { border: 1px solid #e2eae4; border-radius: 12px; overflow: hidden; }
      .stCaption { color: #66766c; }
    </style>
    """,
    unsafe_allow_html=True,
)

PACKAGE_NAME = "hasil_pipeline_golfzon_20261129.zip"
REQUIRED_FILES = [
    "metadata.json",
    "holdout_metrics.csv",
    "demo_forecast_primary.csv",
    "demo_forecast_ml.csv",
    "ml_target_calendar.csv",
    "audit_rules.csv",
]


@st.cache_data(show_spinner=False)
def read_package(package_bytes: bytes) -> dict:
    """Read only CSV/JSON reporting files from the ZIP; model binaries are not loaded."""
    with zipfile.ZipFile(io.BytesIO(package_bytes)) as archive:
        names = archive.namelist()

        def find_file(filename: str) -> str:
            matches = [name for name in names if name == filename or name.endswith("/" + filename)]
            if not matches:
                raise FileNotFoundError(f"File {filename} tidak ditemukan di dalam ZIP.")
            return matches[0]

        missing = [filename for filename in REQUIRED_FILES if not any(
            name == filename or name.endswith("/" + filename) for name in names
        )]
        if missing:
            raise FileNotFoundError("Isi ZIP belum lengkap: " + ", ".join(missing))

        def csv_file(filename: str) -> pd.DataFrame:
            return pd.read_csv(io.BytesIO(archive.read(find_file(filename))))

        metadata = json.loads(archive.read(find_file("metadata.json")).decode("utf-8-sig"))
        return {
            "metadata": metadata,
            "metrics": csv_file("holdout_metrics.csv"),
            "forecast_primary": csv_file("demo_forecast_primary.csv"),
            "forecast_ml": csv_file("demo_forecast_ml.csv"),
            "calendar": csv_file("ml_target_calendar.csv"),
            "audit": csv_file("audit_rules.csv"),
            "package_files": names,
        }


def id_number(value) -> str:
    try:
        return f"{int(value):,}".replace(",", ".")
    except (TypeError, ValueError):
        return "—"


def percent(value) -> str:
    try:
        return f"{float(value):.1f}%"
    except (TypeError, ValueError):
        return "—"


brand_col, nav_col = st.columns([1.0, 3.4], vertical_alignment="center")
with brand_col:
    st.markdown('<div class="top-brand">GOLFZON</div><div class="top-subtitle">Ritz-Carlton Mega Kuningan</div>', unsafe_allow_html=True)
with nav_col:
    pages = ["Ringkasan", "Evaluasi model", "Prediksi", "Audit data"]
    if "active_page" not in st.session_state:
        st.session_state.active_page = "Ringkasan"

    def select_page(page_name: str) -> None:
        st.session_state.active_page = page_name

    nav_buttons = st.columns(4, gap="small")
    for nav_col_item, page_name in zip(nav_buttons, pages):
        with nav_col_item:
            st.button(
                page_name,
                key=f"nav_{page_name}",
                type="primary" if st.session_state.active_page == page_name else "secondary",
                use_container_width=True,
                on_click=select_page,
                args=(page_name,),
            )
    page = st.session_state.active_page
st.markdown("<hr style='margin:0.2rem 0 0.9rem;border:0;border-top:1px solid #e4e9e4'>", unsafe_allow_html=True)

page_descriptions = {
    "Ringkasan": "Ringkasan data, cakupan label, dan rekomendasi metode.",
    "Evaluasi model": "Perbandingan performa model pada validasi waktu dan holdout.",
    "Prediksi": "Contoh okupansi perkiraan per slot waktu dan fasilitas.",
    "Audit data": "Temuan pemeriksaan kualitas pada sumber simulasi.",
}
if page != "Ringkasan":
    st.markdown(
        f'<div class="page-heading"><div><div class="page-title">{page}</div><div class="page-description">{page_descriptions[page]}</div></div><div class="sim-badge">DATA SIMULASI</div></div>',
        unsafe_allow_html=True,
    )

with st.expander("Paket data", expanded=False):
    st.caption("Dashboard membaca CSV dan JSON dari ZIP; model `.joblib` tidak dijalankan.")
    with st.container(border=True):
        uploaded = st.file_uploader(
            "Unggah ZIP hasil Colab",
            type=["zip"],
            help=f"Pilih {PACKAGE_NAME} yang berisi CSV hasil pipeline dan metadata.",
        )

if uploaded is None:
    st.info(f"Unggah **{PACKAGE_NAME}** di atas untuk membuka dashboard.")
    st.markdown(
        "Paket ini dihasilkan dari notebook Colab. Jika file ZIP belum diunduh, jalankan sel unduhan "
        "di bagian akhir notebook terlebih dahulu."
    )
    st.stop()

try:
    data = read_package(uploaded.getvalue())
except (zipfile.BadZipFile, FileNotFoundError, json.JSONDecodeError, KeyError, ValueError) as exc:
    st.error(f"Paket tidak dapat dibaca: {exc}")
    st.stop()

meta = data["metadata"]
metrics = data["metrics"].copy()
calendar = data["calendar"].copy()
primary = data["forecast_primary"].copy()
ml_forecast = data["forecast_ml"].copy()
audit = data["audit"].copy()

primary["slot"] = pd.to_datetime(primary["slot"], errors="coerce")
ml_forecast["slot"] = pd.to_datetime(ml_forecast["slot"], errors="coerce")
calendar["slot"] = pd.to_datetime(calendar["slot"], errors="coerce")
for frame in [primary, ml_forecast]:
    for col in ["capacity", "predicted_units", "predicted_occupancy_pct"]:
        if col in frame:
            frame[col] = pd.to_numeric(frame[col], errors="coerce")
for col in ["MAE", "RMSE", "R2", "MAE_okupansi_poin_persen", "perbaikan_MAE_vs_historis_pct"]:
    if col in metrics:
        metrics[col] = pd.to_numeric(metrics[col], errors="coerce")
calendar["target"] = pd.to_numeric(calendar["target"], errors="coerce")

selection = meta.get("selection", {})
primary_model = selection.get("selected_overall_by_cv", "HistoricalMean")
ml_model = selection.get("selected_ml_by_cv", "XGBRegressor")
known_targets = int(calendar["target"].notna().sum())
unknown_targets = int(calendar["target"].isna().sum())
source_records = meta.get("source_shape", [None])[0]

if page != "Ringkasan":
    st.markdown(
        '<div class="notice-strip">ⓘ Data simulasi · Prediksi adalah perkiraan rata-rata unit terpakai, bukan ketersediaan booking aktual.</div>',
        unsafe_allow_html=True,
    )

if page == "Ringkasan":
    period = meta.get("complete_simulation_calendar_assumption", ["—", "—"])
    month_names = {1: "Jan", 2: "Feb", 3: "Mar", 4: "Apr", 5: "Mei", 6: "Jun", 7: "Jul", 8: "Agu", 9: "Sep", 10: "Okt", 11: "Nov", 12: "Des"}
    def short_date(value):
        try:
            stamp = pd.Timestamp(value)
            return f"{month_names[stamp.month]} {stamp.year}"
        except (TypeError, ValueError):
            return str(value)

    trend = primary.dropna(subset=["slot", "predicted_occupancy_pct"]).copy()
    facility_summary = primary.groupby("facility", as_index=False).agg(
        occupancy_pct=("predicted_occupancy_pct", "mean"),
        expected_units=("predicted_units", "mean"),
    )
    avg_occupancy = float(trend["predicted_occupancy_pct"].mean()) if not trend.empty else 0.0
    peak = trend.loc[trend["predicted_occupancy_pct"].idxmax()] if not trend.empty else None
    coverage_pct = 100 * known_targets / (known_targets + unknown_targets) if known_targets + unknown_targets else 0
    st.markdown('<div class="hero-kicker">Golfzon · Ritz-Carlton Mega Kuningan</div><div class="hero-title">Selamat datang di<br>Dashboard Keramaian</div>', unsafe_allow_html=True)
    left, spacer, stats = st.columns([1.35, .12, 1], vertical_alignment="center")
    with left:
        st.markdown(f'<div class="progress-label"><span>Slot berlabel</span><b>{coverage_pct:.1f}%</b></div><div class="progress-track"><span class="progress-dark" style="width:{coverage_pct:.1f}%"></span><span class="progress-gold" style="width:{100-coverage_pct:.1f}%"></span></div><div class="progress-label"><span>{id_number(known_targets)} slot berlabel dari {id_number(known_targets + unknown_targets)}</span><span>data simulasi</span></div>', unsafe_allow_html=True)
    with stats:
        a, b, c = st.columns(3)
        for col, value, label in [
            (a, id_number(source_records), "Catatan sumber"),
            (b, f"{avg_occupancy:.0f}%", "Okupansi rata-rata"),
            (c, id_number(unknown_targets), "Target kosong"),
        ]:
            with col:
                st.markdown(f'<div class="mini-stat"><div class="value">{value}</div><div class="label">{label}</div></div>', unsafe_allow_html=True)

    st.markdown('<div class="notice-strip">ⓘ Prediksi adalah perkiraan rata-rata unit terpakai, bukan ketersediaan booking aktual.</div>', unsafe_allow_html=True)
    st.markdown('<div class="section-gap"></div>', unsafe_allow_html=True)
    st.markdown("### Gambaran prediksi minggu contoh")
    chart_col, gauge_col, insight_col = st.columns([1.55, .9, .9], gap="medium")
    with chart_col:
        st.markdown('<div class="feature-card"><h3>Tren okupansi per fasilitas</h3><div class="feature-sub">Perkiraan okupansi dari contoh jadwal</div></div>', unsafe_allow_html=True)
        fig = px.area(
            trend, x="slot", y="predicted_occupancy_pct", color="facility",
            color_discrete_map={"GDR": "#343536", "ROUND": "#f2c94c", "VIP": "#85a69a"},
            labels={"slot": "Tanggal dan jam", "predicted_occupancy_pct": "Okupansi perkiraan (%)", "facility": "Fasilitas"},
        )
        fig.update_traces(line={"width": 2.2}, fill="tozeroy", opacity=.32)
        fig.update_layout(height=350, margin={"l": 8, "r": 8, "t": 12, "b": 8}, paper_bgcolor="rgba(0,0,0,0)", plot_bgcolor="rgba(0,0,0,0)", legend={"orientation": "h", "y": 1.1, "x": 0}, yaxis={"range": [0, 100], "ticksuffix": "%", "gridcolor": "#eeeae0"}, xaxis={"gridcolor": "rgba(0,0,0,0)"}, hovermode="x unified")
        with st.container():
            st.plotly_chart(fig, use_container_width=True)
    with gauge_col:
        st.markdown('<div class="warm-card"><h3>Okupansi rata-rata</h3><div class="feature-sub">Ringkasan semua slot contoh</div></div>', unsafe_allow_html=True)
        gauge = go.Figure(go.Indicator(mode="gauge+number", value=avg_occupancy, number={"suffix": "%", "font": {"size": 37, "color": "#202321"}}, gauge={"axis": {"range": [0, 100], "tickwidth": 0, "showticklabels": False}, "bar": {"color": "#f2c94c", "thickness": .24}, "bgcolor": "#f2efe4", "borderwidth": 0, "steps": [{"range": [0, 100], "color": "#f4f1e8"}]}))
        gauge.update_layout(height=250, margin={"l": 12, "r": 12, "t": 14, "b": 0}, paper_bgcolor="rgba(0,0,0,0)")
        st.plotly_chart(gauge, use_container_width=True)
        st.markdown(f'<div class="feature-sub" style="text-align:center;margin-top:-.5rem">Metode: <b>{html.escape(str(primary_model))}</b></div>', unsafe_allow_html=True)
    with insight_col:
        if peak is not None:
            peak_label = f"{peak['facility']} · {peak['slot']:%d %b, %H:%M}"
            peak_pct = float(peak["predicted_occupancy_pct"])
        else:
            peak_label, peak_pct = "Belum tersedia", 0
        st.markdown(f'<div class="dark-card"><h3>Insight keramaian</h3><div class="soft">Puncak okupansi dalam contoh prediksi</div><div class="large">{peak_pct:.0f}%</div><div class="soft">{html.escape(peak_label)}</div><div class="rule"></div><div class="row"><span>Metode utama</span><b>{html.escape(str(primary_model))}</b></div><div class="row"><span>Model ML</span><b>{html.escape(str(ml_model))}</b></div><div class="row"><span>Slot belum berlabel</span><b>{id_number(unknown_targets)}</b></div><div class="soft" style="margin-top:.75rem">Angka prediksi bersifat simulasi dan bukan ketersediaan booking aktual.</div></div>', unsafe_allow_html=True)

    st.markdown('<div class="section-gap"></div>', unsafe_allow_html=True)
    lower_left, lower_mid, lower_right = st.columns([1, 1.25, 1], gap="medium")
    with lower_left:
        st.markdown('<div class="feature-card"><h3>Okupansi rata-rata fasilitas</h3><div class="feature-sub">Perbandingan antar fasilitas</div></div>', unsafe_allow_html=True)
        facility_summary["facility"] = pd.Categorical(facility_summary["facility"], ["GDR", "ROUND", "VIP"], ordered=True)
        facility_summary = facility_summary.sort_values("facility")
        fig_facility = px.bar(facility_summary, x="facility", y="occupancy_pct", color="facility", color_discrete_map={"GDR": "#343536", "ROUND": "#f2c94c", "VIP": "#85a69a"}, labels={"facility": "Fasilitas", "occupancy_pct": "Okupansi (%)"})
        fig_facility.update_layout(height=240, margin={"l": 8, "r": 8, "t": 10, "b": 4}, showlegend=False, paper_bgcolor="rgba(0,0,0,0)", plot_bgcolor="rgba(0,0,0,0)", yaxis={"range": [0, 100], "ticksuffix": "%", "gridcolor": "#eeeae0"}, xaxis={"title": None})
        st.plotly_chart(fig_facility, use_container_width=True)
    with lower_mid:
        st.markdown('<div class="feature-card"><h3>Slot tersibuk dalam contoh</h3><div class="feature-sub">Waktu yang perlu diperhatikan pada jadwal prediksi</div></div>', unsafe_allow_html=True)
        busiest = trend.nlargest(5, "predicted_occupancy_pct").copy()
        busiest["slot"] = busiest["slot"].dt.strftime("%d %b · %H:%M")
        busiest = busiest.rename(columns={"slot": "Waktu", "facility": "Fasilitas", "predicted_occupancy_pct": "Okupansi (%)"})
        st.dataframe(busiest[["Waktu", "Fasilitas", "Okupansi (%)"]].round(1), use_container_width=True, hide_index=True)
    with lower_right:
        top_audit = audit.copy()
        if "baris" in top_audit:
            top_audit["baris"] = pd.to_numeric(top_audit["baris"], errors="coerce")
            top_audit = top_audit.nlargest(3, "baris")
        audit_lines = "".join(f'<div class="row"><span>{html.escape(str(row.get("pemeriksaan", "Audit")))}</span><b>{id_number(row.get("baris"))}</b></div>' for _, row in top_audit.iterrows())
        st.markdown(f'<div class="warm-card"><h3>Kualitas data</h3><div class="feature-sub">Tiga pemeriksaan dengan temuan terbanyak</div><div style="margin-top:.65rem">{audit_lines or "Tidak ada ringkasan audit."}</div><div class="feature-sub" style="margin-top:.8rem">Baris berflag perlu ditinjau sesuai aturan pipeline.</div></div>', unsafe_allow_html=True)

    st.markdown("### Cakupan target per fasilitas")
    coverage = calendar.groupby("facility", dropna=False).agg(
        slot_total=("target", "size"), slot_berlabel=("target", "count")
    ).reset_index()
    coverage["slot_tidak_diketahui"] = coverage["slot_total"] - coverage["slot_berlabel"]
    coverage["cakupan_label_pct"] = 100 * coverage["slot_berlabel"] / coverage["slot_total"]
    coverage = coverage.rename(columns={
        "facility": "Fasilitas", "slot_total": "Jumlah slot", "slot_berlabel": "Berlabel",
        "slot_tidak_diketahui": "Belum diketahui", "cakupan_label_pct": "Cakupan label (%)",
    })
    st.dataframe(
        coverage.round({"Cakupan label (%)": 1}),
        use_container_width=True,
        hide_index=True,
        column_config={"Cakupan label (%)": st.column_config.ProgressColumn(
            "Cakupan label", min_value=0, max_value=100, format="%.1f%%"
        )},
    )

    st.caption(
        "Asumsi eksperimen: kapasitas GDR=6, ROUND=2, VIP=1; slot mulai pukul 09.00–22.00. "
        "Slot target kosong dipertahankan sebagai belum diketahui, bukan diubah menjadi nol."
    )

elif page == "Evaluasi model":
    st.subheader("Evaluasi pada periode holdout")
    st.caption("Metrik ini berasal dari paket Colab. Holdout September–Oktober 2026 pernah digunakan pada eksperimen sebelumnya.")
    sort_col = "CV_MAE" if "CV_MAE" in metrics.columns else "MAE"
    shown = metrics.sort_values(sort_col).copy()
    chart_col = "MAE"
    if chart_col in shown:
        fig = px.bar(
            shown,
            x="model",
            y=chart_col,
            color="model",
            color_discrete_sequence=["#2e7651", "#c9a45c", "#789889", "#7895a5", "#b9785d", "#8878a8", "#6f8c4a", "#b45e5e", "#596c62"],
            title="MAE holdout per metode (lebih rendah lebih baik)",
            labels={"model": "Metode", "MAE": "MAE (unit)"},
        )
        fig.update_layout(showlegend=False, xaxis_tickangle=-35)
        st.plotly_chart(fig, use_container_width=True)
    wanted = [c for c in ["model", "config", "CV_MAE", "MAE", "RMSE", "R2", "MAE_okupansi_poin_persen", "perbaikan_MAE_vs_historis_pct"] if c in shown]
    shown = shown.rename(columns={
        "model": "Metode", "config": "Konfigurasi", "CV_MAE": "MAE validasi",
        "MAE": "MAE uji", "RMSE": "RMSE uji", "R2": "R² uji",
        "MAE_okupansi_poin_persen": "Galat okupansi (poin %)" ,
        "perbaikan_MAE_vs_historis_pct": "Perubahan vs historis (%)",
    })
    wanted = [c for c in ["Metode", "Konfigurasi", "MAE validasi", "MAE uji", "RMSE uji", "R² uji", "Galat okupansi (poin %)", "Perubahan vs historis (%)"] if c in shown]
    st.dataframe(shown[wanted].round(4), use_container_width=True, hide_index=True)
    st.info(f"Pilihan CV: {primary_model} sebagai metode keseluruhan; {ml_model} sebagai model ML.")

elif page == "Prediksi":
    st.subheader("Contoh prediksi okupansi")
    choice = st.radio(
        "Sumber prediksi",
        ["Metode utama", "Model ML"],
        horizontal=True,
    )
    selected = primary.copy() if choice == "Metode utama" else ml_forecast.copy()
    st.caption(f"Metode yang ditampilkan: {primary_model if choice == 'Metode utama' else ml_model}. Ini contoh prediksi tersimpan di ZIP, bukan prediksi live.")

    facilities = sorted(selected["facility"].dropna().unique().tolist())
    facility = st.selectbox("Fasilitas", facilities)
    selected = selected[selected["facility"].eq(facility)].sort_values("slot")
    dates = selected["slot"].dt.date.dropna().unique().tolist()
    if dates:
        date_range = st.date_input("Rentang tanggal", value=(min(dates), max(dates)))
        if isinstance(date_range, tuple) and len(date_range) == 2:
            start_date, end_date = date_range
            selected = selected[selected["slot"].dt.date.between(start_date, end_date)]

    if selected.empty:
        st.info("Tidak ada prediksi pada filter yang dipilih.")
    else:
        chart = selected.set_index("slot")[["predicted_occupancy_pct"]]
        st.line_chart(chart, y="predicted_occupancy_pct", y_label="Okupansi perkiraan (%)")
        display_cols = [c for c in ["slot", "facility", "capacity", "predicted_units", "predicted_occupancy_pct", "label_kepadatan_rata_rata"] if c in selected]
        selected = selected.rename(columns={
            "slot": "Tanggal dan jam", "facility": "Fasilitas", "capacity": "Kapasitas",
            "predicted_units": "Perkiraan unit terpakai", "predicted_occupancy_pct": "Perkiraan okupansi (%)",
            "label_kepadatan_rata_rata": "Kategori keramaian",
        })
        display_cols = [c for c in ["Tanggal dan jam", "Fasilitas", "Kapasitas", "Perkiraan unit terpakai", "Perkiraan okupansi (%)", "Kategori keramaian"] if c in selected]
        st.dataframe(selected[display_cols].round(2), use_container_width=True, hide_index=True)

elif page == "Audit data":
    st.subheader("Pemeriksaan kualitas data")
    st.caption("Flag membantu meninjau baris; tidak semua outlier berarti kesalahan dan tidak dihapus otomatis.")
    if {"pemeriksaan", "baris", "persen", "penanganan"}.issubset(audit.columns):
        audit["baris"] = pd.to_numeric(audit["baris"], errors="coerce")
        audit["persen"] = pd.to_numeric(audit["persen"], errors="coerce")
        audit_view = audit.sort_values("baris", ascending=False).rename(columns={
            "pemeriksaan": "Pemeriksaan", "baris": "Jumlah baris", "persen": "Persentase (%)", "penanganan": "Penanganan",
        })
        st.dataframe(audit_view, use_container_width=True, hide_index=True)
        fig = px.bar(
            audit.sort_values("baris", ascending=False).head(12),
            x="baris", y="pemeriksaan", orientation="h",
            title="Pemeriksaan dengan jumlah flag terbanyak",
            labels={"baris": "Jumlah baris", "pemeriksaan": "Pemeriksaan"},
        )
        fig.update_layout(yaxis={"categoryorder": "total ascending"})
        st.plotly_chart(fig, use_container_width=True)
    else:
        st.error("Format audit_rules.csv tidak sesuai dengan yang diharapkan.")

with st.expander("Tentang dashboard dan batas penggunaan"):
    st.write(
        "Dashboard menampilkan hasil ekspor paket pipeline. Untuk ketersediaan slot dan mencegah "
        "bentrok, aplikasi booking harus tetap memeriksa database jadwal aktual. Kapasitas dan jam "
        "operasional di sini adalah asumsi simulasi yang perlu dikonfirmasi sebelum penggunaan nyata."
    )
    st.caption(f"Versi paket: {meta.get('revision', 'tidak tercatat')} · Sumber: {meta.get('source_file', 'tidak tercatat')}")
