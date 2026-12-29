from dataclasses import dataclass
from typing import Protocol


@dataclass
class Health:
    ok: bool
    detail: str = ""


class Provider(Protocol):
    name: str

    def health(self) -> Health: ...


class LLMProvider(Protocol):
    name: str

    def health(self) -> Health: ...

    def generate_script(self, brief: dict) -> dict: ...


class ImageProvider(Protocol):
    name: str

    def health(self) -> Health: ...

    def generate(self, request: dict) -> dict: ...


class VideoProvider(Protocol):
    name: str

    def health(self) -> Health: ...

    def generate(self, request: dict) -> dict: ...


class TTSProvider(Protocol):
    name: str

    def health(self) -> Health: ...

    def synthesize(self, request: dict) -> dict: ...


class STTProvider(Protocol):
    name: str

    def health(self) -> Health: ...

    def transcribe(self, request: dict) -> dict: ...


class MediaAssembler(Protocol):
    name: str

    def health(self) -> Health: ...

    def render_animatic(self, plan: dict) -> dict: ...

    def render_final(self, plan: dict) -> dict: ...
