# ─────────────────────────────────────────────────────────────────────────────
# components/ringkasan.py — Ringkasan Kuadran & Skala Prioritas cards
# Extracted as reusable component
# ─────────────────────────────────────────────────────────────────────────────
import streamlit as st
import pandas as pd
from utils.tokens import COLOR_SUCCESS, BRI_CAKRAWALA, COLOR_WARNING, COLOR_DANGER, GRAY_900


def _ring_grid(items: list[tuple]) -> str:
    """items = [(css_class, label, value, sub), ...]"""
    cells = "".join(
        f'<div class="ring-item {cls}" role="figure" aria-label="{lbl}: {val}">'
        f'<div class="ring-item-lbl">{lbl}</div>'
        f'<div class="ring-item-val">{val}</div>'
        f'<div class="ring-item-sub">{sub}</div></div>'
        for cls, lbl, val, sub in items
    )
    return f'<div class="ring-grid">{cells}</div>'


def render_ringkasan_kuadran(df: pd.DataFrame) -> None:
    q  = df["Kuadran"].value_counts() if not df.empty else {}
    items = [
        ("a", "Kuadran A", q.get("A", 0), "KPI >100% · 1–2 mgg"),
        ("b", "Kuadran B", q.get("B", 0), "KPI <100% · 1–2 mgg"),
        ("c", "Kuadran C", q.get("C", 0), "KPI >100% · 3–4 mgg"),
        ("d", "Kuadran D", q.get("D", 0), "KPI <100% atau >4 mgg"),
    ]
    st.markdown(
        f'<div class="ring-card">'
        f'<div class="ring-hdr">'
        f'<i class="ti ti-grid-dots" aria-hidden="true" style="color:#0857C3;font-size:15px"></i>'
        f'Ringkasan kuadran</div>'
        f'<div class="ring-body">{_ring_grid(items)}</div></div>',
        unsafe_allow_html=True,
    )


def render_ringkasan_prioritas(df: pd.DataFrame) -> None:
    pc    = df["Skala Prioritas"].value_counts() if not df.empty else {}
    subs  = {1:"Sangat mendesak", 2:"Mendesak", 3:"Normal", 4:"Rendah"}
    cls   = {1:"d", 2:"c", 3:"b", 4:"a"}
    items = [(cls[p], f"Prioritas {p}", pc.get(p, 0), subs[p]) for p in [1,2,3,4]]
    st.markdown(
        f'<div class="ring-card">'
        f'<div class="ring-hdr">'
        f'<i class="ti ti-flag" aria-hidden="true" style="color:#0857C3;font-size:15px"></i>'
        f'Ringkasan skala prioritas</div>'
        f'<div class="ring-body">{_ring_grid(items)}</div></div>',
        unsafe_allow_html=True,
    )


def render_definisi_kuadran() -> None:
    """Compact definition box."""
    defs = [
        ("#27AE60", "A", "KPI &gt; 100% &amp; Durasi 1–2 minggu"),
        ("#307FE2", "B", "KPI &lt; 100% &amp; Durasi 1–2 minggu"),
        ("#D4801A", "C", "KPI &gt; 100% &amp; Durasi 3–4 minggu"),
        ("#C0392B", "D", "KPI &lt; 100% &amp; Durasi 3–4 minggu"),
        ("#C0392B", "D*","Durasi &gt; 4 minggu (apapun KPI-nya)"),
    ]
    rows = "".join(
        f'<div style="margin-bottom:4px;font-size:12px;color:#5F6368">'
        f'<b style="color:{c}">{k}</b> — {desc}</div>'
        for c, k, desc in defs
    )
    st.markdown(
        f'<div style="background:#F8F9FA;border-radius:8px;padding:10px 14px;'
        f'margin-bottom:10px;border:.5px solid #E8EAED">'
        f'<div style="font-weight:500;color:{GRAY_900};font-size:13px;margin-bottom:6px">'
        f'Definisi kuadran</div>{rows}</div>',
        unsafe_allow_html=True,
    )
