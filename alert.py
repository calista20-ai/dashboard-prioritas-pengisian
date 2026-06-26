import streamlit as st
import pandas as pd

def render_alert(df: pd.DataFrame) -> None:
    p1 = df[df["Skala Prioritas"] == 1]
    if p1.empty:
        return
    count = len(p1)
    top   = p1.nlargest(2, "Durasi Kekosongan")
    items = " · ".join(
        f"{r['Nama UKO']} kosong {int(r['Durasi Kekosongan'])} minggu"
        for _, r in top.iterrows()
    )
    st.markdown(
        f'<div class="bri-alert" role="alert" aria-live="polite">'
        f'<span class="bri-alert-icon" aria-hidden="true">&#9888;</span>'
        f'<div><div class="bri-alert-title">{count} cabang Prioritas 1 belum terisi</div>'
        f'<div class="bri-alert-sub">{items}</div></div></div>',
        unsafe_allow_html=True,
    )
