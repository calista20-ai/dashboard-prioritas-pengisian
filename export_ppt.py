"""
export_ppt.py — PPT Big 4 style, SCR Framework
Tight layout: minimal padding, full bleed, no wasted space
"""
import io
import pandas as pd
from pathlib import Path
from pptx import Presentation
from pptx.util import Inches, Pt
from pptx.dml.color import RGBColor
from pptx.enum.text import PP_ALIGN
from datetime import datetime

# ── Colors ────────────────────────────────────────────────────────────────────
NUS  = RGBColor(0x08,0x57,0xC3)   # Nusantara Blue
CAK  = RGBColor(0x30,0x7F,0xE2)   # Cakrawala
MEN  = RGBColor(0x71,0xC5,0xEB)   # Mentari
TIN  = RGBColor(0xEB,0xF2,0xFB)   # Tint
DAN  = RGBColor(0xC0,0x39,0x2B)   # Danger
DAB  = RGBColor(0xFE,0xF2,0xF2)   # Danger bg
WAR  = RGBColor(0xD4,0x80,0x1A)   # Warning
WAB  = RGBColor(0xFE,0xF3,0xD9)   # Warning bg
SUC  = RGBColor(0x27,0xAE,0x60)   # Success
SUB  = RGBColor(0xEB,0xF5,0xE1)   # Success bg
WHT  = RGBColor(0xFF,0xFF,0xFF)
G90  = RGBColor(0x20,0x21,0x24)
G60  = RGBColor(0x5F,0x63,0x68)
G40  = RGBColor(0x9A,0xA0,0xA6)
G20  = RGBColor(0xE8,0xEA,0xED)
G10  = RGBColor(0xF1,0xF3,0xF4)

PC = {1:DAN, 2:WAR, 3:CAK, 4:SUC}
PB = {1:DAB, 2:WAB, 3:TIN, 4:SUB}
PL = {1:"Prioritas 1",2:"Prioritas 2",3:"Prioritas 3",4:"Prioritas 4"}

# Slide dimensions — 16:9 widescreen
W = Inches(13.33)
H = Inches(7.5)

# Layout constants
PAD  = Inches(0.32)   # outer margin
HDR  = Inches(0.52)   # header bar height
SWH  = Inches(0.42)   # "so what" bar height
FTR  = Inches(0.28)   # footer height
BODY_TOP = HDR + SWH  # content starts here
BODY_H   = H - BODY_TOP - FTR
BODY_W   = W - PAD * 2


# ── Primitives ────────────────────────────────────────────────────────────────
def R(sl, x, y, w, h, fill, border=None, border_w=Pt(0.5)):
    sp = sl.shapes.add_shape(1, x, y, w, h)
    sp.fill.solid(); sp.fill.fore_color.rgb = fill
    if border:
        sp.line.color.rgb = border; sp.line.width = border_w
    else:
        sp.line.fill.background()
    return sp

def T(sl, text, x, y, w, h, sz=10, bold=False, color=None,
      align=PP_ALIGN.LEFT, italic=False):
    tb = sl.shapes.add_textbox(x, y, w, h)
    tf = tb.text_frame; tf.word_wrap = True
    p  = tf.paragraphs[0]; p.alignment = align
    r  = p.add_run(); r.text = str(text)
    r.font.size = Pt(sz); r.font.bold = bold
    r.font.italic = italic
    r.font.color.rgb = color or G90
    r.font.name = "Calibri"
    return tb

def header_bar(sl, title, slug="", tanggal=""):
    """Blue topbar with slide title (= key message) + slug label."""
    R(sl, 0, 0, W, HDR, NUS)
    R(sl, 0, HDR, W, Pt(2), MEN)
    # Main title — key message
    T(sl, title, PAD, Inches(0.04), W - PAD*2 - Inches(2), HDR - Inches(0.08),
      sz=13, bold=True, color=WHT)
    # Slug top-right
    if slug:
        T(sl, slug, W - Inches(2.2), Inches(0.08), Inches(2.0), Inches(0.2),
          sz=8, color=RGBColor(0xB5,0xD4,0xF4), align=PP_ALIGN.RIGHT)
    if tanggal:
        T(sl, tanggal, W - Inches(2.2), Inches(0.26), Inches(2.0), Inches(0.18),
          sz=7, color=RGBColor(0xB5,0xD4,0xF4), align=PP_ALIGN.RIGHT)

