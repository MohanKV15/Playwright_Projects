import logging
import os
import shutil
import subprocess
import sys
import time
from pathlib import Path
import pytest
from playwright.sync_api import Browser, Page

PROJECT_ROOT = Path(__file__).resolve().parent
if str(PROJECT_ROOT) not in sys.path:
    sys.path.insert(0, str(PROJECT_ROOT))

# Load environment variables
try:
    from dotenv import load_dotenv

    load_dotenv()
    load_dotenv(PROJECT_ROOT / ".env")
except Exception:
    pass

from utils.config import Config
from utils.rag_helper import analyze_failure_with_rag
from pages.login.login_page import LoginPage

logger = logging.getLogger(__name__)

# Register Page Object Fixtures
pytest_plugins = ["fixtures.page_fixtures"]

AUTH_DIR = Config.AUTH_DIR
REPORTS_DIR = Config.REPORTS_DIR
DEBUG_ARTIFACTS_DIR = REPORTS_DIR / "debug_artifacts"

AUTH_DIR.mkdir(parents=True, exist_ok=True)
REPORTS_DIR.mkdir(parents=True, exist_ok=True)
DEBUG_ARTIFACTS_DIR.mkdir(parents=True, exist_ok=True)


def _add_zoom_script(page: Page) -> None:
    """Applies configured zoom (67%) across all pages without layout margin/width distortion."""
    page.add_init_script(
        f"""
        (() => {{
            const applyZoom = () => {{
                if (document.body) {{
                    document.body.style.zoom = '{Config.ZOOM_PERCENT}%';
                }} else {{
                    setTimeout(applyZoom, 10);
                }}
            }};
            if (document.readyState === 'loading') {{
                document.addEventListener('DOMContentLoaded', applyZoom, {{ once: true }});
            }} else {{
                applyZoom();
            }}
            window.addEventListener('load', applyZoom);
        }})();
        """
    )


def _maximize_window(context, page: Page) -> None:
    """Maximizes the Chromium window via CDP so headed runs always open full-screen."""
    try:
        cdp = context.new_cdp_session(page)
        win = cdp.send("Browser.getWindowForTarget")
        cdp.send(
            "Browser.setWindowBounds",
            {"windowId": win["windowId"], "bounds": {"windowState": "maximized"}},
        )
        cdp.detach()
    except Exception:
        pass


def pytest_configure(config):
    """Cleans up previous Allure results before execution."""
    if not hasattr(config, "workerinput"):
        allure_results_dir = REPORTS_DIR / "allure-results"
        if allure_results_dir.exists():
            for item in allure_results_dir.iterdir():
                try:
                    if item.is_file():
                        item.unlink()
                    elif item.is_dir():
                        shutil.rmtree(item)
                except Exception:
                    pass


@pytest.fixture(scope="session")
def browser_type_launch_options(pytestconfig):
    """Determines headless mode considering CLI --headed and PW_HEADLESS flag."""
    is_cli_headed = False
    try:
        is_cli_headed = pytestconfig.getoption("headed", False)
    except Exception:
        pass
    is_headless = not is_cli_headed and (
        os.getenv("PW_HEADLESS", "false").strip().lower() in {"1", "true", "yes", "on"}
    )
    return {"headless": is_headless}


@pytest.fixture(scope="session")
def browser_type_launch_args(browser_type_launch_args):
    """Launches browser maximized without device-scale-factor clipping."""
    return {
        **browser_type_launch_args,
        "args": ["--start-maximized"],
    }


@pytest.fixture(scope="session")
def browser_context_args(browser_context_args):
    """Forces browser to use full available screen width without viewport clipping."""
    return {
        **browser_context_args,
        "viewport": None,
        "ignore_https_errors": True,
    }


def _finalize_context_with_artifacts(request, context, page, trace_path: Path) -> None:
    """Captures failure screenshot, Playwright trace, and optional RAG diagnosis before teardown."""
    test_name = request.node.name.replace("[", "_").replace("]", "_")
    worker_id = os.getenv("PYTEST_XDIST_WORKER", "gw0")
    failed = hasattr(request.node, "rep_call") and request.node.rep_call.failed

    try:
        if failed:
            context.tracing.stop(path=str(trace_path))
            try:
                import allure

                screenshot_path = DEBUG_ARTIFACTS_DIR / f"{test_name}_{worker_id}.png"
                page.screenshot(path=str(screenshot_path), full_page=True)
                allure.attach.file(
                    str(screenshot_path),
                    name=f"Failure Screenshot ({test_name})",
                    attachment_type=allure.attachment_type.PNG,
                )
                if trace_path.exists():
                    allure.attach.file(
                        str(trace_path),
                        name=f"Playwright Trace ({test_name})",
                        attachment_type="application/zip",
                    )

                err_text = str(getattr(request.node.rep_call, "longreprtext", ""))
                rag_summary = analyze_failure_with_rag(test_name=test_name, error_text=err_text)
                if rag_summary:
                    allure.attach(
                        rag_summary,
                        name="RAG Failure Diagnosis",
                        attachment_type=allure.attachment_type.TEXT,
                    )
            except Exception as e:
                logger.warning(f"Failure attachment note: {e}")
        else:
            context.tracing.stop()
    except Exception:
        try:
            context.tracing.stop()
        except Exception:
            pass

    page.close()
    context.close()


