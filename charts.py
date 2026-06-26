import pandas as pd
import plotly.graph_objects as go
import streamlit as st

from utils.tokens import (
    PRIORITAS_COLOR, UKO_COLOR,
    BRI_NUSANTARA, BRI_CAKRAWALA, COLOR_DANGER,
    CHART_HEIGHT_SM, CHART_HEIGHT_LG,
    CHART_MARGIN_SM, CHART_MARGIN_MD, CHART_MARGIN_LG,
    CHART_FONT, GRAY_200, GRAY_400,
)

_EMPTY = "Tidak ada data untuk filter yang dipilih."

_BASE = dict(
    paper_bgcolor="rgba(0,0,0,0)",
    plot_bgcolor="rgba(0,0,0,0)",
    font=CHART_FONT,
    xaxis=dict(gridcolor=GRAY_200, zerolinecolor=GRAY_200),
    yaxis=dict(gridcolor=GRAY_200, zerolinecolor=GRAY_200),
)

def _empty(height):
    fig = go.Figure()
    fig.add_annotation(text=_EMPTY, x=0.5, y=0.5,
                       xref="paper", yref="paper", showarrow=False,
                       font=dict(size=13, color=GRAY_400))
    fig.update_layout(height=height, paper_bgcolor="rgba(0,0,0,0)",
                      plot_bgcolor="rgba(0,0,0,0)",
                      xaxis=dict(visible=False), yaxis=dict(visible=False),
                      margin=dict(t=8,b=8,l=8,r=8))
    return fig

def _count2(df, col_a, col_b, keys_a, keys_b):
    out = {a: {} for a in keys_a}
    for a in keys_a:
        sub = df[df[col_a] == a]
        vc  = sub[col_b].value_counts()
        for b in keys_b:
            out[a][b] = int(vc.get(b, 0))
    return out


# ── Chart: Kuadran grouped bar ────────────────────────────────────────────────
def chart_kuadran_matrix(df: pd.DataFrame) -> go.Figure:
    if df.empty:
        return _empty(CHART_HEIGHT_SM)
    all_k = ["A","B","C","D"]
    data  = _count2(df, "UKO", "Kuadran", list(UKO_COLOR), all_k)
    traces = []
    for uko, color in UKO_COLOR.items():
        counts = [data[uko].get(k,0) for k in all_k]
        traces.append(go.Bar(
            name=uko, x=all_k, y=counts, marker_color=color,
            text=counts, textposition="outside",
            hovertemplate=f"<b>{uko}</b> · Kuadran %{{x}}: %{{y}}<extra></extra>",
        ))
    fig = go.Figure(data=traces)
    fig.update_layout(**_BASE, barmode="group", showlegend=True,
                      height=CHART_HEIGHT_SM, margin=CHART_MARGIN_SM,
                      xaxis_title="Kuadran",
                      legend=dict(title="Tipe UKO", orientation="h",
                                  yanchor="bottom", y=1.02, xanchor="right", x=1))
    return fig


# ── Chart: Segmentasi donut ───────────────────────────────────────────────────
def chart_segmentasi(df: pd.DataFrame) -> go.Figure:
    if df.empty:
        return _empty(CHART_HEIGHT_SM)
    seg    = df["Segmentasi prioritas"].value_counts()
    labels = seg.index.tolist()
    values = seg.values.tolist()
    colors = [COLOR_DANGER if l=="Ya" else BRI_CAKRAWALA for l in labels]
    fig = go.Figure(go.Pie(
        labels=labels, values=values, hole=0.52, marker_colors=colors,
        textinfo="percent+label",
        hovertemplate="<b>%{label}</b><br>%{value} cabang (%{percent})<extra></extra>",
    ))
    fig.update_layout(**_BASE, showlegend=False,
                      height=CHART_HEIGHT_SM, margin=CHART_MARGIN_SM)
    return fig


# ── Chart: Skala Prioritas bar ────────────────────────────────────────────────
def chart_prioritas(df: pd.DataFrame) -> go.Figure:
    if df.empty:
        return _empty(CHART_HEIGHT_SM)
    label_map = {1:"Prioritas 1 – Sangat Mendesak", 2:"Prioritas 2 – Mendesak",
                 3:"Prioritas 3 – Normal",           4:"Prioritas 4 – Rendah"}
    ps     = [1,2,3,4]
    labels = [label_map[p] for p in ps]
    counts = [int(len(df[df["Skala Prioritas"]==p])) for p in ps]
    colors = [PRIORITAS_COLOR[p] for p in ps]
    fig = go.Figure(go.Bar(
        x=labels, y=counts, marker_color=colors,
        text=counts, textposition="outside",
        hovertemplate="%{x}<br>Jumlah: %{y}<extra></extra>",
    ))
    fig.update_layout(**_BASE, showlegend=False,
                      height=CHART_HEIGHT_SM, margin=CHART_MARGIN_SM)
    return fig