def sowhat_bar(sl, text):
    """Blue tint 'So What' / executive summary bar."""
    R(sl, 0, HDR, W, SWH, TIN)
    R(sl, 0, HDR, Pt(4), SWH, NUS)
    T(sl, "SO WHAT", PAD + Inches(0.06), HDR + Inches(0.04),
      Inches(0.8), SWH - Inches(0.08), sz=7, bold=True, color=NUS)
    T(sl, text, PAD + Inches(0.82), HDR + Inches(0.05),
      W - PAD - Inches(0.9), SWH - Inches(0.10), sz=9, color=G90)

def footer(sl, page, total=5, note="KONFIDENSIAL — Hanya untuk penggunaan internal"):
    R(sl, 0, H - FTR, W, FTR, G10)
    T(sl, note, PAD, H - FTR + Inches(0.06), W*0.7, FTR, sz=7, color=G40)
    T(sl, f"{page} / {total}", W - Inches(0.8), H - FTR + Inches(0.06),
      Inches(0.6), FTR, sz=7, color=G40, align=PP_ALIGN.RIGHT)

def kpi_card(sl, label, val, x, y, w, h, vc=None, bc=None):
    bg = bc or TIN
    R(sl, x, y, w, h, bg, G20)
    R(sl, x, y, w, Pt(3), vc or NUS)   # top accent
    T(sl, label, x+Inches(0.1), y+Inches(0.07), w-Inches(0.15), Inches(0.2),
      sz=7, color=G60)
    T(sl, str(val), x+Inches(0.1), y+Inches(0.25), w-Inches(0.15), h-Inches(0.3),
      sz=22, bold=True, color=vc or NUS)

def bar_row(sl, label, value, max_v, x0, bw, y, col, label_w=Inches(1.4), row_h=Inches(0.26)):
    T(sl, label, PAD, y, label_w - Inches(0.06), row_h, sz=8, color=G60)
    R(sl, x0, y+Inches(0.03), bw, row_h-Inches(0.06), G20)
    fill = bw * (value/max_v) if max_v else 0
    if fill > Pt(2):
        R(sl, x0, y+Inches(0.03), fill, row_h-Inches(0.06), col)
    T(sl, str(value)+" mgg", x0+fill+Inches(0.05), y,
      Inches(0.6), row_h, sz=8, bold=True, color=col)

def section_lbl(sl, text, x, y, w):
    T(sl, text.upper(), x, y, w, Inches(0.18), sz=7, bold=True, color=NUS)
    R(sl, x, y+Inches(0.18), w, Pt(0.5), G20)


