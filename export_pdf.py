import io
import pandas as pd
from datetime import datetime
from reportlab.lib.pagesizes import A4, landscape
from reportlab.lib.units import cm
from reportlab.lib import colors
from reportlab.lib.styles import ParagraphStyle
from reportlab.lib.enums import TA_CENTER
from reportlab.platypus import (
    SimpleDocTemplate, Paragraph, Spacer,
    Table, TableStyle, HRFlowable, PageBreak,
)

N  = colors.HexColor("#0857C3")
CK = colors.HexColor("#307FE2")
T  = colors.HexColor("#EBF2FB")
D  = colors.HexColor("#C0392B")
DB = colors.HexColor("#FEF2F2")
W2 = colors.HexColor("#D4801A")
WB = colors.HexColor("#FEF3D9")
SC = colors.HexColor("#27AE60")
SB = colors.HexColor("#EBF5E1")
G9 = colors.HexColor("#202124")
G6 = colors.HexColor("#5F6368")
G4 = colors.HexColor("#9AA0A6")
G2 = colors.HexColor("#E8EAED")
W  = colors.white

PC = {1:D,  2:W2, 3:CK, 4:SC}
PB = {1:DB, 2:WB, 3:T,  4:SB}
PL = {1:"P1 – Sangat Mendesak", 2:"P2 – Mendesak",
      3:"P3 – Normal",          4:"P4 – Rendah"}

PW, PH = landscape(A4)
ML = MR = 1.5*cm
MT = 1.8*cm
MB = 1.5*cm
CW = PW - ML - MR

def _st(name, font="Helvetica", **kw):
    return ParagraphStyle(name, fontName=font, **kw)

S = {
    "h1":  _st("h1",  font="Helvetica-Bold", fontSize=15,
                textColor=N, spaceAfter=4, spaceBefore=10),
    "c":   _st("c",   fontSize=8, textColor=G9, leading=10),
    "cb":  _st("cb",  font="Helvetica-Bold", fontSize=8, textColor=G9, leading=10),
    "cd":  _st("cd",  font="Helvetica-Bold", fontSize=8, textColor=D,  leading=10),
    "cg":  _st("cg",  fontSize=8, textColor=G6, leading=10),
    "hd":  _st("hd",  font="Helvetica-Bold", fontSize=8, textColor=W, leading=10),
}


def _page(canvas, doc):
    canvas.saveState()
    canvas.setFillColor(N)
    canvas.rect(0, PH-1.2*cm, PW, 1.2*cm, fill=1, stroke=0)
    canvas.setFillColor(W)
    canvas.setFont("Helvetica-Bold", 10)
    canvas.drawString(ML, PH-0.8*cm,
        "Bank Rakyat Indonesia — Dashboard Prioritas Pengisian UKO")
    canvas.setFillColor(colors.HexColor("#B5D4F4"))
    canvas.setFont("Helvetica", 9)
    canvas.drawRightString(PW-MR, PH-0.8*cm, "Data per 12 Juni 2026")
    canvas.setStrokeColor(G2); canvas.setLineWidth(0.5)
    canvas.line(ML, 0.9*cm, PW-MR, 0.9*cm)
    canvas.setFillColor(G4); canvas.setFont("Helvetica", 8)
    canvas.drawString(ML, 0.5*cm,
        f"Dicetak: {datetime.now().strftime('%d %B %Y')}")
    canvas.drawRightString(PW-MR, 0.5*cm, f"Halaman {doc.page}")
    canvas.restoreState()


