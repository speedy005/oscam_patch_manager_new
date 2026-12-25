"""Presentation-only state for the shared task indicator.

An action's return is not proof of completion. Actual task progress remains
the responsibility of the existing task callbacks and worker signals.
"""

class ActivityDisplay:
    def __init__(self):
        self.generation = 0
        self.caption = None
        self.busy = False

    def begin(self, caption):
        self.generation += 1
        self.caption = caption
        self.busy = True
        return self.generation

    def clear(self):
        self.generation += 1
        self.caption = None
        self.busy = False

    def active_for(self, ticket):
        return self.busy and self.generation == ticket

    def settle(self, ticket, caption):
        if not self.active_for(ticket):
            return False
        self.caption = caption
        self.busy = False
        return True


def visible_action(owner, callback, title):
    """Invoke an existing callback once, without interpreting its return value."""
    bar = getattr(owner, "progress_bar", None)
    hide = getattr(owner, "hide_final_label", None)
    if callable(hide):
        hide()
    if bar is None:
        return callback()
    for name in ("_idle_anim", "_idle_sleep_timer"):
        timer = getattr(owner, name, None)
        if timer is not None:
            timer.stop()
    ticket = bar.begin_activity(title)
    try:
        return callback()
    finally:
        bar.finish_activity(ticket, owner)