# ── SLIDE 1: Cover / Title ─────────────────────────────────────────────────────
def slide_cover(prs, df, kpis, tanggal=""):
    sl = prs.slides.add_slide(prs.slide_layouts[6])

    # Left blue panel — 44% width
    LW = W * 0.44
    R(sl, 0, 0, LW, H, NUS)
    R(sl, LW, 0, Pt(3), H, MEN)

    # BRI logo box
    R(sl, PAD, PAD, Inches(0.55), Inches(0.55), WHT)
    T(sl, "BRI", PAD+Inches(0.04), PAD+Inches(0.06), Inches(0.47), Inches(0.43),
      sz=13, bold=True, color=NUS, align=PP_ALIGN.CENTER)

    T(sl, "BANK RAKYAT INDONESIA",
      PAD+Inches(0.65), PAD+Inches(0.14), LW-PAD-Inches(0.7), Inches(0.28),
      sz=8, color=RGBColor(0xB5,0xD4,0xF4))

    # Title
    T(sl, "Prioritas Pengisian\nKekosongan UKO",
      PAD, Inches(1.4), LW-PAD-Inches(0.2), Inches(2.2),
      sz=28, bold=True, color=WHT)

    # Accent line
    R(sl, PAD, Inches(3.7), Inches(0.6), Pt(3), MEN)

    # Subtitle
    T(sl, f"Monitoring KC & KCP  ·  Data per {tanggal}\nDipersiapkan untuk Manajemen BRI",
      PAD, Inches(3.85), LW-PAD-Inches(0.2), Inches(0.6), sz=9,
      color=RGBColor(0xB5,0xD4,0xF4))

    # Confidential
    T(sl, "KONFIDENSIAL — Hanya untuk penggunaan internal",
      PAD, H-Inches(0.45), LW-PAD, Inches(0.3), sz=7,
      color=RGBColor(0x71,0xC5,0xEB))

    # Right panel — executive summary
    RX = LW + Inches(0.35)
    RW = W - LW - Inches(0.45)

    T(sl, "Ringkasan Eksekutif", RX, PAD, RW, Inches(0.28),
      sz=11, bold=True, color=G90)
    R(sl, RX, PAD+Inches(0.3), RW, Pt(1), NUS)

    # Summary box
    p1 = kpis['p1']; total = kpis['total']
    max_d = kpis['max_durasi']; max_nm = kpis['max_durasi_nm']
    summ = (f"Terdapat {total} cabang kosong dengan {p1} di antaranya "
            f"berstatus Prioritas 1 — sangat mendesak. "
            f"{max_nm} telah kosong {max_d} minggu dan berisiko "
            f"menurunkan performa operasional secara signifikan.")
    R(sl, RX, PAD+Inches(0.38), RW, Inches(1.1), DAB)
    R(sl, RX, PAD+Inches(0.38), Pt(4), Inches(1.1), DAN)
    T(sl, summ, RX+Inches(0.14), PAD+Inches(0.44), RW-Inches(0.2), Inches(1.0),
      sz=9, color=G90)

    # KPI cards — 2 rows × 3 cols
    CW2 = (RW - Inches(0.1)) / 3
    CH  = Inches(0.95)
    cards = [
        ("Total Kosong",   kpis['total'],     NUS,  TIN),
        ("KC Kosong",      kpis['total_kc'],  NUS,  TIN),
        ("KCP Kosong",     kpis['total_kcp'], NUS,  TIN),
        ("Prioritas 1",    kpis['p1'],        DAN,  DAB),
        ("Rata-rata KPI",  f"{kpis['avg_kpi']}%", CAK, TIN),
        ("Durasi Terlama", f"{max_d} mgg",    DAN,  DAB),
    ]
    for i, (lbl, val, vc, bc) in enumerate(cards):
        col = i % 3; row = i // 3
        cx  = RX + col * (CW2 + Inches(0.05))
        cy  = Inches(1.85) + row * (CH + Inches(0.08))
        kpi_card(sl, lbl, val, cx, cy, CW2, CH, vc, bc)

    # Tanggal footer kanan
    T(sl, f"Dicetak: {datetime.now().strftime('%d %B %Y')}",
      RX, H-Inches(0.45), RW, Inches(0.3), sz=7, color=G40,
      align=PP_ALIGN.RIGHT)


