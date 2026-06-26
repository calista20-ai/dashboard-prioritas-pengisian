# ─────────────────────────────────────────────────────────────────────────────
# components/import_files.py — Import data dari PPT dan PDF
# Membaca file PPT/PDF yang diupload, mengekstrak tabel/data,
# lalu mengembalikan DataFrame dengan format yang sama seperti data Excel.
# ─────────────────────────────────────────────────────────────────────────────

import io
import re
import pandas as pd
import streamlit as st
from utils.tokens import BRI_NUSANTARA, BRI_TINT, GRAY_200, GRAY_600, GRAY_400, GRAY_900


# ── CSS untuk import section ──────────────────────────────────────────────────
_CSS = f"""
<style>
.import-zone {{
    background: {BRI_TINT};
    border: 1.5px dashed {BRI_NUSANTARA}44;
    border-radius: 10px;
    padding: 14px 16px;
    margin-bottom: 1rem;
}}
.import-zone-title {{
    font-size: 12px;
    font-weight: 500;
    color: {BRI_NUSANTARA};
    margin-bottom: 6px;
    display: flex;
    align-items: center;
    gap: 6px;
}}
.import-result {{
    background: white;
    border: .5px solid {GRAY_200};
    border-radius: 8px;
    padding: 10px 14px;
    margin-top: 8px;
    font-size: 12px;
    color: {GRAY_600};
}}
.import-tag {{
    display: inline-flex;
    align-items: center;
    gap: 4px;
    padding: 2px 8px;
    border-radius: 99px;
    font-size: 10px;
    font-weight: 500;
    background: {BRI_TINT};
    color: {BRI_NUSANTARA};
    border: .5px solid {BRI_NUSANTARA}44;
    margin-right: 4px;
}}
</style>
"""

# Kolom wajib yang harus ada di data
REQUIRED_COLS = {
    "Nama UKO", "UKO", "RO", "Durasi Kekosongan",
    "Pencapaian KPI", "Skala Prioritas", "Kuadran"
}

# Mapping nama kolom alternatif yang mungkin ada di PPT/PDF
COL_ALIASES = {
    "nama uko":         "Nama UKO",
    "nama cabang":      "Nama UKO",
    "cabang":           "Nama UKO",
    "branch":           "Nama UKO",
    "tipe":             "UKO",
    "tipe uko":         "UKO",
    "type":             "UKO",
    "region":           "RO",
    "ro":               "RO",
    "wilayah":          "RO",
    "durasi":           "Durasi Kekosongan",
    "durasi kekosongan":"Durasi Kekosongan",
    "lama kosong":      "Durasi Kekosongan",
    "kpi":              "Pencapaian KPI",
    "pencapaian kpi":   "Pencapaian KPI",
    "pencapaian":       "Pencapaian KPI",
    "skala prioritas":  "Skala Prioritas",
    "prioritas":        "Skala Prioritas",
    "priority":         "Skala Prioritas",
    "kuadran":          "Kuadran",
    "quadrant":         "Kuadran",
    "segmentasi prioritas": "Segmentasi prioritas",
    "segmentasi":       "Segmentasi prioritas",
}


def _normalize_cols(df: pd.DataFrame) -> pd.DataFrame:
    """Rename kolom pakai alias map agar cocok dengan format standar."""
    rename = {}
    for col in df.columns:
        key = col.strip().lower()
        if key in COL_ALIASES:
            rename[col] = COL_ALIASES[key]
    return df.rename(columns=rename)


def _clean_df(df: pd.DataFrame) -> pd.DataFrame:
    """Coerce types dan tambah kolom derived."""
    df = _normalize_cols(df)

    # Tambah kolom yang mungkin tidak ada
    for col in REQUIRED_COLS:
        if col not in df.columns:
            df[col] = None

    if "Segmentasi prioritas" not in df.columns:
        df["Segmentasi prioritas"] = "Tidak"

    # Type coercion
    df["Durasi Kekosongan"] = pd.to_numeric(df["Durasi Kekosongan"], errors="coerce")
    df["Pencapaian KPI"]    = pd.to_numeric(df["Pencapaian KPI"],    errors="coerce")
    df["Skala Prioritas"]   = pd.to_numeric(df["Skala Prioritas"],   errors="coerce").astype("Int64")
    df["KPI %"]             = (df["Pencapaian KPI"] * 100).round(2)
    df["Region"]            = df["RO"].str.extract(r"Region \d+ - (.+)").fillna(df["RO"])
    df["Durasi Label"]      = df["Durasi Kekosongan"].apply(
        lambda x: f"{int(x)} minggu" if pd.notna(x) else "—"
    )

    return df.dropna(subset=["Nama UKO"])


# ── PDF Reader ────────────────────────────────────────────────────────────────
def _read_pdf(file_bytes: bytes) -> pd.DataFrame:
    """
    Baca tabel dari PDF menggunakan pdfplumber.
    Coba ekstrak tabel dulu; jika gagal, parse teks mentah.
    """
    import pdfplumber

    frames = []
    with pdfplumber.open(io.BytesIO(file_bytes)) as pdf:
        for page in pdf.pages:
            tables = page.extract_tables()
            for tbl in tables:
                if not tbl or len(tbl) < 2:
                    continue
                # Baris pertama = header
                header = [str(c).strip() if c else f"col_{i}"
                          for i, c in enumerate(tbl[0])]
                rows   = [[str(cell).strip() if cell else ""
                           for cell in row]
                          for row in tbl[1:]]
                df = pd.DataFrame(rows, columns=header)
                df = df[df.apply(lambda r: r.str.strip().ne("").any(), axis=1)]
                if len(df) > 0:
                    frames.append(df)

    if not frames:
        raise ValueError(
            "Tidak ada tabel yang terdeteksi di PDF ini. "
            "Pastikan PDF berisi tabel data (bukan hanya teks atau gambar)."
        )

    combined = pd.concat(frames, ignore_index=True)
    return _clean_df(combined)


