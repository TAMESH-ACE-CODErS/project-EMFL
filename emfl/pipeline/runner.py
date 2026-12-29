from emfl.core import queue
from emfl.pipeline.checkpoints import load_checkpoint, mark_done, save_checkpoint
from emfl.pipeline.steps import STEP_ORDER, STEPS


def run_pipeline(settings, job_id: str, ctx: dict | None = None) -> dict:
    data = load_checkpoint(settings, job_id)
    for name in STEP_ORDER:
        step_state = data.get("steps", {}).get(name)
        if step_state and step_state.get("status") == "done":
            continue
        if queue.is_paused(settings, job_id):
            break
        result = STEPS[name](ctx or {})
        mark_done(data, name, result)
        save_checkpoint(settings, job_id, data)
    return data