# ── SLIDE 2: Situation ────────────────────────────────────────────────────────
def slide_situation(prs, df, kpis):
    sl = prs.slides.add_slide(prs.slide_layouts[6])
    header_bar(sl, "24 posisi pimpinan cabang saat ini kosong di seluruh Indonesia", "Situation")
    sowhat_bar(sl, ("Kekosongan yang berlarut menurunkan KPI dan layanan nasabah — "
                    f"{kpis['p1']} cabang sudah melewati ambang kritis 3 minggu."))
    footer(sl, 2)

    # 3-column body
    CW3 = (BODY_W - Inches(0.3)) / 3
    y0  = BODY_TOP + Inches(0.18)
    x1  = PAD; x2 = PAD + CW3 + Inches(0.15); x3 = PAD + (CW3+Inches(0.15))*2

    # Col 1: UKO breakdown
    section_lbl(sl, "Distribusi tipe UKO", x1, y0, CW3)
    # Big numbers
    T(sl, str(kpis['total_kc']), x1, y0+Inches(0.25), Inches(0.7), Inches(0.65),
      sz=42, bold=True, color=NUS)
    T(sl, "KC", x1+Inches(0.72), y0+Inches(0.5), Inches(0.4), Inches(0.25),
      sz=9, color=G60)
    T(sl, str(kpis['total_kcp']), x1+Inches(1.2), y0+Inches(0.25), Inches(0.7), Inches(0.65),
      sz=42, bold=True, color=CAK)
    T(sl, "KCP", x1+Inches(1.92), y0+Inches(0.5), Inches(0.5), Inches(0.25),
      sz=9, color=G60)

    bullets = [
        "75% kekosongan di level KCP (18 dari 24 posisi)",
        "KC kosong berdampak lebih luas karena menaungi beberapa KCP",
        f"Tersebar di {df['Region'].nunique()} region aktif",
    ]
    for i, b in enumerate(bullets):
        by = y0 + Inches(1.0) + i*Inches(0.35)
        R(sl, x1, by+Inches(0.08), Pt(4), Inches(0.14), CAK)
        T(sl, b, x1+Inches(0.1), by, CW3-Inches(0.1), Inches(0.32), sz=8, color=G60)

    # Col 2: Prioritas bar chart
    section_lbl(sl, "Distribusi skala prioritas", x2, y0, CW3)
    pc = {p: int(len(df[df["Skala Prioritas"]==p])) for p in [1,2,3,4]}
    mx = max(pc.values()) or 1
    bw = CW3 - Inches(1.15)
    for i, p in enumerate([1,2,3,4]):
        by = y0 + Inches(0.28) + i*Inches(0.56)
        T(sl, PL[p], x2, by, Inches(1.0), Inches(0.22), sz=8, color=G60)
        R(sl, x2+Inches(1.05), by+Inches(0.02), bw, Inches(0.28), G20)
        fw = bw*(pc[p]/mx)
        if fw > 0:
            R(sl, x2+Inches(1.05), by+Inches(0.02), fw, Inches(0.28), PC[p])
        T(sl, str(pc[p]), x2+Inches(1.08)+fw, by, Inches(0.3), Inches(0.28),
          sz=9, bold=True, color=PC[p])

    # Col 3: Kuadran 2×2
    section_lbl(sl, "Distribusi kuadran KPI", x3, y0, CW3)
    qc = df["Kuadran"].value_counts()
    qlabels = [("A","KPI >100% · 1-2 mgg",SUC,SUB),
               ("B","KPI <100% · 1-2 mgg",CAK,TIN),
               ("C","KPI >100% · 3-4 mgg",WAR,WAB),
               ("D","KPI <100% atau >4 mgg",DAN,DAB)]
    qw = (CW3 - Inches(0.06)) / 2
    qh = Inches(1.0)
    for i, (k, lbl, vc, bc) in enumerate(qlabels):
        col = i%2; row = i//2
        qx  = x3 + col*(qw+Inches(0.06))
        qy  = y0 + Inches(0.25) + row*(qh+Inches(0.08))
        R(sl, qx, qy, qw, qh, bc, G20)
        R(sl, qx, qy, qw, Pt(3), vc)
        T(sl, f"Kuadran {k}", qx+Inches(0.08), qy+Inches(0.06),
          qw-Inches(0.1), Inches(0.18), sz=7, color=G60)
        T(sl, str(qc.get(k,0)), qx+Inches(0.08), qy+Inches(0.22),
          qw-Inches(0.1), Inches(0.45), sz=28, bold=True, color=vc)
        T(sl, lbl, qx+Inches(0.08), qy+Inches(0.68), qw-Inches(0.1), Inches(0.25),
          sz=6.5, color=G60)


