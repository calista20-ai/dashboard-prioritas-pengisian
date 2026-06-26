# ─────────────────────────────────────────────────────────────────────────────
# Design Tokens — BRI Nusantara Blue 2025
# Single source of truth. Import everywhere, hardcode nowhere.
# ─────────────────────────────────────────────────────────────────────────────

# ── Brand ─────────────────────────────────────────────────────────────────────
BRI_NUSANTARA  = "#0857C3"
BRI_CAKRAWALA  = "#307FE2"
BRI_MENTARI    = "#71C5EB"
BRI_TINT       = "#EBF2FB"

# ── Semantic ──────────────────────────────────────────────────────────────────
COLOR_DANGER   = "#C0392B"
COLOR_WARNING  = "#D4801A"
COLOR_INFO     = BRI_CAKRAWALA
COLOR_SUCCESS  = "#27AE60"

COLOR_DANGER_BG  = "#FEF2F2"
COLOR_WARNING_BG = "#FEF3D9"
COLOR_INFO_BG    = BRI_TINT
COLOR_SUCCESS_BG = "#EBF5E1"

# ── Neutral ───────────────────────────────────────────────────────────────────
GRAY_50  = "#F8F9FA"
GRAY_100 = "#F1F3F4"
GRAY_200 = "#E8EAED"
GRAY_400 = "#9AA0A6"
GRAY_600 = "#5F6368"
GRAY_900 = "#202124"
WHITE    = "#FFFFFF"

# ── Priority ──────────────────────────────────────────────────────────────────
PRIORITAS_COLOR = {1: COLOR_DANGER, 2: COLOR_WARNING, 3: BRI_CAKRAWALA, 4: COLOR_SUCCESS}
PRIORITAS_BG    = {1: COLOR_DANGER_BG, 2: COLOR_WARNING_BG, 3: BRI_TINT, 4: COLOR_SUCCESS_BG}
PRIORITAS_LABEL_FULL = {
    1: "Prioritas 1 – Sangat Mendesak",
    2: "Prioritas 2 – Mendesak",
    3: "Prioritas 3 – Normal",
    4: "Prioritas 4 – Rendah",
}

# ── Kuadran ───────────────────────────────────────────────────────────────────
KUADRAN_COLOR = {"A": COLOR_SUCCESS, "B": BRI_CAKRAWALA, "C": COLOR_WARNING, "D": COLOR_DANGER}
KUADRAN_BG    = {"A": COLOR_SUCCESS_BG, "B": BRI_TINT, "C": COLOR_WARNING_BG, "D": COLOR_DANGER_BG}
KUADRAN_TEXT  = {"A": "#3B6D11", "B": "#185FA5", "C": "#854F0B", "D": "#991B1B"}

# ── UKO ───────────────────────────────────────────────────────────────────────
UKO_COLOR = {"KC": BRI_NUSANTARA, "KCP": BRI_CAKRAWALA}

# ── Chart ─────────────────────────────────────────────────────────────────────
CHART_FONT       = dict(family="Inter, system-ui, sans-serif", size=12, color=GRAY_600)
CHART_MARGIN_SM  = dict(t=30, b=8,  l=8,  r=8)
CHART_MARGIN_MD  = dict(t=30, b=40, l=8,  r=8)
CHART_MARGIN_LG  = dict(t=30, b=72, l=8,  r=8)
CHART_HEIGHT_SM  = 300
CHART_HEIGHT_MD  = 360
CHART_HEIGHT_LG  = 400

# ── Thresholds ────────────────────────────────────────────────────────────────
DURASI_CRITICAL = 3
DURASI_WARNING_VAL = 1

# ── Spacing (used in styles) ──────────────────────────────────────────────────
SP = {"xs":"4px","sm":"8px","md":"12px","lg":"16px","xl":"24px","2xl":"32px"}

# ── Radius ────────────────────────────────────────────────────────────────────
RADIUS = {"sm":"6px","md":"8px","lg":"10px","xl":"14px"}