# ── Chart: Per Region stacked bar ────────────────────────────────────────────
def chart_per_region(df: pd.DataFrame) -> go.Figure:
    if df.empty:
        return _empty(CHART_HEIGHT_LG)
    regions = sorted(df["Region"].dropna().unique().tolist())
    data    = _count2(df, "UKO", "Region", list(UKO_COLOR), regions)
    traces  = []
    for uko, color in UKO_COLOR.items():
        counts = [data[uko].get(r,0) for r in regions]
        traces.append(go.Bar(
            name=uko, x=regions, y=counts, marker_color=color,
            text=counts, textposition="inside", textfont=dict(size=11),
            hovertemplate=f"<b>{uko}</b> · %{{x}}: %{{y}}<extra></extra>",
        ))
    fig = go.Figure(data=traces)
    fig.update_layout(**_BASE, barmode="stack", showlegend=True,
                      height=CHART_HEIGHT_LG, margin=CHART_MARGIN_LG,
                      xaxis_tickangle=-35,
                      legend=dict(title="Tipe UKO", orientation="h",
                                  yanchor="bottom", y=1.02, xanchor="right", x=1))
    return fig


# ── Chart: Durasi horizontal — dipisah KC dan KCP ────────────────────────────
def chart_durasi_kc(df: pd.DataFrame) -> go.Figure:
    """Bar chart horizontal hanya untuk KC, urut durasi desc lalu prioritas asc."""
    sub = df[df["UKO"] == "KC"]
    if sub.empty:
        return _empty(CHART_HEIGHT_LG)
    return _durasi_chart(sub, CHART_HEIGHT_LG)

def chart_durasi_kcp(df: pd.DataFrame) -> go.Figure:
    """Bar chart horizontal hanya untuk KCP, urut durasi desc lalu prioritas asc."""
    sub = df[df["UKO"] == "KCP"]
    if sub.empty:
        return _empty(CHART_HEIGHT_LG)
    return _durasi_chart(sub, CHART_HEIGHT_LG)

def _durasi_chart(sub: pd.DataFrame, height: int) -> go.Figure:
    sorted_df = (sub.sort_values(["Durasi Kekosongan","Skala Prioritas"],
                                  ascending=[True, False]))
    colors = [PRIORITAS_COLOR.get(int(p), GRAY_400)
              for p in sorted_df["Skala Prioritas"]]
    p_label = {1:"Prioritas 1",2:"Prioritas 2",3:"Prioritas 3",4:"Prioritas 4"}
    hover = [
        f"<b>{row['Nama UKO']}</b><br>"
        f"Durasi: {int(row['Durasi Kekosongan'])} minggu<br>"
        f"{p_label.get(int(row['Skala Prioritas']), '-')}"
        for _, row in sorted_df.iterrows()
    ]
    fig = go.Figure(go.Bar(
        y=sorted_df["Nama UKO"].tolist(),
        x=sorted_df["Durasi Kekosongan"].tolist(),
        orientation="h",
        marker_color=colors,
        text=[f"{int(v)} mgg" for v in sorted_df["Durasi Kekosongan"]],
        textposition="outside",
        customdata=hover,
        hovertemplate="%{customdata}<extra></extra>",
    ))
    fig.update_layout(**_BASE, showlegend=False,
                      height=max(height, len(sorted_df)*30 + 60),
                      margin=CHART_MARGIN_MD)
    return fig


# ── Chart: Durasi semua (legacy, dipakai bila perlu) ─────────────────────────
def chart_top_durasi(df: pd.DataFrame, n: int = 999) -> go.Figure:
    if df.empty:
        return _empty(CHART_HEIGHT_LG)
    return _durasi_chart(df.nlargest(n, "Durasi Kekosongan"), CHART_HEIGHT_LG)


def chart_card(title, fig, meta=""):
    meta_html = (f'<span style="font-size:11px;color:#9AA0A6;margin-left:auto">'
                 f'{meta}</span>') if meta else ""
    st.markdown(
        f'<div class="chart-card"><div style="display:flex;align-items:center;'
        f'gap:8px;margin-bottom:4px"><div style="width:3px;height:14px;'
        f'background:{BRI_NUSANTARA};border-radius:99px"></div>'
        f'<span style="font-size:12px;font-weight:500">{title}</span>'
        f'{meta_html}</div></div>',
        unsafe_allow_html=True,
    )
    st.plotly_chart(fig, use_container_width=True)