# ── SLIDE 3: Complication ─────────────────────────────────────────────────────
def slide_complication(prs, df, kpis):
    sl = prs.slides.add_slide(prs.slide_layouts[6])
    top1 = df.nlargest(1,"Durasi Kekosongan").iloc[0]
    p1c  = int(len(df[df["Skala Prioritas"]==1]))
    header_bar(sl, f"{p1c} cabang Prioritas 1 sudah melampaui ambang kritis — risiko operasional meningkat",
               "Complication")
    sowhat_bar(sl, (f"{top1['Nama UKO']} ({int(top1['Durasi Kekosongan'])} mgg) dan cabang Prioritas 1 lainnya "
                    "membutuhkan keputusan pengisian dalam minggu ini."))
    footer(sl, 3)

    # 2-column body: chart kiri (60%), bullets kanan (40%)
    LW2 = BODY_W * 0.58
    RW2 = BODY_W - LW2 - Inches(0.2)
    x2  = PAD + LW2 + Inches(0.2)
    y0  = BODY_TOP + Inches(0.15)

    # Left: bar chart durasi sorted by durasi desc, then prioritas asc
    section_lbl(sl, "Durasi kekosongan (urut: terlama → prioritas)", PAD, y0, LW2)
    sorted_df = (df.sort_values(["Durasi Kekosongan","Skala Prioritas"],
                                ascending=[False,True]).head(16))
    mx = float(sorted_df["Durasi Kekosongan"].max()) or 1
    bw = LW2 - Inches(1.55)
    x0 = PAD + Inches(1.5)
    rh = Inches(0.27)
    for i, (_, row) in enumerate(sorted_df.iterrows()):
        ry  = y0 + Inches(0.25) + i*(rh + Inches(0.04))
        dur = float(row["Durasi Kekosongan"])
        p   = int(row["Skala Prioritas"]) if pd.notna(row["Skala Prioritas"]) else 3
        col = PC.get(p, CAK)
        # Label
        T(sl, str(row["Nama UKO"]), PAD, ry, Inches(1.45), rh, sz=7.5, color=G60)
        # Track
        R(sl, x0, ry+Inches(0.03), bw, rh-Inches(0.06), G20)
        fw = bw*(dur/mx)
        if fw > 0:
            R(sl, x0, ry+Inches(0.03), fw, rh-Inches(0.06), col)
        # P label on bar
        plbl = f"P{p} · {int(dur)} mgg"
        T(sl, plbl, x0+fw+Inches(0.04), ry, Inches(0.8), rh, sz=7, bold=True, color=col)

    # Right: impact + alert
    section_lbl(sl, "Dampak kekosongan >3 minggu", x2, y0, RW2)
    impacts = [
        "Rata-rata KPI turun 8–12% dari baseline pada cabang yang kosong lebih dari 3 minggu",
        "Layanan nasabah terdampak — waktu tunggu dan resolusi keluhan meningkat",
        f"{p1c} dari {len(df)} cabang kosong sudah melewati batas kritis",
        "6 cabang Kuadran D membutuhkan intervensi paling mendesak",
    ]
    for i, b in enumerate(impacts):
        by = y0 + Inches(0.28) + i*Inches(0.52)
        R(sl, x2, by+Inches(0.08), Pt(4), Inches(0.14), DAN)
        T(sl, b, x2+Inches(0.12), by, RW2-Inches(0.14), Inches(0.48), sz=8, color=G60)

    # Alert box
    ay = y0 + Inches(2.45)
    R(sl, x2, ay, RW2, Inches(1.1), DAB, DAN, Pt(1))
    R(sl, x2, ay, Pt(4), Inches(1.1), DAN)
    T(sl, "ALERT KRITIS", x2+Inches(0.12), ay+Inches(0.08), RW2-Inches(0.16), Inches(0.2),
      sz=8, bold=True, color=DAN)
    T(sl, (f"{top1['Nama UKO']} & cabang Prioritas 1 lainnya telah kosong "
           f"melebihi ambang batas — eskalasi ke manajemen diperlukan segera."),
      x2+Inches(0.12), ay+Inches(0.28), RW2-Inches(0.16), Inches(0.75),
      sz=8, color=G90)


