import io
import re
import pandas as pd
import streamlit as st
from utils.tokens import PRIORITAS_LABEL_FULL


def _parse_excel(path) -> pd.DataFrame:
    """Core parser — shared by cached and uncached paths."""
    xf  = pd.ExcelFile(path)
    raw = pd.read_excel(path, sheet_name=xf.sheet_names[0], header=None)

    header_rows = raw.index[
        raw[0].astype(str).str.strip() == "Kode UKO"
    ].tolist()

    frames = []
    for i, hr in enumerate(header_rows):
        end   = header_rows[i + 1] if i + 1 < len(header_rows) else len(raw)
        block = raw.iloc[hr:end].copy()
        block.columns = block.iloc[0]
        block = block.iloc[1:].dropna(subset=["Kode UKO"])
        block = block[block["Kode UKO"].astype(str).str.strip() != "Kode UKO"]
        frames.append(block)

    df = pd.concat(frames, ignore_index=True)
    df.columns = [str(c).strip() for c in df.columns]

    df["Durasi Kekosongan"] = pd.to_numeric(df["Durasi Kekosongan"], errors="coerce")
    df["Pencapaian KPI"]    = pd.to_numeric(df["Pencapaian KPI"],    errors="coerce")
    df["Skala Prioritas"]   = (
        pd.to_numeric(df["Skala Prioritas"], errors="coerce").astype("Int64")
    )
    df["KPI %"]           = (df["Pencapaian KPI"] * 100).round(2)
    df["Region"]          = df["RO"].str.extract(r"Region \d+ - (.+)").fillna(df["RO"])
    df["Prioritas Label"] = df["Skala Prioritas"].map(PRIORITAS_LABEL_FULL)
    df["Durasi Label"]    = df["Durasi Kekosongan"].apply(
        lambda x: f"{int(x)} minggu" if pd.notna(x) else "—"
    )

    # Extract tanggal dari nama file
    try:
        fname = str(path) if not hasattr(path, "name") else path.name
        m = re.search(r"(\d{1,2})_([A-Za-z]+)_(\d{4})", fname)
        tanggal = f"{m.group(1)} {m.group(2)} {m.group(3)}" if m else "—"
    except Exception:
        tanggal = "—"
    df.attrs["tanggal"] = tanggal

    return df


@st.cache_data(show_spinner="Memuat data default...")
def _load_default() -> pd.DataFrame:
    """Cached load for the default bundled Excel file."""
    return _parse_excel("Prioritas_Pengisian_KC_dan_KCP_12_Juni_2026_DUMMY.xlsx")


def load_data(source=None) -> pd.DataFrame:
    """
    Load data from default file (cached) or user-uploaded BytesIO (not cached).
    Upload bypass cache intentionally so new file always replaces old data.
    """
    if source is None:
        return _load_default()
    # User-uploaded: read bytes, parse fresh every time (no cache)
    if hasattr(source, "read"):
        source = io.BytesIO(source.read())
    return _parse_excel(source)


def filter_data(df: pd.DataFrame, *, uko, regions, prioritas, kuadran) -> pd.DataFrame:
    if not uko or not regions or not prioritas or not kuadran:
        return df.iloc[0:0].copy()
    mask = (
        df["UKO"].isin(uko) &
        df["RO"].isin(regions) &
        df["Skala Prioritas"].isin(prioritas) &
        df["Kuadran"].isin(kuadran)
    )
    return df[mask].copy()


def compute_kpis(df: pd.DataFrame) -> dict:
    if df.empty:
        return {"total":0,"total_kc":0,"total_kcp":0,"p1":0,
                "avg_durasi":0,"max_durasi":0,"max_durasi_nm":"—","avg_kpi":0}
    top = df.nlargest(1, "Durasi Kekosongan")
    return {
        "total":         len(df),
        "total_kc":      len(df[df["UKO"]=="KC"]),
        "total_kcp":     len(df[df["UKO"]=="KCP"]),
        "p1":            len(df[df["Skala Prioritas"]==1]),
        "avg_durasi":    round(df["Durasi Kekosongan"].mean(), 1),
        "max_durasi":    int(top["Durasi Kekosongan"].iloc[0]),
        "max_durasi_nm": top["Nama UKO"].iloc[0],
        "avg_kpi":       round(df["KPI %"].mean(), 1),
    }
