# ─────────────────────────────────────────────────────────────────────────────
# utils/styles.py — Global CSS, injected once at boot
# All values from tokens. No hardcoded colors anywhere else.
# ─────────────────────────────────────────────────────────────────────────────
from utils.tokens import *

GLOBAL_CSS = f"""
<style>
/* ── Reset ── */
*,*::before,*::after{{box-sizing:border-box}}

/* ── Page ── */
.stApp{{background:{GRAY_100}}}
.main .block-container{{
  padding-top:1.25rem;padding-bottom:2rem;
  max-width:1400px;
}}

/* ── Sidebar ── */
[data-testid="stSidebar"]{{
  background:{WHITE};
  border-right:.5px solid {GRAY_200};
}}
[data-testid="stSidebar"] [data-testid="stMultiSelect"] span[data-baseweb="tag"]{{
  background:{BRI_TINT}!important;
  color:{BRI_NUSANTARA}!important;
  border:.5px solid {BRI_CAKRAWALA}!important;
  border-radius:99px!important;
  font-size:12px!important;
}}
[data-testid="stSidebar"] [data-testid="stMultiSelect"] span[data-baseweb="tag"] svg{{
  fill:{BRI_NUSANTARA}!important;
}}
[data-testid="stSidebar"] label{{
  font-size:11px!important;
  font-weight:500!important;
  color:{GRAY_600}!important;
  text-transform:uppercase!important;
  letter-spacing:.05em!important;
}}
[data-testid="stSidebar"] .stButton>button{{
  background:transparent!important;
  border:.5px solid {GRAY_200}!important;
  color:{GRAY_600}!important;
  border-radius:{RADIUS['md']}!important;
  font-size:12px!important;
  width:100%!important;
}}
[data-testid="stSidebar"] .stButton>button:hover{{
  border-color:{BRI_NUSANTARA}!important;
  color:{BRI_NUSANTARA}!important;
}}

/* ── Hero ── */
.page-hero{{
  background:{BRI_NUSANTARA};
  border-radius:{RADIUS['xl']};
  padding:22px 28px;
  margin-bottom:1.25rem;
  display:flex;
  align-items:center;
  justify-content:space-between;
  gap:20px;
}}
.page-hero-badge{{
  font-size:11px;font-weight:500;
  letter-spacing:.1em;text-transform:uppercase;
  color:rgba(255,255,255,.65);margin-bottom:5px;
}}
.page-hero-title{{
  font-size:24px;font-weight:500;
  color:{WHITE};line-height:1.2;margin-bottom:4px;
}}
.page-hero-sub{{font-size:13px;color:rgba(255,255,255,.7);}}
.page-hero-right{{display:flex;gap:10px;flex-shrink:0;}}
.hero-stat{{
  background:rgba(255,255,255,.15);
  border-radius:{RADIUS['lg']};
  padding:10px 16px;text-align:center;min-width:82px;
}}
.hero-stat-val{{font-size:22px;font-weight:500;color:{WHITE};line-height:1;}}
.hero-stat-val.red{{color:#FFB3B3;}}
.hero-stat-lbl{{font-size:10px;color:rgba(255,255,255,.7);margin-top:3px;}}

/* ── Alert ── */
.bri-alert{{
  background:{COLOR_DANGER_BG};
  border-left:3px solid {COLOR_DANGER};
  border-radius:0 {RADIUS['md']} {RADIUS['md']} 0;
  padding:11px 16px;
  display:flex;align-items:flex-start;gap:10px;
  margin-bottom:1.25rem;
}}
.bri-alert-icon{{font-size:18px;color:{COLOR_DANGER};flex-shrink:0;margin-top:1px;}}
.bri-alert-title{{font-size:14px;font-weight:500;color:{COLOR_DANGER};margin-bottom:2px;}}
.bri-alert-sub{{font-size:12px;color:{COLOR_DANGER};opacity:.85;line-height:1.5;}}

/* ── KPI grid ── */
.kpi-grid{{
  display:grid;
  grid-template-columns:repeat(5,1fr);
  gap:10px;
  margin-bottom:1.25rem;
}}
.kpi-card{{
  background:{WHITE};
  border:.5px solid {GRAY_200};
  border-radius:{RADIUS['lg']};
  padding:14px 14px 12px;
  position:relative;overflow:hidden;
}}
.kpi-card::before{{
  content:"";position:absolute;
  top:0;left:0;right:0;height:3px;
  border-radius:{RADIUS['lg']} {RADIUS['lg']} 0 0;
}}
.kpi-card.danger::before  {{background:{COLOR_DANGER};}}
.kpi-card.info::before    {{background:{BRI_NUSANTARA};}}
.kpi-card.success::before {{background:{COLOR_SUCCESS};}}
.kpi-card.warning::before {{background:{COLOR_WARNING};}}
.kpi-label{{
  font-size:11px;font-weight:500;color:{GRAY_600};
  margin-bottom:6px;text-transform:uppercase;letter-spacing:.05em;
}}
.kpi-value{{
  font-size:28px;font-weight:500;line-height:1;margin-bottom:4px;
}}
.kpi-card.danger  .kpi-value{{color:{COLOR_DANGER};}}
.kpi-card.info    .kpi-value{{color:{BRI_NUSANTARA};}}
.kpi-card.success .kpi-value{{color:{COLOR_SUCCESS};}}
.kpi-card.warning .kpi-value{{color:{COLOR_WARNING};}}
.kpi-sub{{font-size:11px;color:{GRAY_400};line-height:1.3;}}

/* ── Section header ── */
.section-header{{
  display:flex;align-items:center;gap:8px;
  margin:1.5rem 0 .875rem;
  padding-bottom:8px;
  border-bottom:.5px solid {GRAY_200};
}}
.section-header-dot{{
  width:3px;height:16px;
  background:{BRI_NUSANTARA};border-radius:99px;flex-shrink:0;
}}
.section-header-text{{font-size:14px;font-weight:500;color:{GRAY_900};flex:1;}}
.section-header-meta{{font-size:12px;color:{GRAY_400};}}

/* ── Insight cards ── */
.insight-card{{
  border-radius:{RADIUS['md']};
  padding:12px 14px;
  border-left:3px solid;
  border-radius:0 {RADIUS['md']} {RADIUS['md']} 0;
  margin-bottom:6px;
}}
.insight-card.red  {{background:{COLOR_DANGER_BG}; border-color:{COLOR_DANGER};}}
.insight-card.orange{{background:{COLOR_WARNING_BG};border-color:{COLOR_WARNING};}}
.insight-card.blue {{background:{BRI_TINT};        border-color:{BRI_NUSANTARA};}}
.insight-label{{
  font-size:10px;font-weight:500;
  text-transform:uppercase;letter-spacing:.07em;margin-bottom:4px;
}}
.insight-card.red  .insight-label{{color:{COLOR_DANGER};}}
.insight-card.orange .insight-label{{color:{COLOR_WARNING};}}
.insight-card.blue .insight-label{{color:{BRI_NUSANTARA};}}
.insight-body{{font-size:12px;color:{GRAY_600};line-height:1.55;}}
.insight-body b{{color:{GRAY_900};font-weight:500;}}

/* ── Ringkasan card ── */
.ring-card{{
  background:{WHITE};
  border:.5px solid {GRAY_200};
  border-radius:{RADIUS['lg']};
  overflow:hidden;
}}
.ring-hdr{{
  padding:10px 14px;
  border-bottom:.5px solid {GRAY_200};
  font-size:13px;font-weight:500;color:{GRAY_900};
  display:flex;align-items:center;gap:6px;
}}
.ring-body{{padding:10px 14px;}}
.ring-grid{{display:grid;grid-template-columns:1fr 1fr;gap:6px;}}
.ring-item{{border-radius:{RADIUS['md']};padding:10px 12px;}}
.ring-item.a{{background:{COLOR_SUCCESS_BG};}}
.ring-item.b{{background:{BRI_TINT};}}
.ring-item.c{{background:{COLOR_WARNING_BG};}}
.ring-item.d{{background:{COLOR_DANGER_BG};}}
.ring-item-lbl{{font-size:10px;font-weight:500;text-transform:uppercase;letter-spacing:.05em;margin-bottom:3px;}}
.ring-item.a .ring-item-lbl{{color:#3B6D11;}}
.ring-item.b .ring-item-lbl{{color:#185FA5;}}
.ring-item.c .ring-item-lbl{{color:#854F0B;}}
.ring-item.d .ring-item-lbl{{color:#991B1B;}}
.ring-item-val{{font-size:26px;font-weight:500;line-height:1;}}
.ring-item.a .ring-item-val{{color:{COLOR_SUCCESS};}}
.ring-item.b .ring-item-val{{color:{BRI_NUSANTARA};}}
.ring-item.c .ring-item-val{{color:{COLOR_WARNING};}}
.ring-item.d .ring-item-val{{color:{COLOR_DANGER};}}
.ring-item-sub{{font-size:10px;margin-top:2px;}}
.ring-item.a .ring-item-sub{{color:#3B6D11;}}
.ring-item.b .ring-item-sub{{color:#185FA5;}}
.ring-item.c .ring-item-sub{{color:#854F0B;}}
.ring-item.d .ring-item-sub{{color:#991B1B;}}

/* ── Segmen table ── */
.segmen-table{{width:100%;border-collapse:collapse;font-size:13px;}}
.segmen-table th{{
  background:{BRI_NUSANTARA};color:{WHITE};
  padding:9px 12px;text-align:left;
  font-size:11px;font-weight:500;
  text-transform:uppercase;letter-spacing:.05em;
}}
.segmen-table td{{
  padding:9px 12px;
  border-bottom:.5px solid {GRAY_200};
  color:{GRAY_900};vertical-align:middle;
}}
.segmen-table tr.p1-row td{{background:{COLOR_DANGER_BG};}}
.segmen-table tr:hover td{{background:{BRI_TINT};}}
.segmen-table tr:last-child td{{border-bottom:none;}}

/* ── Badge ── */
.badge{{
  display:inline-flex;align-items:center;gap:3px;
  padding:3px 9px;border-radius:99px;
  font-size:11px;font-weight:500;white-space:nowrap;
}}
.badge-p1{{background:{COLOR_DANGER_BG};color:{COLOR_DANGER};}}
.badge-p2{{background:{COLOR_WARNING_BG};color:{COLOR_WARNING};}}
.badge-p3{{background:{BRI_TINT};color:{BRI_NUSANTARA};}}
.badge-p4{{background:{COLOR_SUCCESS_BG};color:{COLOR_SUCCESS};}}
.badge-qa{{background:{COLOR_SUCCESS_BG};color:#3B6D11;}}
.badge-qb{{background:{BRI_TINT};color:#185FA5;}}
.badge-qc{{background:{COLOR_WARNING_BG};color:#854F0B;}}
.badge-qd{{background:{COLOR_DANGER_BG};color:#991B1B;}}

/* ── Chart card ── */
.chart-card{{
  background:{WHITE};
  border:.5px solid {GRAY_200};
  border-radius:{RADIUS['lg']};
  padding:14px 16px;
}}

/* ── Durasi card ── */
.durasi-card-hdr{{
  font-size:12px;font-weight:500;color:{GRAY_900};
  margin-bottom:10px;padding-bottom:8px;
  border-bottom:.5px solid {GRAY_200};
  display:flex;align-items:center;justify-content:space-between;
}}
.durasi-count{{font-size:11px;color:{GRAY_400};}}

/* ── Download button ── */
.stDownloadButton>button{{
  background:{BRI_NUSANTARA}!important;
  color:{WHITE}!important;
  border:none!important;
  border-radius:{RADIUS['md']}!important;
  font-size:13px!important;
  font-weight:500!important;
  padding:8px 16px!important;
}}
.stDownloadButton>button:hover{{background:{BRI_CAKRAWALA}!important;}}

/* ── Responsive ── */
@media(max-width:960px){{
  .kpi-grid{{grid-template-columns:repeat(3,1fr);}}
  .page-hero{{flex-direction:column;align-items:flex-start;}}
  .page-hero-right{{flex-wrap:wrap;}}
}}
@media(max-width:600px){{
  .kpi-grid{{grid-template-columns:repeat(2,1fr);}}
}}

/* ── Footer ── */
.bri-footer{{
  display:flex;align-items:center;justify-content:space-between;
  padding:12px 0 4px;
  border-top:.5px solid {GRAY_200};
  margin-top:1.5rem;
  font-size:12px;color:{GRAY_400};
}}
</style>
"""

def inject_styles():
    import streamlit as st
    st.markdown(GLOBAL_CSS, unsafe_allow_html=True)
