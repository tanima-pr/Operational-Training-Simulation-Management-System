import unittest
from simulation import TrainingSession, State, InvalidTransition
class SessionTests(unittest.TestCase):
 def test_lifecycle(self):
  s=TrainingSession("A"); s.start(); s.pause(); s.resume(); s.end(); self.assertEqual(s.state,State.ENDED)
 def test_no_events_while_paused(self):
  s=TrainingSession("B"); s.start(); s.generate_event(); s.pause(); self.assertFalse(s.generate_event()); self.assertEqual(len(s.events),1)
 def test_resume_preserves_history(self):
  s=TrainingSession("C"); s.start(); s.generate_event("A"); s.pause(); s.resume(); s.generate_event("B"); self.assertEqual(len(s.events),2); self.assertEqual({e["session_id"] for e in s.events},{"C"})
 def test_invalid_pause(self):
  with self.assertRaises(InvalidTransition): TrainingSession("D").pause()
 def test_ended_cannot_resume(self):
  s=TrainingSession("E"); s.start(); s.end()
  with self.assertRaises(InvalidTransition): s.resume()
 def test_audit(self):
  s=TrainingSession("F"); s.start(); s.pause(); self.assertEqual([a["action"] for a in s.activity],["START","PAUSE"]); self.assertTrue(all(a["timestamp"] for a in s.activity))
if __name__=="__main__": unittest.main(verbosity=2)
