# ─────────────────────────────────────────────────────────────────────────────
# components/sidebar.py — Redesigned sidebar filter
# Clean, white, minimal — no red chip tags, uses proper toggle buttons
# ─────────────────────────────────────────────────────────────────────────────

import io
import streamlit as st
import pandas as pd
from utils.tokens import (
    BRI_NUSANTARA, BRI_TINT, BRI_CAKRAWALA,
    PRIORITAS_COLOR, GRAY_100, GRAY_200, GRAY_400, GRAY_600, GRAY_900, WHITE,
)

# Inject sidebar-specific CSS once
_SIDEBAR_CSS = f"""
<style>
/* ── Sidebar base ── */
[data-testid="stSidebar"] {{
    background: {WHITE};
    border-right: 0.5px solid {GRAY_200};
    min-width: 260px !important;
    max-width: 260px !important;
}}
[data-testid="stSidebar"] > div:first-child {{
    padding: 1rem 1rem 2rem;
}}

/* ── Filter section label ── */
.filter-section-label {{
    font-size: 10px;
    font-weight: 500;
    text-transform: uppercase;
    letter-spacing: .07em;
    color: {GRAY_400};
    margin: 1rem 0 6px;
}}

/* ── Toggle chip group ── */
.chip-group {{
    display: flex;
    flex-wrap: wrap;
    gap: 5px;
    margin-bottom: 4px;
}}
.chip {{
    display: inline-flex;
    align-items: center;
    padding: 4px 10px;
    border-radius: 99px;
    font-size: 12px;
    font-weight: 400;
    border: 0.5px solid {GRAY_200};
    background: {GRAY_100};
    color: {GRAY_600};
    cursor: pointer;
    white-space: nowrap;
    transition: background .12s, color .12s;
}}
.chip.active {{
    background: {BRI_TINT};
    color: {BRI_NUSANTARA};
    border-color: {BRI_CAKRAWALA};
    font-weight: 500;
}}
.chip.danger-active {{
    background: #FEF2F2;
    color: #C0392B;
    border-color: #C0392B;
    font-weight: 500;
}}
.chip.warn-active {{
    background: #FEF3D9;
    color: #D4801A;
    border-color: #D4801A;
    font-weight: 500;
}}
.chip.success-active {{
    background: #EBF5E1;
    color: #27AE60;
    border-color: #27AE60;
    font-weight: 500;
}}

/* ── Streamlit multiselect overrides ── */
[data-testid="stSidebar"] [data-testid="stMultiSelect"] span[data-baseweb="tag"] {{
    background-color: {BRI_TINT} !important;
    color: {BRI_NUSANTARA} !important;
    border: 0.5px solid {BRI_CAKRAWALA} !important;
    border-radius: 99px !important;
    font-size: 11px !important;
    font-weight: 500 !important;
}}
[data-testid="stSidebar"] [data-testid="stMultiSelect"] span[data-baseweb="tag"] svg {{
    fill: {BRI_NUSANTARA} !important;
}}
[data-testid="stSidebar"] [data-testid="stMultiSelect"] [data-baseweb="select"] > div {{
    border-color: {GRAY_200} !important;
    border-radius: 6px !important;
    background: {WHITE} !important;
    min-height: 36px !important;
}}
[data-testid="stSidebar"] [data-testid="stMultiSelect"] [data-baseweb="select"] > div:focus-within {{
    border-color: {BRI_NUSANTARA} !important;
    box-shadow: 0 0 0 2px {BRI_TINT} !important;
}}
[data-testid="stSidebar"] label {{
    font-size: 11px !important;
    font-weight: 500 !important;
    color: {GRAY_600} !important;
    text-transform: uppercase !important;
    letter-spacing: .05em !important;
}}

/* ── Sidebar button ── */
[data-testid="stSidebar"] .stButton > button {{
    background: transparent !important;
    border: 0.5px solid {GRAY_200} !important;
    color: {GRAY_600} !important;
    border-radius: 6px !important;
    font-size: 12px !important;
    font-weight: 400 !important;
    padding: 6px 12px !important;
    width: 100% !important;
}}
[data-testid="stSidebar"] .stButton > button:hover {{
    border-color: {BRI_NUSANTARA} !important;
    color: {BRI_NUSANTARA} !important;
}}

/* ── Divider ── */
[data-testid="stSidebar"] hr {{
    border-color: {GRAY_200} !important;
    margin: .75rem 0 !important;
}}
</style>
"""


def _section(label: str) -> None:
    st.markdown(f'<div class="filter-section-label">{label}</div>',
                unsafe_allow_html=True)


