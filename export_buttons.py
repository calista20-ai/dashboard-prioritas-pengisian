import io
import importlib.util
import pandas as pd
import streamlit as st
from utils.tokens import BRI_NUSANTARA, BRI_CAKRAWALA, GRAY_200, GRAY_600

_CSS = f"""<style>
.stDownloadButton > button {{
    background: white !important;
    border: .5px solid {GRAY_200} !important;
    color: {GRAY_600} !important;
    border-radius: 6px !important;
    font-size: 12px !important;
    font-weight: 500 !important;
    padding: 7px 14px !important;
}}
.stDownloadButton > button:hover {{
    border-color: {BRI_NUSANTARA} !important;
    color: {BRI_NUSANTARA} !important;
}}
</style>"""


def _load_module(name, relpath):
    """Load a component module by file path, bypassing __init__ imports."""
    import os
    base = os.path.dirname(os.path.abspath(__file__))
    path = os.path.join(base, relpath)
    spec = importlib.util.spec_from_file_location(name, path)
    mod  = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    return mod


def render_export_bar(df: pd.DataFrame, kpis: dict) -> None:
    st.markdown(_CSS, unsafe_allow_html=True)

    st.markdown(
        f'<div style="font-size:11px;font-weight:500;text-transform:uppercase;'
        f'letter-spacing:.07em;color:{GRAY_600};margin-bottom:8px">'
        f'Unduh laporan</div>',
        unsafe_allow_html=True,
    )

    col_ppt, col_pdf, col_xl, col_info = st.columns([1, 1, 1, 3])

    # ── PowerPoint ────────────────────────────────────────────────────────────
    with col_ppt:
        try:
            mod   = _load_module("export_ppt", "export_ppt.py")
            data  = mod.build_pptx(df, kpis)
            st.download_button(
                label="⬇ PowerPoint",
                data=data,
                file_name="kekosongan_cabang_bri.pptx",
                mime="application/vnd.openxmlformats-officedocument"
                     ".presentationml.presentation",
                help="5 slide: Cover, Prioritas, Region, Durasi, Tabel P1&P2",
                use_container_width=True,
            )
        except Exception as e:
            st.error(f"PPT error: {e}")

    # ── PDF ───────────────────────────────────────────────────────────────────
    with col_pdf:
        try:
            mod  = _load_module("export_pdf", "export_pdf.py")
            data = mod.build_pdf(df, kpis)
            st.download_button(
                label="⬇ PDF",
                data=data,
                file_name="kekosongan_cabang_bri.pdf",
                mime="application/pdf",
                help="2 halaman landscape A4: KPI, Prioritas, Region, Tabel Detail",
                use_container_width=True,
            )
        except Exception as e:
            st.error(f"PDF error: {e}")

    # ── Excel ─────────────────────────────────────────────────────────────────
    with col_xl:
        try:
            buf = io.BytesIO()
            with pd.ExcelWriter(buf, engine="openpyxl") as writer:
                df[df["UKO"] == "KC"].to_excel(
                    writer, sheet_name="KC", index=False)
                df[df["UKO"] == "KCP"].to_excel(
                    writer, sheet_name="KCP", index=False)
            buf.seek(0)
            st.download_button(
                label="⬇ Excel",
                data=buf,
                file_name="kekosongan_cabang_bri.xlsx",
                mime="application/vnd.openxmlformats-officedocument"
                     ".spreadsheetml.sheet",
                help="2 sheet terpisah: KC dan KCP",
                use_container_width=True,
            )
        except Exception as e:
            st.error(f"Excel error: {e}")

    with col_info:
        st.markdown(
            f'<div style="font-size:11px;color:{GRAY_600};padding-top:8px">'
            f'PPT: 5 slide &nbsp;·&nbsp; PDF: 2 halaman landscape &nbsp;·&nbsp; '
            f'Excel: 2 sheet (KC & KCP)'
            f'</div>',
            unsafe_allow_html=True,
        )
