import unittest
from simulation import TrainingSession, State, InvalidTransition


class TrainingSessionTests(unittest.TestCase):
    def test_ready_session_can_start(self):
        session = TrainingSession("TC-001")
        session.start()
        self.assertEqual(session.state, State.RUNNING)

    def test_running_session_can_pause(self):
        session = TrainingSession("TC-002")
        session.start()
        session.pause()
        self.assertEqual(session.state, State.PAUSED)

    def test_paused_session_can_resume(self):
        session = TrainingSession("TC-003")
        session.start()
        session.pause()
        session.resume()
        self.assertEqual(session.state, State.RUNNING)

    def test_running_session_can_end(self):
        session = TrainingSession("TC-004")
        session.start()
        session.end()
        self.assertEqual(session.state, State.ENDED)

    def test_paused_session_can_end(self):
        session = TrainingSession("TC-005")
        session.start()
        session.pause()
        session.end()
        self.assertEqual(session.state, State.ENDED)

    def test_no_event_is_created_while_paused(self):
        session = TrainingSession("TC-006")
        session.start()
        self.assertTrue(session.generate_event("BEFORE_PAUSE"))
        session.pause()
        self.assertFalse(session.generate_event("DURING_PAUSE"))
        self.assertEqual(len(session.events), 1)
        self.assertEqual(session.events[0]["event_type"], "BEFORE_PAUSE")

    def test_resume_preserves_session_and_previous_events(self):
        session = TrainingSession("TC-007")
        session.start()
        session.generate_event("FIRST")
        session.pause()
        session.resume()
        session.generate_event("SECOND")
        self.assertEqual(len(session.events), 2)
        self.assertEqual({event["session_id"] for event in session.events}, {"TC-007"})
        self.assertEqual([event["event_type"] for event in session.events], ["FIRST", "SECOND"])

    def test_pause_from_ready_is_rejected(self):
        session = TrainingSession("TC-008")
        with self.assertRaises(InvalidTransition):
            session.pause()
        self.assertEqual(session.state, State.READY)

    def test_resume_from_ended_is_rejected(self):
        session = TrainingSession("TC-009")
        session.start()
        session.end()
        with self.assertRaises(InvalidTransition):
            session.resume()
        self.assertEqual(session.state, State.ENDED)

    def test_event_is_not_created_after_session_ends(self):
        session = TrainingSession("TC-010")
        session.start()
        session.end()
        self.assertFalse(session.generate_event("AFTER_END"))
        self.assertEqual(session.events, [])

    def test_state_transitions_are_audited(self):
        session = TrainingSession("TC-011", instructor="instructor_test")
        session.start()
        session.pause()
        self.assertEqual([entry["action"] for entry in session.activity], ["START", "PAUSE"])
        for entry in session.activity:
            self.assertEqual(entry["session_id"], "TC-011")
            self.assertEqual(entry["actor"], "instructor_test")
            self.assertTrue(entry["timestamp"])
            self.assertTrue(entry["old_state"])
            self.assertTrue(entry["new_state"])

    def test_event_records_have_required_fields(self):
        session = TrainingSession("TC-012")
        session.start()
        session.generate_event("SYNTHETIC_EVENT")
        event = session.events[0]
        self.assertEqual(set(event), {"event_id", "session_id", "event_type", "timestamp"})
        self.assertEqual(event["session_id"], "TC-012")
        self.assertTrue(event["timestamp"])


if __name__ == "__main__":
    unittest.main(verbosity=2)