def render_sidebar(df_full: pd.DataFrame) -> dict:
    # Inject CSS once
    st.markdown(_SIDEBAR_CSS, unsafe_allow_html=True)

    with st.sidebar:
        # ── Brand header ──────────────────────────────────────────────────────
        st.markdown(
            f"""
            <div style="display:flex;align-items:center;gap:10px;
                        padding:4px 0 14px;border-bottom:.5px solid {GRAY_200}">
              <div style="width:34px;height:34px;border-radius:8px;
                          background:{BRI_NUSANTARA};display:flex;
                          align-items:center;justify-content:center;
                          font-size:18px;flex-shrink:0">&#127981;</div>
              <div>
                <div style="font-size:13px;font-weight:500;
                            color:{GRAY_900};line-height:1.2">Prioritas Pengisian UKO</div>
                <div style="font-size:11px;color:{GRAY_400}">
                  Prioritas Pengisian UKO</div>
              </div>
            </div>
            """,
            unsafe_allow_html=True,
        )

        # ── Upload ────────────────────────────────────────────────────────────
        st.markdown(
            f'<div style="margin:.875rem 0 6px;font-size:10px;font-weight:500;'
            f'text-transform:uppercase;letter-spacing:.07em;'
            f'color:{GRAY_400}">Sumber data</div>',
            unsafe_allow_html=True,
        )
        uploaded = st.file_uploader(
            "Ganti file Excel",
            type=["xlsx"],
            label_visibility="collapsed",
            help="Upload file Excel untuk mengganti data default",
        )
        uploaded_source = io.BytesIO(uploaded.read()) if uploaded else None
        st.markdown(
            f'<div style="font-size:11px;color:{GRAY_400};margin-bottom:.5rem">'
            f'Tanggal dari nama file Excel</div>',
            unsafe_allow_html=True,
        )
        st.divider()

        # ── Filter: Tipe UKO ─────────────────────────────────────────────────
        _section("Tipe UKO")
        uko_opts = sorted(df_full["UKO"].dropna().unique().tolist())
        sel_uko = st.multiselect(
            "Tipe UKO",
            options=uko_opts,
            default=uko_opts,
            label_visibility="collapsed",
            help="KC = Kantor Cabang · KCP = Kantor Cabang Pembantu",
        )

        # ── Filter: Region ───────────────────────────────────────────────────
        _section("Region / RO")
        region_opts = sorted(df_full["RO"].dropna().unique().tolist())
        sel_region = st.multiselect(
            "Region",
            options=region_opts,
            default=region_opts,
            label_visibility="collapsed",
        )

        # ── Filter: Prioritas — custom colored chips ──────────────────────────
        _section("Skala Prioritas")
        p_opts   = [1, 2, 3, 4]
        p_labels = {
            1: "Prioritas 1 – Sangat Mendesak",
            2: "Prioritas 2 – Mendesak",
            3: "Prioritas 3 – Normal",
            4: "Prioritas 4 – Rendah",
        }
        p_colors = {
            1: ("danger-active",  "🔴"),
            2: ("warn-active",    "🟡"),
            3: ("active",         "🔵"),
            4: ("success-active", "🟢"),
        }
        sel_prioritas = st.multiselect(
            "Prioritas",
            options=p_opts,
            default=p_opts,
            format_func=lambda x: p_labels[x],
            label_visibility="collapsed",
        )

        # Show active chips as colored pills (read-only visual)
        if sel_prioritas:
            chips = "".join(
                f'<span class="chip {p_colors[p][0]}">'
                f'{p_colors[p][1]} {p_labels[p]}</span>'
                for p in sorted(sel_prioritas)
            )
            st.markdown(
                f'<div class="chip-group" style="margin-top:4px">{chips}</div>',
                unsafe_allow_html=True,
            )

        # ── Filter: Kuadran ──────────────────────────────────────────────────
        _section("Kuadran KPI")
        k_opts  = sorted(df_full["Kuadran"].dropna().unique().tolist())
        k_desc  = {"A": "KPI tinggi", "B": "KPI sedang",
                   "C": "KPI rendah", "D": "KPI sangat rendah"}
        sel_kuadran = st.multiselect(
            "Kuadran",
            options=k_opts,
            default=k_opts,
            format_func=lambda x: f"{x} — {k_desc.get(x, '')}",
            label_visibility="collapsed",
            help="A=KPI tinggi · B=sedang · C=rendah · D=sangat rendah",
        )

        st.divider()

        # ── Active filter summary ─────────────────────────────────────────────
        total_filtered = len(df_full[
            df_full["UKO"].isin(sel_uko or []) &
            df_full["RO"].isin(sel_region or []) &
            df_full["Skala Prioritas"].isin(sel_prioritas or []) &
            df_full["Kuadran"].isin(sel_kuadran or [])
        ])
        st.markdown(
            f"""
            <div style="background:{BRI_TINT};border-radius:6px;
                        padding:8px 10px;margin-bottom:.75rem">
              <div style="font-size:10px;color:{BRI_NUSANTARA};font-weight:500;
                          text-transform:uppercase;letter-spacing:.06em;
                          margin-bottom:2px">Filter aktif</div>
              <div style="font-size:20px;font-weight:500;
                          color:{BRI_NUSANTARA};line-height:1">
                {total_filtered}
                <span style="font-size:12px;font-weight:400;
                             color:{BRI_CAKRAWALA}">cabang ditampilkan</span>
              </div>
            </div>
            """,
            unsafe_allow_html=True,
        )

        if st.button("↺  Reset semua filter", use_container_width=True):
            st.rerun()

        st.markdown(
            f'<div style="font-size:11px;color:{GRAY_400};'
            f'margin-top:.5rem;text-align:center">Tanggal dari nama file Excel</div>',
            unsafe_allow_html=True,
        )

    return dict(
        uploaded_source=uploaded_source,
        uko=sel_uko or uko_opts,
        regions=sel_region or region_opts,
        prioritas=sel_prioritas or p_opts,
        kuadran=sel_kuadran or k_opts,
    )
