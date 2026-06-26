import pandas as pd
import streamlit as st
from utils.tokens import COLOR_DANGER, COLOR_WARNING, BRI_NUSANTARA, COLOR_SUCCESS, GRAY_600

def render_insights(df: pd.DataFrame) -> None:
    if df.empty:
        return
    total   = len(df)
    p1_n    = len(df[df["Skala Prioritas"] == 1])
    kd_n    = len(df[df["Kuadran"] == "D"])
    avg_kpi = df["KPI %"].mean()
    avg_dur = df["Durasi Kekosongan"].mean()
    long_v  = len(df[df["Durasi Kekosongan"] >= 3])
    top     = df.nlargest(1, "Durasi Kekosongan").iloc[0]
    above   = len(df[df["KPI %"] >= 100])
    below   = total - above

    p1_pct  = round(p1_n / total * 100) if total else 0
    kd_pct  = round(kd_n / total * 100) if total else 0

    tone1   = "red" if p1_pct >= 25 else "orange" if p1_pct > 0 else "blue"
    tone3   = "orange" if avg_kpi >= 90 else "red"

    cards = [
        ("red",    "ti-alert-triangle", "Tingkat kritis",
         f"<b>{p1_n} dari {total} cabang ({p1_pct}%)</b> berstatus Prioritas 1 — perlu perhatian segera."),
        ("red",    "ti-clock",          "Kekosongan terlama",
         f"<b>{top['Nama UKO']}</b> kosong selama <b>{int(top['Durasi Kekosongan'])} minggu</b>"
         f" — berisiko menurunkan KPI cabang secara signifikan."),
        (tone3,    "ti-chart-bar",      "Pencapaian KPI",
         f"Rata-rata KPI <b>{avg_kpi:.1f}%</b>. {above} cabang melampaui target 100%, "
         f"namun {below} masih di bawah target."),
        ("red",    "ti-arrow-down-right","Kuadran D",
         f"<b>{kd_n} cabang ({kd_pct}%)</b> di Kuadran D — pengisian pimpinan paling mendesak "
         f"karena berdampak langsung pada performa."),
        ("orange", "ti-calendar",        "Rata-rata durasi",
         f"Rata-rata kekosongan: <b>{avg_dur:.1f} minggu</b>. "
         f"{long_v} cabang sudah kosong ≥3 minggu."),
    ]

    # 2-column grid
    c1, c2 = st.columns(2, gap="medium")
    cols = [c1, c2]
    for i, (tone, icon, title, body) in enumerate(cards):
        with cols[i % 2]:
            st.markdown(
                f'<div class="insight-card {tone}" role="note">'
                f'<div class="insight-label">'
                f'<i class="ti {icon}" aria-hidden="true"></i> {title}</div>'
                f'<div class="insight-body">{body}</div></div>',
                unsafe_allow_html=True,
            )
