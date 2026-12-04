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
      .stCaption { color: #526158; }
      [data-testid="stWidgetLabel"], [data-testid="stWidgetLabel"] p { color: #526158 !important; }
      [data-baseweb="select"] > div { background:#fffefa !important; color:#202622 !important; border-color:#dfe4dd !important; }
      [data-testid="stDateInput"] input { background:#fffefa !important; color:#202622 !important; }
      .business-table { background:#fffefa; border:1px solid #e5e9e5; border-radius:14px; overflow:hidden; }
      .business-row { display:grid; grid-template-columns:1fr auto; gap:.4rem .8rem; align-items:center; padding:.75rem .9rem; border-bottom:1px solid #edf0eb; color:#344139; font-size:.9rem; }
      .business-row:last-child { border-bottom:0; }
      .business-meter { grid-column:1 / -1; height:8px; background:#e9eee9; border-radius:99px; overflow:hidden; }
      .business-meter span { display:block; height:100%; background:#6b927e; border-radius:99px; }
      .business-row strong { color:#174b35; }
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


def forecast_quality(frame: pd.DataFrame) -> dict[str, int]:
    """Count basic quality issues in the forecast file before showing its results."""
    required = ["slot", "facility", "capacity", "predicted_units", "predicted_occupancy_pct"]
    missing_columns = sum(column not in frame.columns for column in required)
    if missing_columns:
        return {"kolom wajib belum tersedia": missing_columns}

    valid_capacity = frame["capacity"].gt(0)
    comparable = valid_capacity & frame["predicted_units"].notna() & frame["predicted_occupancy_pct"].notna()
    expected_pct = frame["predicted_units"].div(frame["capacity"].where(valid_capacity)).mul(100)
    return {
        "baris tanpa tanggal/waktu": int(frame["slot"].isna().sum()),
        "baris tanpa tipe fasilitas": int(frame["facility"].isna().sum()),
        "persentase di luar 0–100%": int((~frame["predicted_occupancy_pct"].between(0, 100)).sum()),
        "kapasitas kosong atau tidak positif": int((frame["capacity"].isna() | frame["capacity"].le(0)).sum()),
        "prediksi unit kosong atau negatif": int((frame["predicted_units"].isna() | frame["predicted_units"].lt(0)).sum()),
        "persentase tidak cocok dengan unit/kapasitas": int((comparable & expected_pct.sub(frame["predicted_occupancy_pct"]).abs().gt(0.2)).sum()),
        "slot fasilitas tercatat berulang": int(frame.duplicated(["slot", "facility"]).sum()),
    }


brand_col, nav_col = st.columns([1.0, 3.4], vertical_alignment="center")
with brand_col:
    st.markdown('<div class="top-brand">GOLFZON</div><div class="top-subtitle">Ritz-Carlton Mega Kuningan</div>', unsafe_allow_html=True)
with nav_col:
    pages = ["Ringkasan", "Pola keramaian"]
    if st.session_state.get("active_page") not in pages:
        st.session_state.active_page = "Ringkasan"

    def select_page(page_name: str) -> None:
        st.session_state.active_page = page_name

    nav_buttons = st.columns(len(pages), gap="small")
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
    "Ringkasan": "Gambaran tingkat keramaian dan waktu yang perlu diperhatikan.",
    "Evaluasi model": "Perbandingan performa model pada validasi waktu dan holdout.",
    "Pola keramaian": "Bandingkan perkiraan keramaian menurut fasilitas dan waktu.",
    "Audit data": "Temuan pemeriksaan kualitas pada sumber simulasi.",
}
if page != "Ringkasan":
    st.markdown(
        f'<div class="page-heading"><div><div class="page-title">{page}</div><div class="page-description">{page_descriptions[page]}</div></div><div class="sim-badge">DATA SIMULASI</div></div>',
        unsafe_allow_html=True,
    )

with st.expander("Muat data simulasi", expanded=False):
    st.caption("Dashboard membaca CSV dan JSON dari ZIP; model `.joblib` tidak dijalankan.")
    with st.container(border=True):
        uploaded = st.file_uploader(
            "Pilih file data dashboard (ZIP)",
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
quality_checks = forecast_quality(primary)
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
        '<div class="notice-strip">ⓘ Data simulasi · Persentase menunjukkan perkiraan kapasitas fasilitas yang digunakan, bukan ketersediaan booking aktual.</div>',
        unsafe_allow_html=True,
    )

if page == "Ringkasan":
    trend = primary.dropna(subset=["slot", "predicted_occupancy_pct"]).copy()
    if trend.empty:
        st.info("Belum ada hasil perkiraan keramaian yang dapat ditampilkan.")
        st.stop()
    facility_summary = trend.groupby("facility", as_index=False).agg(
        occupancy_pct=("predicted_occupancy_pct", "mean"),
    ).sort_values("occupancy_pct", ascending=False)
    avg_occupancy = float(trend["predicted_occupancy_pct"].mean())
    busiest_facility = facility_summary.iloc[0]
    peak = trend.loc[trend["predicted_occupancy_pct"].idxmax()]
    peak_time = pd.Timestamp(peak["slot"])
    month_names = {1: "Jan", 2: "Feb", 3: "Mar", 4: "Apr", 5: "Mei", 6: "Jun", 7: "Jul", 8: "Agu", 9: "Sep", 10: "Okt", 11: "Nov", 12: "Des"}
    peak_label = f"{peak_time.day} {month_names[peak_time.month]} {peak_time.year}, pukul {peak_time:%H:%M}"

    st.markdown('<div class="hero-kicker">GOLFZON · RITZ-CARLTON MEGA KUNINGAN</div><div class="hero-title">Pola keramaian<br>untuk membantu perencanaan</div>', unsafe_allow_html=True)
    st.markdown('<div class="notice-strip">Angka berikut adalah perkiraan dari data simulasi. Gunakan sebagai bahan perencanaan awal; cek jadwal aktual sebelum mengambil keputusan booking.</div>', unsafe_allow_html=True)
    m1, m2, m3 = st.columns(3)
    m1.metric("Perkiraan penggunaan kapasitas · gabungan fasilitas", percent(avg_occupancy))
    m2.metric("Fasilitas paling ramai", str(busiest_facility["facility"]) + " · " + percent(busiest_facility["occupancy_pct"]))
    m3.metric("Waktu paling ramai", peak_time.strftime("%d %b · %H:%M"))

    st.markdown("### Bagaimana pola keramaiannya?")
    st.caption("Grafik menunjukkan perkiraan bagian kapasitas yang digunakan dari waktu ke waktu.")
    st.caption("Rata-rata di atas dihitung dari seluruh slot dan fasilitas dalam paket data.")
    fig = px.line(
        trend.sort_values("slot"), x="slot", y="predicted_occupancy_pct", color="facility",
        color_discrete_map={"GDR": "#343536", "ROUND": "#d6ad32", "VIP": "#668c7c"},
        labels={"slot": "Tanggal dan waktu", "predicted_occupancy_pct": "Perkiraan kapasitas terpakai (%)", "facility": "Fasilitas"},
    )
    fig.update_traces(line={"width": 2.5})
    fig.update_layout(height=390, margin={"l": 8, "r": 8, "t": 16, "b": 8}, paper_bgcolor="#fffefa", plot_bgcolor="#fffefa", font={"color": "#344139"}, yaxis={"range": [0, 100], "ticksuffix": "%", "gridcolor": "#e5e9e5"}, xaxis={"gridcolor": "rgba(0,0,0,0)"}, legend={"orientation": "h", "y": 1.08, "x": 0}, hovermode="x unified")
    st.plotly_chart(fig, use_container_width=True)

    left, right = st.columns([1, 1.2], gap="large")
    with left:
        st.markdown("### Perbandingan fasilitas")
        facility_rows = "".join(
            f'<div class="business-row"><span>{html.escape(str(row["facility"]))}</span>'
            f'<strong>{float(row["occupancy_pct"]):.1f}%</strong>'
            f'<div class="business-meter"><span style="width:{max(0, min(100, float(row["occupancy_pct"]))):.1f}%"></span></div></div>'
            for _, row in facility_summary.iterrows()
        )
        st.markdown(f'<div class="business-table">{facility_rows}</div>', unsafe_allow_html=True)
    with right:
        st.markdown("### Waktu yang perlu diperhatikan")
        busiest = trend.nlargest(5, "predicted_occupancy_pct").copy()
        busy_rows = "".join(
            f'<div class="business-row"><span>{pd.Timestamp(row["slot"]).strftime("%d %b · %H:%M")} · {html.escape(str(row["facility"]))}</span>'
            f'<strong>{float(row["predicted_occupancy_pct"]):.1f}%</strong></div>'
            for _, row in busiest.iterrows()
        )
        st.markdown(f'<div class="business-table">{busy_rows}</div>', unsafe_allow_html=True)
    st.caption(f"Perkiraan tertinggi pada contoh ini: fasilitas {busiest_facility['facility']} memiliki rata-rata {float(busiest_facility['occupancy_pct']):.1f}%, sementara puncak satu slot mencapai {float(peak['predicted_occupancy_pct']):.1f}% pada {peak_label}. Data bersifat simulasi, bukan status booking aktual.")
    st.info("Saran penggunaan: tandai waktu dengan perkiraan tinggi untuk dipantau, lalu cocokkan dengan jadwal booking aktual sebelum mengatur operasional.")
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

elif page == "Pola keramaian":
    st.subheader("Cari waktu yang ramai")
    st.caption("Pilih tipe fasilitas dan rentang tanggal. Persentase menunjukkan perkiraan bagian kapasitas yang terpakai, bukan ketersediaan booking aktual.")
    selected = primary.dropna(subset=["slot", "predicted_occupancy_pct"]).copy()
    facilities = sorted(selected["facility"].dropna().unique().tolist())
    facility = st.selectbox("Tipe fasilitas", facilities)
    selected = selected[selected["facility"].eq(facility)].sort_values("slot")
    dates = selected["slot"].dt.date.dropna().unique().tolist()
    if dates:
        date_range = st.date_input("Rentang tanggal", value=(min(dates), max(dates)))
        if isinstance(date_range, tuple) and len(date_range) == 2:
            start_date, end_date = date_range
            selected = selected[selected["slot"].dt.date.between(start_date, end_date)]
    if selected.empty:
        st.info("Tidak ada perkiraan pada pilihan tersebut.")
    else:
        average = float(selected["predicted_occupancy_pct"].mean())
        peak = selected.loc[selected["predicted_occupancy_pct"].idxmax()]
        peak_time = pd.Timestamp(peak["slot"])
        peak_pct = float(peak["predicted_occupancy_pct"])
        a, b = st.columns(2)
        a.metric("Rata-rata kapasitas yang diperkirakan terpakai", percent(average))
        b.metric("Waktu dengan perkiraan tertinggi", peak_time.strftime("%d-%m-%Y · %H:%M"))
        st.info(
            f"Untuk tipe fasilitas {facility} pada rentang ini, rata-rata sekitar {average:.1f}% kapasitas "
            f"diperkirakan digunakan. Perkiraan tertinggi {peak_pct:.1f}% terjadi pada "
            f"{peak_time.strftime('%d-%m-%Y pukul %H:%M')}. Gunakan sebagai bahan perencanaan awal; "
            "cek jadwal aktual sebelum mengambil keputusan."
        )
        export = selected[["slot", "facility", "capacity", "predicted_units", "predicted_occupancy_pct"]].copy()
        export = export.rename(columns={
            "slot": "Tanggal dan waktu", "facility": "Tipe fasilitas", "capacity": "Kapasitas unit",
            "predicted_units": "Perkiraan unit terpakai", "predicted_occupancy_pct": "Perkiraan kapasitas terpakai (%)",
        })
        export["Tanggal dan waktu"] = export["Tanggal dan waktu"].dt.strftime("%Y-%m-%d %H:%M")
        st.download_button(
            "Unduh hasil untuk tim (CSV)",
            data=export.to_csv(index=False).encode("utf-8-sig"),
            file_name=f"perkiraan_keramaian_{facility.lower()}.csv",
            mime="text/csv",
            help="CSV berisi hasil sesuai fasilitas dan rentang tanggal yang dipilih.",
        )
        st.caption("Gunakan CSV ini untuk pembahasan dan perencanaan; angka tetap perlu dicocokkan dengan booking aktual.")
        fig = px.line(
            selected, x="slot", y="predicted_occupancy_pct",
            labels={"slot": "Tanggal dan waktu", "predicted_occupancy_pct": "Perkiraan kapasitas terpakai (%)"},
            color_discrete_sequence=["#2878a5"],
        )
        fig.update_layout(
            yaxis={"range": [0, 100], "ticksuffix": "%", "title": "Bagian kapasitas terpakai", "gridcolor": "#e5e9e5"},
            xaxis={"title": "Tanggal dan waktu", "gridcolor": "#f0f1ed"},
            height=360, paper_bgcolor="#fffefa", plot_bgcolor="#fffefa",
            font={"color": "#344139"}, margin={"l": 12, "r": 12, "t": 20, "b": 16},
        )
        st.plotly_chart(fig, use_container_width=True)
elif page == "Audit data":
    st.subheader("Pemeriksaan kualitas data")
    st.caption("Flag membantu meninjau baris; tidak semua outlier berarti kesalahan dan tidak dihapus otomatis.")
    quality_issues = sum(quality_checks.values())
    if quality_issues == 0:
        st.success("Pemeriksaan dasar pada file perkiraan tidak menemukan nilai kosong, persentase di luar batas, atau slot berulang.")
    else:
        st.warning(f"Ditemukan {quality_issues} temuan pada file perkiraan. Tinjau rinciannya sebelum hasil digunakan.")
    st.dataframe(
        pd.DataFrame([{"Pemeriksaan": name, "Jumlah temuan": count} for name, count in quality_checks.items()]),
        use_container_width=True,
        hide_index=True,
    )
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

with st.expander("Cara membaca informasi ini"):
    st.write(
        "Persentase menunjukkan perkiraan bagian kapasitas fasilitas yang digunakan. "
        "Contohnya, 50% berarti kira-kira setengah kapasitas diperkirakan terpakai. "
        "Hasil ini berasal dari data simulasi, sehingga bukan status slot atau kepastian booking. "
        "Gunakan sebagai bahan perencanaan awal dan cek jadwal booking aktual sebelum mengambil keputusan."
    )









