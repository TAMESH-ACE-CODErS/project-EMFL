from emfl.providers.base import Health


class MockLLM:
    name = "mock-llm"

    def health(self) -> Health:
        return Health(ok=True)

    def generate_script(self, brief: dict) -> dict:
        return {"title": "Untitled (mock)", "description": "Mock script", "tags": [], "language": "en", "shots": []}


class MockImage:
    name = "mock-image"

    def health(self) -> Health:
        return Health(ok=True)

    def generate(self, request: dict) -> dict:
        return {"status": "mock", "width": request.get("width"), "height": request.get("height"), "seed": request.get("seed", 0)}


class MockVideo:
    name = "mock-video"

    def health(self) -> Health:
        return Health(ok=True)

    def generate(self, request: dict) -> dict:
        return {"status": "mock", "duration": request.get("duration")}


class MockTTS:
    name = "mock-tts"

    def health(self) -> Health:
        return Health(ok=True)

    def synthesize(self, request: dict) -> dict:
        return {"status": "mock", "wav": None, "words": []}


class MockSTT:
    name = "mock-stt"

    def health(self) -> Health:
        return Health(ok=True)

    def transcribe(self, request: dict) -> dict:
        return {"status": "mock", "words": []}


class MockAssembler:
    name = "mock-assembler"

    def health(self) -> Health:
        return Health(ok=True)

    def render_animatic(self, plan: dict) -> dict:
        return {"status": "mock", "path": None}

    def render_final(self, plan: dict) -> dict:
        return {"status": "mock", "paths": []}
