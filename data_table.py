import io
import pandas as pd
import streamlit as st
from utils.tokens import PRIORITAS_COLOR, PRIORITAS_BG, KUADRAN_COLOR, KUADRAN_BG, COLOR_DANGER, DURASI_CRITICAL

DISPLAY_COLS = ["Skala Prioritas","UKO","Nama UKO","RO","Durasi Kekosongan","KPI %","Kuadran"]
SORT_OPTIONS = ["Skala Prioritas","Durasi Kekosongan","KPI %","Nama UKO"]

def _sty_p(val):
    try: bg=PRIORITAS_BG.get(int(val),""); c=PRIORITAS_COLOR.get(int(val),"")
    except: return ""
    return f"background:{bg};color:{c};font-weight:500"

def _sty_k(val):
    bg=KUADRAN_BG.get(str(val),""); c=KUADRAN_COLOR.get(str(val),"")
    return f"background:{bg};color:{c};font-weight:500"

def _sty_d(val):
    try:
        if float(str(val).replace(" mgg","").replace(" minggu","")) >= DURASI_CRITICAL:
            return f"color:{COLOR_DANGER};font-weight:500"
    except: pass
    return ""

def render_table(df: pd.DataFrame) -> None:
    if df.empty:
        st.markdown(
            '<div style="text-align:center;padding:2.5rem;'
            'background:#F1F3F4;border-radius:10px;margin-top:.5rem">'
            '<div style="font-size:28px;margin-bottom:8px">📭</div>'
            '<div style="font-size:14px;font-weight:500;color:#202124;margin-bottom:4px">'
            'Tidak ada data</div>'
            '<div style="font-size:12px;color:#5F6368">'
            'Coba perluas pilihan filter di sidebar.</div></div>',
            unsafe_allow_html=True,
        )
        return

    c1, c2, c3 = st.columns([2,1,1])
    with c1:
        sort_col = st.selectbox("Urutkan berdasarkan", SORT_OPTIONS, index=0)
    with c2:
        asc = st.radio("Urutan", ["Naik ↑","Turun ↓"], horizontal=True) == "Naik ↑"
    with c3:
        st.markdown("<div style='height:28px'></div>", unsafe_allow_html=True)
        buf = io.BytesIO()
        with pd.ExcelWriter(buf, engine="openpyxl") as w:
            df[df["UKO"]=="KC"].to_excel(w, sheet_name="KC", index=False)
            df[df["UKO"]=="KCP"].to_excel(w, sheet_name="KCP", index=False)
        buf.seek(0)
        st.download_button(
            "Export .xlsx", data=buf,
            file_name="kekosongan_cabang_bri.xlsx",
            mime="application/vnd.openxmlformats-officedocument.spreadsheetml.sheet",
            help="Download data KC dan KCP dalam sheet terpisah",
        )

    tbl = (df[DISPLAY_COLS].sort_values(sort_col, ascending=asc)
             .reset_index(drop=True))
    tbl.index += 1
    styled = (
        tbl.style
        .map(_sty_p, subset=["Skala Prioritas"])
        .map(_sty_k, subset=["Kuadran"])
        .map(_sty_d, subset=["Durasi Kekosongan"])
        .format({"KPI %":"{:.1f}%","Durasi Kekosongan":"{:.0f} mgg"})
        .set_table_attributes('aria-label="Tabel detail cabang kosong"')
    )
    st.dataframe(styled, use_container_width=True, height=400)