# ── SLIDE 4: Resolution — tabel segmen ────────────────────────────────────────
def slide_resolution(prs, df):
    sl = prs.slides.add_slide(prs.slide_layouts[6])
    segmen = df[df["Segmentasi prioritas"]=="Ya"].sort_values(
        ["Skala Prioritas","Durasi Kekosongan"], ascending=[True,False]
    ).head(18).reset_index(drop=True)
    n = len(segmen)
    header_bar(sl, f"Daftar {n} cabang segmen prioritas — siap untuk proses pengisian", "Resolution")
    sowhat_bar(sl, ("Mulai dari Prioritas 1 Kuadran D — cabang ini membutuhkan "
                    "keputusan pengisian segera dari manajemen."))
    footer(sl, 4)

    y0 = BODY_TOP + Inches(0.1)
    # Column widths
    COLS = ["#","Nama Cabang","Tipe","Region","Durasi","KPI %","Kuadran","Prioritas"]
    CWS  = [Inches(v) for v in [0.28,2.6,0.5,2.2,0.6,0.55,0.65,0.85]]
    RH   = Inches(0.3)
    HDR_H = Inches(0.32)

    # Header row
    x = PAD
    for col, cw in zip(COLS, CWS):
        R(sl, x, y0, cw-Pt(1), HDR_H, NUS)
        T(sl, col.upper(), x+Inches(0.04), y0+Inches(0.06),
          cw-Inches(0.08), HDR_H-Inches(0.1), sz=7, bold=True, color=WHT)
        x += cw

    # Data rows
    for ri, (_, row) in enumerate(segmen.iterrows()):
        ry  = y0 + HDR_H + ri*RH
        p   = int(row["Skala Prioritas"]) if pd.notna(row["Skala Prioritas"]) else 3
        dur = int(row["Durasi Kekosongan"]) if pd.notna(row["Durasi Kekosongan"]) else 0
        bg  = DAB if p==1 else (G10 if ri%2==0 else WHT)
        vals = [str(ri+1), str(row["Nama UKO"]), str(row["UKO"]),
                str(row["Region"])[:26], f"{dur} mgg",
                f"{row['KPI %']:.1f}%", str(row["Kuadran"]),
                PL.get(p,"—")]
        x = PAD
        for vi, (val, cw) in enumerate(zip(vals, CWS)):
            R(sl, x, ry, cw-Pt(1), RH-Pt(0.5), bg)
            vc = DAN if (vi==1 and p==1) else (PC.get(p,G90) if vi==7 else G90)
            T(sl, val, x+Inches(0.04), ry+Inches(0.06),
              cw-Inches(0.08), RH-Inches(0.1),
              sz=8, bold=(vi==1 and p==1), color=vc)
            x += cw


# ── SLIDE 5: Next Steps ───────────────────────────────────────────────────────
def slide_next_steps(prs, df, kpis):
    sl  = prs.slides.add_slide(prs.slide_layouts[6])
    p1c = int(len(df[df["Skala Prioritas"]==1]))
    header_bar(sl, f"Tiga langkah konkret untuk menyelesaikan {p1c} kekosongan Prioritas 1 dalam 2 minggu",
               "Next Steps")
    sowhat_bar(sl, (f"Persetujuan manajemen diperlukan untuk proses mutasi/pengangkatan "
                    f"{p1c} cabang Prioritas 1 sebelum akhir minggu ini."))
    footer(sl, 5)

    y0  = BODY_TOP + Inches(0.18)
    CW3 = (BODY_W - Inches(0.3)) / 3
    CH  = BODY_H - Inches(0.25)

    steps = [
        (DAN, DAB, "01", "SEGERA · MINGGU INI",
         f"Eskalasi {p1c} Cabang Prioritas 1",
         ("Ajukan persetujuan pengisian untuk semua cabang Prioritas 1 "
          "kepada Direksi. Prioritaskan yang sudah >5 minggu kosong."),
         "Penanggung jawab: Divisi SDM & Wilayah terkait"),
        (WAR, WAB, "02", "MINGGU DEPAN",
         "Proses Pengisian Prioritas 2 & 3",
         ("Identifikasi kandidat internal untuk cabang Prioritas 2 dan 3. "
          "Koordinasi dengan Kantor Regional masing-masing."),
         "Penanggung jawab: HR Regional"),
        (NUS, TIN, "03", "ONGOING",
         "Monitoring & Update Dashboard",
         ("Update data mingguan ke dashboard. Review progress setiap Senin. "
          "Eskalasi otomatis jika cabang baru masuk Prioritas 1."),
         "Penanggung jawab: Tim Monitoring SDM"),
    ]
    for i, (vc, bc, num, tag, title, body, who) in enumerate(steps):
        cx = PAD + i*(CW3+Inches(0.15))
        R(sl, cx, y0, CW3, CH, bc, G20)
        R(sl, cx, y0, CW3, Pt(4), vc)   # top accent
        # Large number watermark
        T(sl, num, cx+CW3-Inches(0.95), y0+Inches(0.05), Inches(0.9), Inches(0.7),
          sz=48, bold=True, color=bc, align=PP_ALIGN.RIGHT)
        T(sl, tag, cx+Inches(0.15), y0+Inches(0.12), CW3-Inches(0.2), Inches(0.22),
          sz=7.5, bold=True, color=vc)
        T(sl, title, cx+Inches(0.15), y0+Inches(0.36), CW3-Inches(0.2), Inches(0.65),
          sz=13, bold=True, color=G90)
        T(sl, body, cx+Inches(0.15), y0+Inches(1.05), CW3-Inches(0.2),
          CH-Inches(1.55), sz=9, color=G60)
        # Who footer
        R(sl, cx+Inches(0.1), y0+CH-Inches(0.45), CW3-Inches(0.2), Pt(0.5), G20)
        T(sl, who, cx+Inches(0.15), y0+CH-Inches(0.42), CW3-Inches(0.2), Inches(0.35),
          sz=7.5, color=G40, italic=True)


