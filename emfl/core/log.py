import logging
import sys


def setup_logging(settings) -> None:
    root = logging.getLogger()
    if root.handlers:
        return
    formatter = logging.Formatter("%(asctime)s %(levelname)s %(name)s: %(message)s")

    stream_handler = logging.StreamHandler(sys.stdout)
    stream_handler.setFormatter(formatter)
    root.addHandler(stream_handler)

    settings.logs_dir.mkdir(parents=True, exist_ok=True)
    file_handler = logging.FileHandler(settings.logs_dir / "emfl.log")
    file_handler.setFormatter(formatter)
    root.addHandler(file_handler)
