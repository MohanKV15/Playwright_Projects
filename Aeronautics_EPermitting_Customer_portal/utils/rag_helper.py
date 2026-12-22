import logging
import sys
from pathlib import Path
from typing import Optional
from utils.config import Config

logger = logging.getLogger("RagHelper")


def analyze_failure_with_rag(test_name: str, error_text: str) -> Optional[str]:
    """
    Delegates failure diagnostics to the workspace QARagEngine (LangChain + ChromaDB)
    when ENABLE_RAG_DIAGNOSTICS=true and OPENAI_API_KEY is configured.
    """
    if not Config.ENABLE_RAG_DIAGNOSTICS:
        return None

    workspace_root = Config.WORKSPACE_ROOT
    if str(workspace_root) not in sys.path:
        sys.path.insert(0, str(workspace_root))

    try:
        from utils.rag_engine import QARagEngine

        engine = QARagEngine(workspace_root=workspace_root)
        if not engine.is_available():
            logger.debug("RAG engine unavailable (missing OPENAI_API_KEY or dependencies).")
            return None

        if hasattr(engine, "diagnose_failure"):
            return engine.diagnose_failure(test_name=test_name, error_log=error_text)
    except Exception as exc:
        logger.debug(f"RAG failure diagnostics skipped: {exc}")
    return None

