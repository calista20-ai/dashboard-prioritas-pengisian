import streamlit as st

def render_section_header(title: str, meta: str = "") -> None:
    meta_html = f'<span class="section-header-meta">{meta}</span>' if meta else ""
    st.markdown(
        f'<div class="section-header" role="heading" aria-level="2">'
        f'<div class="section-header-dot" aria-hidden="true"></div>'
        f'<span class="section-header-text">{title}</span>'
        f'{meta_html}</div>',
        unsafe_allow_html=True,
    )
