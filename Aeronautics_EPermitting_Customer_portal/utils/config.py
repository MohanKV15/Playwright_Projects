import os
from pathlib import Path


class Config:
    """Centralized configuration for Aeronautics E-Permitting Customer Portal."""

    PROJECT_ROOT = Path(__file__).resolve().parent.parent
    WORKSPACE_ROOT = PROJECT_ROOT.parent
    DOWNLOADS_DIR = PROJECT_ROOT / "downloads"
    REPORTS_DIR = PROJECT_ROOT / "reports"
    AUTH_DIR = PROJECT_ROOT / ".auth"
    TESTDATA_DIR = PROJECT_ROOT / "testdata"

    BASE_HOST = (
        os.getenv("BASE_URL")
        or os.getenv("AERO_BASE_URL")
        or "https://u-njaerocp.bemcorp.net"
    ).rstrip("/")
    BASE_URL = BASE_HOST
    LOGIN_URL = f"{BASE_HOST}/Home/AccountEntra"
    DASHBOARD_URL = f"{BASE_HOST}/Portal/Page/Index/4321CustomerPortalDashboardFull"

    # Default Credentials
    DEFAULT_USER = os.getenv("AERO_USER", "bmalik@ssdbtech.com")
    DEFAULT_PASSWORD = os.getenv("AERO_PASSWORD", "Security@#")

    # Timeouts & Viewport Settings
    TIMEOUT = int(os.getenv("DEFAULT_TIMEOUT", "30000"))
    NAVIGATION_TIMEOUT = int(os.getenv("NAVIGATION_TIMEOUT", "45000"))
    ZOOM_PERCENT = int(os.getenv("ZOOM_PERCENT", "67"))

    # Optional RAG Failure Diagnostics
    ENABLE_RAG_DIAGNOSTICS = os.getenv("ENABLE_RAG_DIAGNOSTICS", "false").strip().lower() in {
        "1",
        "true",
        "yes",
        "on",
    }

