STEP_ORDER = ("script", "voice", "captions", "visuals", "animatic", "render", "release_gate")


def _stub_step(name: str):
    def run(ctx: dict) -> dict:
        return {"status": "stub", "step": name, "detail": f"{name} is scaffold-only"}

    return run


STEPS = {name: _stub_step(name) for name in STEP_ORDER}
