# ─────────────────────────────────────────────────────────────────────────────
# app.py — Prioritas Pengisian UKO · BRI 2026
# Pure orchestrator: boot → load → sidebar → filter → render sections
# ─────────────────────────────────────────────────────────────────────────────
import streamlit as st

from utils.styles  import inject_styles
from utils.data    import load_data, filter_data, compute_kpis
from utils.tokens  import BRI_NUSANTARA, GRAY_900, GRAY_400

from components.sidebar        import render_sidebar
from components.kpi_cards      import render_kpi_cards
from components.section_header import render_section_header
from components.ringkasan      import (render_ringkasan_kuadran,
                                       render_ringkasan_prioritas)
from components.segmen_table   import render_segmen_table
from components.charts         import (chart_kuadran_matrix, chart_segmentasi,
                                       chart_prioritas, chart_per_region,
                                       chart_durasi_kc, chart_durasi_kcp)
from components.data_table     import render_table
from components.export_buttons import render_export_bar


# ── 1. Boot ───────────────────────────────────────────────────────────────────
st.set_page_config(
    page_title="Prioritas Pengisian UKO | BRI",
    page_icon="🏦", layout="wide",
    initial_sidebar_state="expanded",
)
inject_styles()

# ── 2. Load ───────────────────────────────────────────────────────────────────
df_full  = load_data()
filters  = render_sidebar(df_full)
if filters["uploaded_source"] is not None:
    df_full = load_data(filters["uploaded_source"])
    st.cache_data.clear()

# ── 3. Filter ─────────────────────────────────────────────────────────────────
df      = filter_data(df_full, uko=filters["uko"], regions=filters["regions"],
                      prioritas=filters["prioritas"], kuadran=filters["kuadran"])
kpis    = compute_kpis(df)
tanggal = df_full.attrs.get("tanggal", "12 Juni 2026")

# ── 4. Hero ───────────────────────────────────────────────────────────────────
st.markdown(
    f"""<div class="page-hero" role="banner">
      <div>
        <div class="page-hero-badge">&#127981; Bank Rakyat Indonesia</div>
        <div class="page-hero-title">Prioritas Pengisian UKO</div>
        <div class="page-hero-sub">
          Monitoring kekosongan KC &amp; KCP
          &nbsp;·&nbsp; Data per {tanggal}
        </div>
      </div>
      <div class="page-hero-right" aria-label="Statistik utama">
        <div class="hero-stat">
          <div class="hero-stat-val">{kpis['total']}</div>
          <div class="hero-stat-lbl">Total Kosong</div>
        </div>
        <div class="hero-stat">
          <div class="hero-stat-val red">{kpis['p1']}</div>
          <div class="hero-stat-lbl">Prioritas 1</div>
        </div>
        <div class="hero-stat">
          <div class="hero-stat-val">{kpis['max_durasi']} mgg</div>
          <div class="hero-stat-lbl">Terlama</div>
        </div>
      </div>
    </div>""",
    unsafe_allow_html=True,
)

# ── 5. KPI Cards ─────────────────────────────────────────────────────────────
render_kpi_cards(kpis)


# ── 8a. Ringkasan Kuadran ────────────────────────────────────────────────────
render_section_header("Ringkasan kuadran")
col_kq_cards, col_kq_chart = st.columns([1, 1.5], gap="medium")

with col_kq_cards:
    render_ringkasan_kuadran(df)

with col_kq_chart:
    st.plotly_chart(chart_kuadran_matrix(df),
                    use_container_width=True, key="kuadran_ringkasan")

# ── 8b. Ringkasan Skala Prioritas ─────────────────────────────────────────────
render_section_header("Ringkasan skala prioritas")
col_sp_cards, col_sp_chart = st.columns([1, 2], gap="medium")

with col_sp_cards:
    render_ringkasan_prioritas(df)

with col_sp_chart:
    st.plotly_chart(chart_prioritas(df),
                    use_container_width=True, key="prioritas_ringkasan")

# ── 9. Segmen prioritas ───────────────────────────────────────────────────────
render_section_header("Daftar segmen prioritas",
                      "KC dan KCP yang masuk segmen prioritas pengisian")
render_segmen_table(df)

# ── 10. Distribusi ────────────────────────────────────────────────────────────
render_section_header("Distribusi & segmentasi", f"{len(df)} cabang")
c1, c2 = st.columns(2, gap="medium")
with c1:
    st.caption("Segmentasi prioritas")
    st.plotly_chart(chart_segmentasi(df),
                    use_container_width=True, key="segmentasi_dist")
with c2:
    st.caption("Kekosongan per region")
    st.plotly_chart(chart_per_region(df),
                    use_container_width=True, key="per_region")

# ── 11. Durasi KC | KCP ───────────────────────────────────────────────────────
n_kc  = len(df[df["UKO"] == "KC"])  if not df.empty else 0
n_kcp = len(df[df["UKO"] == "KCP"]) if not df.empty else 0

render_section_header(
    "Analisis durasi kekosongan",
    "Terlama → dalam durasi sama: Prioritas 1 di atas",
)
col_kc, col_kcp = st.columns(2, gap="medium")
with col_kc:
    st.caption(f"Kantor Cabang (KC) — {n_kc} cabang")
    st.plotly_chart(chart_durasi_kc(df),
                    use_container_width=True, key="durasi_kc")
with col_kcp:
    st.caption(f"Kantor Cabang Pembantu (KCP) — {n_kcp} cabang")
    st.plotly_chart(chart_durasi_kcp(df),
                    use_container_width=True, key="durasi_kcp")

# ── 12. Detail tabel ──────────────────────────────────────────────────────────
render_section_header("Detail cabang kosong", f"{len(df)} baris")
render_table(df)

# ── 13. Export ────────────────────────────────────────────────────────────────
render_section_header("Export laporan")
render_export_bar(df, kpis)

# ── 14. Footer ────────────────────────────────────────────────────────────────
st.markdown(
    f"""<div class="bri-footer" role="contentinfo">
      <span>Dashboard Prioritas Pengisian UKO &nbsp;·&nbsp; Data per {tanggal}</span>
      <span>Streamlit &amp; Plotly &nbsp;·&nbsp; BRI 2026</span>
    </div>""",
    unsafe_allow_html=True,
)
