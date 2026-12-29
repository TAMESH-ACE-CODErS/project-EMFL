import os
from dataclasses import dataclass
from pathlib import Path


def _parse_dotenv(path: Path) -> dict:
    data: dict = {}
    if not path.exists():
        return data
    for line in path.read_text(encoding="utf-8").splitlines():
        line = line.strip()
        if not line or line.startswith("#") or "=" not in line:
            continue
        key, _, value = line.partition("=")
        key = key.strip()
        value = value.strip().strip('"').strip("'")
        if key:
            data[key] = value
    return data


@dataclass(frozen=True)
class Settings:
    root: Path
    data_root: Path
    profile: str
    features_file: Path
    profiles_file: Path
    web_dir: Path

    @property
    def db_path(self) -> Path:
        return self.data_root / "data" / "emfl.db"

    @property
    def jobs_dir(self) -> Path:
        return self.data_root / "jobs"

    @property
    def checkpoints_dir(self) -> Path:
        return self.jobs_dir / "checkpoints"

    @property
    def logs_dir(self) -> Path:
        return self.data_root / "logs"

    @classmethod
    def from_root(cls, root: Path, overrides: dict | None = None) -> "Settings":
        env = _parse_dotenv(root / ".env")
        if overrides:
            env.update(overrides)

        def get(key: str, default: str) -> str:
            value = env.get(key)
            if value is None or not value.strip():
                return default
            return value.strip()

        data_root = Path(os.path.expandvars(get("EMFL_DATA_DIR", str(Path.home() / "EMFL"))))
        return cls(
            root=root,
            data_root=data_root,
            profile=get("EMFL_PROFILE", "TEAM_MOCK"),
            features_file=Path(get("EMFL_FEATURES_FILE", str(root / "config" / "features.json"))),
            profiles_file=Path(get("EMFL_PROFILES_FILE", str(root / "config" / "profiles.json"))),
            web_dir=root / "web",
        )


def load_settings(root: Path | None = None) -> Settings:
    if root is None:
        root = Path(__file__).resolve().parents[2]
    return Settings.from_root(root)
