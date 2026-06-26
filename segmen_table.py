# ─────────────────────────────────────────────────────────────────────────────
# components/segmen_table.py — Daftar Segmen Prioritas
# ─────────────────────────────────────────────────────────────────────────────
import pandas as pd
import streamlit as st
from utils.tokens import (
    PRIORITAS_COLOR, PRIORITAS_BG,
    KUADRAN_COLOR, KUADRAN_BG, KUADRAN_TEXT,
    COLOR_DANGER, GRAY_600, GRAY_900,
)

def render_segmen_table(df: pd.DataFrame) -> None:
    if df.empty:
        st.info("Tidak ada data dengan filter aktif.")
        return

    segmen = (
        df[df["Segmentasi prioritas"] == "Ya"]
        [[  "UKO","Nama UKO","RO",
            "Durasi Kekosongan","KPI %","Kuadran","Skala Prioritas"]]
        .sort_values(["Skala Prioritas","Durasi Kekosongan"],
                     ascending=[True, False])
        .reset_index(drop=True)
    )

    if segmen.empty:
        st.info("Tidak ada cabang dalam segmen prioritas dengan filter aktif.")
        return

    rows = ""
    for _, row in segmen.iterrows():
        p   = int(row["Skala Prioritas"]) if pd.notna(row["Skala Prioritas"]) else 3
        dur = int(row["Durasi Kekosongan"]) if pd.notna(row["Durasi Kekosongan"]) else 0
        k   = str(row["Kuadran"])
        p1_cls = "p1-row" if p == 1 else ""
        dur_style = f"color:{COLOR_DANGER};font-weight:500" if dur >= 3 else ""

        rows += (
            f'<tr class="{p1_cls}">'
            f'<td style="font-weight:500;color:{PRIORITAS_COLOR.get(p,GRAY_900)}">'
            f'{row["Nama UKO"]}</td>'
            f'<td><span style="font-size:11px;background:#E8EAED;'
            f'padding:2px 7px;border-radius:4px">{row["UKO"]}</span></td>'
            f'<td style="color:{GRAY_600};font-size:12px">{row["RO"]}</td>'
            f'<td style="{dur_style}">{dur} mgg</td>'
            f'<td style="color:{GRAY_600}">{row["KPI %"]:.1f}%</td>'
            f'<td><span class="badge badge-q{k.lower()}">{k}</span></td>'
            f'<td><span class="badge badge-p{p}">Prioritas {p}</span></td>'
            f'</tr>'
        )

    st.markdown(
        f'<div style="overflow-x:auto">'
        f'<table class="segmen-table" aria-label="Daftar cabang segmen prioritas">'
        f'<thead><tr>'
        f'<th>Nama cabang</th><th>Tipe</th><th>Region</th>'
        f'<th>Durasi</th><th>KPI %</th><th>Kuadran</th><th>Prioritas</th>'
        f'</tr></thead><tbody>{rows}</tbody></table></div>',
        unsafe_allow_html=True,
    )
    st.caption(f"{len(segmen)} cabang masuk segmen prioritas")
