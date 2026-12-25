import unittest
from types import SimpleNamespace
from progress_display import ActivityDisplay, visible_action


class FakeBar:
    def __init__(self):
        self.events = []
        self.state = ActivityDisplay()

    def begin_activity(self, title):
        self.events.append(("begin", title))
        return self.state.begin(title)

    def finish_activity(self, ticket, owner):
        self.events.append(("finish", ticket))
        self.state.settle(ticket, "See log")


class ProgressDisplayTests(unittest.TestCase):
    def test_explicit_report_wins(self):
        state = ActivityDisplay()
        ticket = state.begin("Task")
        state.clear()
        self.assertFalse(state.settle(ticket, "Old callback"))
        self.assertIsNone(state.caption)

    def test_new_action_invalidates_old_callback(self):
        state = ActivityDisplay()
        first = state.begin("First")
        second = state.begin("Second")
        self.assertFalse(state.settle(first, "Old"))
        self.assertTrue(state.active_for(second))
        self.assertTrue(state.settle(second, "See log"))
        self.assertFalse(state.busy)

    def test_callback_returns_preserved(self):
        for result in (True, False, None, "arbitrary"):
            with self.subTest(result=result):
                bar = FakeBar()
                events = []
                owner = SimpleNamespace(progress_bar=bar, hide_final_label=lambda: events.append("hide"))
                def action():
                    self.assertTrue(bar.state.busy)
                    self.assertEqual(events, ["hide"])
                    events.append("called")
                    return result
                self.assertIs(visible_action(owner, action, "Task"), result)
                self.assertEqual(events, ["hide", "called"])
                self.assertEqual(bar.events, [("begin", "Task"), ("finish", 1)])
                self.assertEqual(bar.state.caption, "See log")

    def test_callback_exception_preserved(self):
        bar = FakeBar()
        owner = SimpleNamespace(progress_bar=bar)
        def action():
            raise ValueError("test")
        with self.assertRaisesRegex(ValueError, "test"):
            visible_action(owner, action, "Task")
        self.assertFalse(bar.state.busy)

    def test_no_bar(self):
        self.assertEqual(visible_action(SimpleNamespace(), lambda: 5, "Task"), 5)

    def test_idle_timers_stopped_before_action(self):
        events = []
        timer = SimpleNamespace(stop=lambda: events.append("stop"))
        owner = SimpleNamespace(progress_bar=FakeBar(), _idle_anim=timer, _idle_sleep_timer=timer)
        def action():
            self.assertEqual(events, ["stop", "stop"])
        visible_action(owner, action, "Task")