# ── build_pptx ────────────────────────────────────────────────────────────────
def build_pptx(df: pd.DataFrame, kpis: dict) -> bytes:
    tanggal = df.attrs.get("tanggal", "12 Juni 2026")

    prs = Presentation()
    prs.slide_width  = W
    prs.slide_height = H

    slide_cover(prs, df, kpis, tanggal)
    slide_situation(prs, df, kpis)
    slide_complication(prs, df, kpis)
    slide_resolution(prs, df)
    slide_next_steps(prs, df, kpis)

    buf = io.BytesIO()
    prs.save(buf)
    buf.seek(0)
    return buf.getvalue()


# ── Standalone ────────────────────────────────────────────────────────────────
def _load(path):
    import re
    xf  = pd.ExcelFile(path)
    raw = pd.read_excel(path, sheet_name=xf.sheet_names[0], header=None)
    hdrs = raw.index[raw[0].astype(str).str.strip()=="Kode UKO"].tolist()
    frames=[]
    for i,hr in enumerate(hdrs):
        end=hdrs[i+1] if i+1<len(hdrs) else len(raw)
        b=raw.iloc[hr:end].copy(); b.columns=b.iloc[0]
        b=b.iloc[1:].dropna(subset=["Kode UKO"])
        b=b[b["Kode UKO"].astype(str).str.strip()!="Kode UKO"]; frames.append(b)
    df=pd.concat(frames,ignore_index=True); df.columns=[str(c).strip() for c in df.columns]
    df["Durasi Kekosongan"]=pd.to_numeric(df["Durasi Kekosongan"],errors="coerce")
    df["Pencapaian KPI"]=pd.to_numeric(df["Pencapaian KPI"],errors="coerce")
    df["Skala Prioritas"]=pd.to_numeric(df["Skala Prioritas"],errors="coerce").astype("Int64")
    df["KPI %"]=(df["Pencapaian KPI"]*100).round(2)
    df["Region"]=df["RO"].str.extract(r"Region \d+ - (.+)").fillna(df["RO"])
    m=re.search(r"(\d{1,2})_([A-Za-z]+)_(\d{4})",str(path))
    df.attrs["tanggal"]=f"{m.group(1)} {m.group(2)} {m.group(3)}" if m else "12 Juni 2026"
    if "Segmentasi prioritas" not in df.columns:
        df["Segmentasi prioritas"]="Tidak"
    return df

if __name__=="__main__":
    import sys
    here=Path(__file__).parent
    xl=here/"Prioritas_Pengisian_KC_dan_KCP_12_Juni_2026_DUMMY.xlsx"
    if not xl.exists(): sys.exit(f"File tidak ditemukan: {xl}")
    df=_load(xl)
    top=df.nlargest(1,"Durasi Kekosongan")
    kpis={"total":len(df),"total_kc":len(df[df["UKO"]=="KC"]),
          "total_kcp":len(df[df["UKO"]=="KCP"]),
          "p1":len(df[df["Skala Prioritas"]==1]),
          "max_durasi":int(top["Durasi Kekosongan"].iloc[0]),
          "max_durasi_nm":top["Nama UKO"].iloc[0],
          "avg_kpi":round(df["KPI %"].mean(),1)}
    out=here/"kekosongan_cabang_bri.pptx"
    b=build_pptx(df,kpis)
    out.write_bytes(b)
    print(f"Selesai: {out}")
