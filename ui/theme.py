import customtkinter as ctk


# ==========================================
# APPLICATION CONFIGURATION
# ==========================================

APP_NAME = "RSA Multimedia"
APP_VERSION = "2.0.0"

WINDOW_WIDTH = 1280
WINDOW_HEIGHT = 800

MIN_WIDTH = 1000
MIN_HEIGHT = 650

SIDEBAR_WIDTH = 240


# ==========================================
# COLOR PALETTE
# ==========================================

class Colors:

    # Background
    BACKGROUND = "#F8FAFC"
    SURFACE = "#FFFFFF"
    SURFACE_HOVER = "#F1F5F9"

    # Sidebar
    SIDEBAR = "#0F172A"
    SIDEBAR_HOVER = "#1E293B"
    SIDEBAR_ACTIVE = "#334155"
    SIDEBAR_TEXT = "#CBD5E1"
    SIDEBAR_MUTED = "#94A3B8"

    # Primary
    PRIMARY = "#2563EB"
    PRIMARY_HOVER = "#1D4ED8"
    PRIMARY_LIGHT = "#EFF6FF"

    # Secondary
    SECONDARY = "#64748B"
    SECONDARY_HOVER = "#475569"

    # Typography
    TEXT_PRIMARY = "#0F172A"
    TEXT_SECONDARY = "#475569"
    TEXT_MUTED = "#64748B"
    TEXT_WHITE = "#FFFFFF"

    # Borders
    BORDER = "#E2E8F0"
    DIVIDER = "#E2E8F0"

    # Input
    INPUT_BG = "#FFFFFF"
    INPUT_BORDER = "#CBD5E1"
    INPUT_FOCUS = "#2563EB"
    PLACEHOLDER = "#94A3B8"

    # Success
    SUCCESS = "#16A34A"
    SUCCESS_HOVER = "#15803D"
    SUCCESS_LIGHT = "#F0FDF4"

    # Error
    ERROR = "#DC2626"
    ERROR_HOVER = "#B91C1C"
    ERROR_LIGHT = "#FEF2F2"

    # Warning
    WARNING = "#D97706"
    WARNING_LIGHT = "#FFFBEB"

    # Information
    INFO = "#0284C7"
    INFO_LIGHT = "#F0F9FF"


# ==========================================
# TYPOGRAPHY
# ==========================================

class Fonts:

    FAMILY = "Segoe UI"
    MONOSPACE = "Consolas"

    APP_TITLE = (FAMILY, 28, "bold")
    PAGE_TITLE = (FAMILY, 22, "bold")

    SECTION_TITLE = (FAMILY, 16, "bold")
    CARD_TITLE = (FAMILY, 14, "bold")

    BODY = (FAMILY, 13)
    BODY_BOLD = (FAMILY, 13, "bold")

    BUTTON = (FAMILY, 13, "bold")
    SIDEBAR = (FAMILY, 13)

    SMALL = (FAMILY, 11)
    CAPTION = (FAMILY, 10)

    KEY = (MONOSPACE, 14)
    CODE = (MONOSPACE, 13)

    STATISTIC = (FAMILY, 30, "bold")


# ==========================================
# SPACING SYSTEM
# ==========================================

class Spacing:

    XS = 4
    SM = 8
    MD = 12
    LG = 16
    XL = 24
    XXL = 32

    PAGE_PADDING = 24
    CARD_PADDING = 20


# ==========================================
# COMPONENT SIZES
# ==========================================

class Sizes:

    BUTTON_HEIGHT = 40
    INPUT_HEIGHT = 42

    SIDEBAR_BUTTON_HEIGHT = 44
    STATUS_BAR_HEIGHT = 36

    CARD_RADIUS = 12
    BUTTON_RADIUS = 8
    INPUT_RADIUS = 8

    BORDER_WIDTH = 1


# ==========================================
# APPLY APPLICATION THEME
# ==========================================

def apply_theme():

    ctk.set_appearance_mode("Light")

    ctk.set_default_color_theme("blue")