def _tbl_kpi(kpis):
    items = [
        (str(kpis["total"]),        "Total Kosong",             "#0857C3", T),
        (str(kpis["p1"]),           "Prioritas 1",              "#C0392B", DB),
        (str(kpis["total_kc"]),     "KC Kosong",                "#307FE2", T),
        (str(kpis["total_kcp"]),    "KCP Kosong",               "#307FE2", T),
        (f"{kpis['max_durasi']} mgg",
         f"Terlama · {kpis['max_durasi_nm']}", "#C0392B", DB),
    ]
    cw = CW / 5
    cells = []
    bgs   = []
    for val, lbl, fc, bg in items:
        vs = _st(f"v{val}", font="Helvetica-Bold",
                 fontSize=20, textColor=colors.HexColor(fc), alignment=TA_CENTER)
        ls = _st(f"l{lbl}", fontSize=8, textColor=G6, alignment=TA_CENTER)
        cells.append(Table([[Paragraph(val, vs)], [Paragraph(lbl, ls)]],
                           colWidths=[cw]))
        bgs.append(bg)

    t = Table([cells], colWidths=[cw]*5, rowHeights=[1.6*cm])
    ts = [
        ("BOX",        (0,0),(-1,-1), 0.5, G2),
        ("INNERGRID",  (0,0),(-1,-1), 0.5, G2),
        ("VALIGN",     (0,0),(-1,-1), "MIDDLE"),
        ("TOPPADDING", (0,0),(-1,-1), 6),
        ("BOTTOMPADDING",(0,0),(-1,-1), 6),
    ]
    for i, (_, _, _, bg) in enumerate(items):
        ts.append(("BACKGROUND", (i,0),(i,0), bg))
    t.setStyle(TableStyle(ts))
    return t


def _tbl_prioritas(df):
    total = len(df) or 1
    rows  = [[Paragraph(h, S["hd"]) for h in
              ["Skala Prioritas","Jumlah","%","Keterangan"]]]
    desc  = {1:"Segera isi — berdampak langsung",
             2:"Perlu diisi dalam waktu dekat",
             3:"Jadwalkan pengisian", 4:"Pantau perkembangan"}
    for p in [1,2,3,4]:
        n = len(df[df["Skala Prioritas"]==p])
        rows.append([
            Paragraph(PL[p], S["cb"] if p==1 else S["c"]),
            Paragraph(str(n), S["cb"] if p==1 else S["c"]),
            Paragraph(f"{n/total*100:.1f}%", S["cg"]),
            Paragraph(desc[p], S["cg"]),
        ])
    cw = [CW*f for f in [.28,.12,.12,.48]]
    t  = Table(rows, colWidths=cw)
    ts = [
        ("BACKGROUND",    (0,0),(-1,0), N),
        ("ROWBACKGROUNDS",(0,1),(-1,-1), [W, T]),
        ("BOX",           (0,0),(-1,-1), 0.5, G2),
        ("INNERGRID",     (0,0),(-1,-1), 0.5, G2),
        ("TOPPADDING",    (0,0),(-1,-1), 5),
        ("BOTTOMPADDING", (0,0),(-1,-1), 5),
        ("LEFTPADDING",   (0,0),(-1,-1), 7),
        ("VALIGN",        (0,0),(-1,-1), "MIDDLE"),
        ("FONTSIZE",      (0,0),(-1,-1), 9),
    ]
    for i,p in enumerate([1,2,3,4], 1):
        ts.append(("TEXTCOLOR",(0,i),(1,i), PC[p]))
    t.setStyle(TableStyle(ts)); return t


def _tbl_region(df):
    reg   = df.groupby("Region").size().sort_values(ascending=False).head(10)
    total = len(df) or 1
    rows  = [[Paragraph(h, S["hd"]) for h in
              ["Region","Total","KC","KCP","%"]]]
    for region, n in reg.items():
        kc  = len(df[(df["Region"]==region)&(df["UKO"]=="KC")])
        kcp = len(df[(df["Region"]==region)&(df["UKO"]=="KCP")])
        rows.append([
            Paragraph(region, S["c"]),
            Paragraph(str(n), S["cb"]),
            Paragraph(str(kc), S["c"]),
            Paragraph(str(kcp), S["c"]),
            Paragraph(f"{n/total*100:.1f}%", S["cg"]),
        ])
    cw = [CW*f for f in [.42,.12,.12,.12,.22]]
    t  = Table(rows, colWidths=cw)
    t.setStyle(TableStyle([
        ("BACKGROUND",    (0,0),(-1,0), N),
        ("ROWBACKGROUNDS",(0,1),(-1,-1), [W, T]),
        ("BOX",           (0,0),(-1,-1), 0.5, G2),
        ("INNERGRID",     (0,0),(-1,-1), 0.5, G2),
        ("TOPPADDING",    (0,0),(-1,-1), 5),
        ("BOTTOMPADDING", (0,0),(-1,-1), 5),
        ("LEFTPADDING",   (0,0),(-1,-1), 7),
        ("VALIGN",        (0,0),(-1,-1), "MIDDLE"),
        ("FONTSIZE",      (0,0),(-1,-1), 9),
    ])); return t