# ── PPT Reader ────────────────────────────────────────────────────────────────
def _read_pptx(file_bytes: bytes) -> pd.DataFrame:
    """
    Baca tabel dari semua slide PPT.
    Setiap tabel di slide diekstrak sebagai DataFrame.
    """
    from pptx import Presentation

    prs    = Presentation(io.BytesIO(file_bytes))
    frames = []

    for slide_num, slide in enumerate(prs.slides, 1):
        for shape in slide.shapes:
            if not shape.has_table:
                continue
            tbl = shape.table
            if tbl.rows._tbl is None or len(tbl.rows) < 2:
                continue

            # Header = baris pertama
            header = [
                tbl.cell(0, c).text.strip() or f"col_{c}"
                for c in range(len(tbl.columns))
            ]
            rows = []
            for r in range(1, len(tbl.rows)):
                row = [tbl.cell(r, c).text.strip()
                       for c in range(len(tbl.columns))]
                if any(cell for cell in row):   # skip empty rows
                    rows.append(row)

            if rows:
                df = pd.DataFrame(rows, columns=header)
                frames.append(df)

    if not frames:
        raise ValueError(
            "Tidak ada tabel yang ditemukan di file PPT ini. "
            "Pastikan slide berisi tabel data, bukan hanya teks biasa."
        )

    combined = pd.concat(frames, ignore_index=True)
    return _clean_df(combined)


# ── Preview component ─────────────────────────────────────────────────────────
def _show_preview(df: pd.DataFrame, source: str) -> None:
    found_cols = [c for c in REQUIRED_COLS if c in df.columns]
    missing    = REQUIRED_COLS - set(df.columns)

    tags = "".join(
        f'<span class="import-tag">{c}</span>' for c in sorted(found_cols)
    )
    st.markdown(
        f"""
        <div class="import-result">
          <div style="font-weight:500;color:{GRAY_900};margin-bottom:6px">
            ✓ {len(df)} baris berhasil dibaca dari <b>{source}</b>
          </div>
          <div style="margin-bottom:4px">Kolom terdeteksi: {tags}</div>
          {"<div style='color:#C0392B;font-size:11px'>⚠ Kolom tidak ditemukan: "
           + ", ".join(sorted(missing)) + "</div>" if missing else ""}
        </div>
        """,
        unsafe_allow_html=True,
    )

    with st.expander("Pratinjau data (5 baris pertama)"):
        st.dataframe(df.head(5), use_container_width=True)


# ── Public render function ────────────────────────────────────────────────────
def render_import_section() -> pd.DataFrame | None:
    """
    Render upload zone untuk PPT dan PDF.
    Mengembalikan DataFrame jika berhasil diproses, None jika tidak ada upload.
    """
    st.markdown(_CSS, unsafe_allow_html=True)

    col_pdf, col_ppt = st.columns(2, gap="medium")

    result_df = None

    # ── Upload PDF ────────────────────────────────────────────────────────────
    with col_pdf:
        st.markdown(
            f"""
            <div class="import-zone">
              <div class="import-zone-title">
                &#128196; Import dari PDF
              </div>
              <div style="font-size:11px;color:{GRAY_600};margin-bottom:8px">
                Upload file PDF yang berisi tabel data kekosongan cabang.
                PDF harus memiliki tabel dengan kolom: Nama UKO, UKO, RO,
                Durasi, KPI, Prioritas, Kuadran.
              </div>
            </div>
            """,
            unsafe_allow_html=True,
        )
        pdf_file = st.file_uploader(
            "Upload PDF",
            type=["pdf"],
            key="import_pdf",
            label_visibility="collapsed",
            help="PDF harus berisi tabel data — bukan hanya teks atau gambar",
        )
        if pdf_file:
            with st.spinner("Membaca tabel dari PDF..."):
                try:
                    df = _read_pdf(pdf_file.read())
                    _show_preview(df, pdf_file.name)
                    result_df = df
                    st.success(f"{len(df)} baris data berhasil diimpor dari PDF.")
                except Exception as e:
                    st.error(f"Gagal membaca PDF: {e}")

    # ── Upload PPT ────────────────────────────────────────────────────────────
    with col_ppt:
        st.markdown(
            f"""
            <div class="import-zone">
              <div class="import-zone-title">
                &#128202; Import dari PowerPoint
              </div>
              <div style="font-size:11px;color:{GRAY_600};margin-bottom:8px">
                Upload file PPT/PPTX yang berisi tabel data kekosongan cabang.
                Setiap tabel di seluruh slide akan dibaca dan digabungkan
                secara otomatis.
              </div>
            </div>
            """,
            unsafe_allow_html=True,
        )
        ppt_file = st.file_uploader(
            "Upload PPT",
            type=["pptx", "ppt"],
            key="import_ppt",
            label_visibility="collapsed",
            help="File harus berisi tabel data di dalam slide",
        )
        if ppt_file:
            with st.spinner("Membaca tabel dari PowerPoint..."):
                try:
                    df = _read_pptx(ppt_file.read())
                    _show_preview(df, ppt_file.name)
                    result_df = df
                    st.success(f"{len(df)} baris data berhasil diimpor dari PPT.")
                except Exception as e:
                    st.error(f"Gagal membaca PPT: {e}")

    return result_df
