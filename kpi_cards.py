import streamlit as st

def _card(variant, label, value, sub):
    return (f'<div class="kpi-card {variant}" role="figure" aria-label="{label}: {value}">'
            f'<div class="kpi-label">{label}</div>'
            f'<div class="kpi-value">{value}</div>'
            f'<div class="kpi-sub">{sub}</div></div>')

def render_kpi_cards(kpis: dict) -> None:
    dur = f"{kpis['max_durasi']} mgg" if kpis["total"] > 0 else "—"
    html = "".join([
        _card("info",   "Total Kosong",   kpis["total"],    "KC + KCP"),
        _card("info",   "KC Kosong",      kpis["total_kc"], "Kantor Cabang"),
        _card("info",   "KCP Kosong",     kpis["total_kcp"],"Kantor Cabang Pembantu"),
        _card("danger", "Prioritas 1",    kpis["p1"],       "Sangat mendesak"),
        _card("danger", "Durasi Terlama", dur,              kpis["max_durasi_nm"]),
    ])
    st.markdown(
        f'<div class="kpi-grid" role="region" aria-label="Ringkasan KPI">{html}</div>',
        unsafe_allow_html=True,
    )
