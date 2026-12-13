import unittest
from web_app import SimulationService
from simulation import InvalidTransition, State


class SimulationServiceTests(unittest.TestCase):
    def setUp(self):
        self.service = SimulationService()

    def test_initial_dashboard_state_is_ready(self):
        data = self.service.snapshot()
        self.assertEqual(data["state"], "Ready")
        self.assertTrue(data["controls"]["start"])
        self.assertFalse(data["controls"]["pause"])

    def test_pause_disables_event_generation(self):
        self.service.action("start")
        self.service.add_event("RADIO_CALL")
        self.service.action("pause")
        result = self.service.add_event("SCENARIO_TRIGGER")
        self.assertFalse(result["created"])
        self.assertEqual(result["snapshot"]["event_count"], 1)
        self.assertFalse(result["snapshot"]["controls"]["generate_event"])

    def test_resume_reenables_event_generation_and_preserves_history(self):
        self.service.action("start")
        self.service.add_event("RADIO_CALL")
        session_id = self.service.session.session_id
        self.service.action("pause")
        self.service.action("resume")
        result = self.service.add_event("INSTRUCTOR_NOTE")
        self.assertTrue(result["created"])
        self.assertEqual(result["snapshot"]["session_id"], session_id)
        self.assertEqual(result["snapshot"]["event_count"], 2)

    def test_invalid_action_is_rejected(self):
        with self.assertRaises(InvalidTransition):
            self.service.action("pause")
        self.assertEqual(self.service.session.state, State.READY)

    def test_unknown_event_type_is_rejected(self):
        self.service.action("start")
        with self.assertRaises(ValueError):
            self.service.add_event("REAL_RADAR_DATA")

    def test_reset_creates_new_session_and_clears_records(self):
        old_id = self.service.session.session_id
        self.service.action("start")
        self.service.add_event("RADIO_CALL")
        new_state = self.service.reset()
        self.assertNotEqual(new_state["session_id"], old_id)
        self.assertEqual(new_state["state"], "Ready")
        self.assertEqual(new_state["event_count"], 0)

    def test_csv_export_has_header_and_event_row(self):
        self.service.action("start")
        self.service.add_event("SYSTEM_MESSAGE")
        exported = self.service.csv_export()
        self.assertIn("event_id,session_id,event_type,timestamp", exported)
        self.assertIn("SYSTEM_MESSAGE", exported)


if __name__ == "__main__":
    unittest.main(verbosity=2)