def _tbl_detail(df):
    sub  = (df.sort_values(["Skala Prioritas","Durasi Kekosongan"],
                            ascending=[True,False])
              .head(25).reset_index(drop=True))
    hdrs = ["#","Nama Cabang","Tipe","Region","Durasi\n(mgg)",
            "KPI %","Kuadran","Prioritas"]
    rows = [[Paragraph(h, S["hd"]) for h in hdrs]]
    for i, (_, row) in enumerate(sub.iterrows()):
        p   = int(row["Skala Prioritas"]) if pd.notna(row["Skala Prioritas"]) else 3
        dur = int(row["Durasi Kekosongan"]) if pd.notna(row["Durasi Kekosongan"]) else 0
        rows.append([
            Paragraph(str(i+1), S["cg"]),
            Paragraph(str(row["Nama UKO"]), S["cd"] if p==1 else S["cb"]),
            Paragraph(str(row["UKO"]), S["c"]),
            Paragraph(str(row["Region"])[:25], S["c"]),
            Paragraph(str(dur), S["cd"] if dur>=3 else S["c"]),
            Paragraph(f"{row['KPI %']:.1f}%", S["c"]),
            Paragraph(str(row["Kuadran"]), S["c"]),
            Paragraph(PL.get(p,"—"), S["c"]),
        ])
    cw = [CW*f for f in [.04,.19,.06,.20,.08,.08,.08,.27]]
    t  = Table(rows, colWidths=cw, repeatRows=1)
    ts = [
        ("BACKGROUND",    (0,0),(-1,0), N),
        ("BOX",           (0,0),(-1,-1), 0.5, G2),
        ("INNERGRID",     (0,0),(-1,-1), 0.5, G2),
        ("TOPPADDING",    (0,0),(-1,-1), 4),
        ("BOTTOMPADDING", (0,0),(-1,-1), 4),
        ("LEFTPADDING",   (0,0),(-1,-1), 5),
        ("VALIGN",        (0,0),(-1,-1), "MIDDLE"),
        ("FONTSIZE",      (0,0),(-1,-1), 8),
    ]
    for ri, (_, row) in enumerate(sub.iterrows(), 1):
        p  = int(row["Skala Prioritas"]) if pd.notna(row["Skala Prioritas"]) else 3
        bg = PB.get(p, W if ri%2==0 else T)
        ts.append(("BACKGROUND",(0,ri),(-1,ri), bg))
    t.setStyle(TableStyle(ts)); return t


def build_pdf(df: pd.DataFrame, kpis: dict) -> bytes:
    buf = io.BytesIO()
    doc = SimpleDocTemplate(
        buf, pagesize=landscape(A4),
        leftMargin=ML, rightMargin=MR, topMargin=MT, bottomMargin=MB,
        title="Dashboard Prioritas Pengisian UKO — BRI",
        author="BRI Internal",
    )
    hr = HRFlowable(width="100%", thickness=0.5, color=G2, spaceAfter=6)
    story = [
        Paragraph("Ringkasan KPI", S["h1"]), hr,
        _tbl_kpi(kpis), Spacer(1, 0.5*cm),
        Paragraph("Distribusi Skala Prioritas", S["h1"]), hr,
        _tbl_prioritas(df), Spacer(1, 0.5*cm),
        Paragraph("Kekosongan per Region (Top 10)", S["h1"]), hr,
        _tbl_region(df), PageBreak(),
        Paragraph("Detail Cabang Kosong — Top 25 by Prioritas", S["h1"]), hr,
        _tbl_detail(df),
    ]
    doc.build(story, onFirstPage=_page, onLaterPages=_page)
    buf.seek(0)
    return buf.getvalue()
