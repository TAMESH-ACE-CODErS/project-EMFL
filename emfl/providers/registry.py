import json
from pathlib import Path

from emfl.providers.mock import MockAssembler, MockImage, MockLLM, MockSTT, MockTTS, MockVideo

CAPABILITIES = ("llm", "image", "video", "tts", "stt", "media_assembler")

MOCKS = {
    "llm": MockLLM,
    "image": MockImage,
    "video": MockVideo,
    "tts": MockTTS,
    "stt": MockSTT,
    "media_assembler": MockAssembler,
}


class ProviderRegistry:
    def __init__(self, requested: dict):
        self.requested = dict(requested)
        self._instances: dict[str, object] = {}
        for cap in CAPABILITIES:
            req = self.requested.get(cap, "mock")
            impl = MOCKS.get(req) or MOCKS[cap]
            self._instances[cap] = impl()

    def get(self, capability: str):
        return self._instances[capability]

    def status(self) -> list[dict]:
        out: list[dict] = []
        for cap in CAPABILITIES:
            req = self.requested.get(cap, "mock")
            out.append(
                {
                    "capability": cap,
                    "requested": req,
                    "name": self._instances[cap].name,
                    "status": "healthy",
                    "mode": "mock",
                    "cost": "₹0.00",
                }
            )
        return out


def build_registry(settings) -> ProviderRegistry:
    data = json.loads(Path(settings.profiles_file).read_text(encoding="utf-8"))
    profiles = data.get("profiles", {})
    profile = profiles.get(settings.profile) or profiles.get(data.get("default", "TEAM_MOCK"))
    if profile is None:
        raise ValueError(f"unknown profile: {settings.profile}")
    return ProviderRegistry(profile.get("providers", {}))