@pytest.fixture(scope="function")
def unauth_page(browser: Browser, request) -> Page:
    """Isolated unauthenticated Page fixture for Login & negative authentication tests."""
    test_name = request.node.name.replace("[", "_").replace("]", "_")
    worker_id = os.getenv("PYTEST_XDIST_WORKER", "gw0")
    trace_path = DEBUG_ARTIFACTS_DIR / f"{test_name}_{worker_id}.zip"

    context = browser.new_context(viewport=None, ignore_https_errors=True)
    context.tracing.start(screenshots=True, snapshots=True, sources=True)
    page = context.new_page()
    _maximize_window(context, page)
    page.set_default_timeout(Config.TIMEOUT)
    page.set_default_navigation_timeout(Config.NAVIGATION_TIMEOUT)
    _add_zoom_script(page)

    yield page
    _finalize_context_with_artifacts(request, context, page, trace_path)


def _register_session_timeout_handler(page: Page) -> None:
    """Auto-clicks 'Continue' on the session-expiry dialog so tests never block mid-flow."""
    session_dialog = page.locator(".k-dialog:visible, .k-window:visible").filter(
        has_text="session will expire"
    )

    def _on_session_expiring() -> None:
        continue_btn = session_dialog.locator("button, a, .k-button").filter(
            has_text="Continue"
        ).first
        if continue_btn.is_visible():
            logger.info("Session expiry popup detected. Clicking 'Continue' to keep session alive...")
            continue_btn.click(force=True)
            page.wait_for_timeout(500)
        # If the session was already invalidated and redirected to Login, re-authenticate
        if page.locator("#Email").is_visible():
            logger.info("Session expired and redirected to Login. Performing fresh re-login...")
            login_p = LoginPage(page)
            login_p.login(email=Config.DEFAULT_USER, password=Config.DEFAULT_PASSWORD)
            login_p.verify_successful_login(timeout_ms=60000)

    page.add_locator_handler(session_dialog, _on_session_expiring)


@pytest.fixture(scope="function")
def page(browser: Browser, request) -> Page:
    """Isolated authenticated Page fixture performing a fresh login for every test case."""
    test_name = request.node.name.replace("[", "_").replace("]", "_")
    worker_id = os.getenv("PYTEST_XDIST_WORKER", "gw0")
    trace_path = DEBUG_ARTIFACTS_DIR / f"{test_name}_{worker_id}.zip"

    if trace_path.exists():
        try:
            trace_path.unlink()
        except Exception:
            pass

    context = browser.new_context(viewport=None, ignore_https_errors=True)
    context.tracing.start(screenshots=True, snapshots=True, sources=True)
    page = context.new_page()
    _maximize_window(context, page)
    page.set_default_timeout(Config.TIMEOUT)
    page.set_default_navigation_timeout(Config.NAVIGATION_TIMEOUT)
    _add_zoom_script(page)
    _register_session_timeout_handler(page)

    # Stagger logins across parallel workers so multiple browsers don't slam /Home/AccountEntra at once
    lock_file = AUTH_DIR / "login.lock"
    while True:
        try:
            fd = os.open(str(lock_file), os.O_CREAT | os.O_EXCL | os.O_RDWR)
            os.close(fd)
            break
        except FileExistsError:
            time.sleep(0.5)

    try:
        login_p = LoginPage(page)
        login_p.navigate_to_login()
        login_p.login(email=Config.DEFAULT_USER, password=Config.DEFAULT_PASSWORD)
        login_p.verify_successful_login(timeout_ms=60000)
    finally:
        if lock_file.exists():
            try:
                lock_file.unlink()
            except Exception:
                pass

    yield page
    _finalize_context_with_artifacts(request, context, page, trace_path)


@pytest.hookimpl(tryfirst=True, hookwrapper=True)
def pytest_runtest_makereport(item, call):
    outcome = yield
    rep = outcome.get_result()
    setattr(item, f"rep_{rep.when}", rep)


def pytest_sessionfinish(session, exitstatus):
    """Automatically generates Allure HTML report at the conclusion of test run."""
    allure_results = REPORTS_DIR / "allure-results"
    allure_report = REPORTS_DIR / "allure-report"

    local_allure = r"C:\Users\Mohan(QAQC)\allure-2.45.0\bin"
    env = os.environ.copy()
    if os.path.exists(local_allure):
        env["PATH"] = f"{local_allure};" + env.get("PATH", "")

    try:
        subprocess.run(
            f'allure generate "{allure_results}" -o "{allure_report}" --clean',
            shell=True,
            env=env,
            capture_output=True,
            text=True,
        )
        print(f"\n[ALLURE AUTO-GENERATE] Generated HTML report at: {allure_report}/index.html")
    except Exception as e:
        print(f"\n[ALLURE AUTO-GENERATE NOTE] Could not generate Allure report: {e}")

