import importlib
import json
import logging
import re
from pathlib import Path

log = logging.getLogger(__name__)

MODULE_NAME = re.compile(r"^[a-z][a-z0-9_]*$")


def mount_modules(app, config_path) -> list[dict]:
    config = json.loads(Path(config_path).read_text(encoding="utf-8"))
    report: list[dict] = []
    entries = sorted(config.get("modules", {}).items(), key=lambda item: item[1].get("order", 999))
    for name, meta in entries:
        label = meta.get("label", name)
        if not meta.get("enabled") or not MODULE_NAME.match(name):
            report.append({"name": name, "label": label, "enabled": False, "status": "disabled"})
            continue
        try:
            module = importlib.import_module(f"emfl.modules.{name}.router")
            app.include_router(module.router)
            report.append({"name": name, "label": label, "enabled": True, "status": "mounted"})
        except ModuleNotFoundError:
            log.warning("module not found: %s", name)
            report.append({"name": name, "label": label, "enabled": True, "status": "missing"})
        except Exception:
            log.exception("module failed: %s", name)
            report.append({"name": name, "label": label, "enabled": True, "status": "error", "detail": name})
    app.state.module_report = report
    return report
