"""Educational local prototype. Synthetic data only; not an aviation simulator."""
from dataclasses import dataclass, field
from datetime import datetime, timezone
from enum import Enum
import csv
class State(str, Enum):
    READY="Ready"; RUNNING="Running"; PAUSED="Paused"; ENDED="Ended"
class InvalidTransition(Exception): pass
def stamp(): return datetime.now(timezone.utc).isoformat(timespec="seconds")
@dataclass
class TrainingSession:
    session_id:str
    instructor:str="instructor_demo"
    state:State=State.READY
    events:list=field(default_factory=list)
    activity:list=field(default_factory=list)
    def _move(self,allowed,new,action):
        if self.state not in allowed: raise InvalidTransition(f"Cannot {action} from {self.state.value}")
        old=self.state; self.state=new
        self.activity.append(dict(timestamp=stamp(),session_id=self.session_id,actor=self.instructor,action=action,old_state=old.value,new_state=new.value))
    def start(self): self._move({State.READY},State.RUNNING,"START")
    def pause(self): self._move({State.RUNNING},State.PAUSED,"PAUSE")
    def resume(self): self._move({State.PAUSED},State.RUNNING,"RESUME")
    def end(self): self._move({State.RUNNING,State.PAUSED},State.ENDED,"END")
    def generate_event(self,event_type="TRAINING_EVENT"):
        if self.state != State.RUNNING: return False
        n=len(self.events)+1; self.events.append(dict(event_id=f"{self.session_id}-EV{n:04d}",session_id=self.session_id,event_type=event_type,timestamp=stamp())); return True
    def export_csv(self,filename="session_events.csv"):
        fields=["event_id","session_id","event_type","timestamp"]
        with open(filename,"w",newline="",encoding="utf-8") as f:
            w=csv.DictWriter(f,fieldnames=fields); w.writeheader(); w.writerows(self.events)
        return filename
if __name__=="__main__":
    s=TrainingSession("DEMO-001"); s.start(); s.generate_event("RADIO_CALL"); s.pause(); print("Event generated while paused?",s.generate_event("MUST_NOT_APPEAR")); s.resume(); s.generate_event("SCENARIO_EVENT"); s.end(); print("Final state:",s.state.value,"| Events:",len(s.events)); print("Activity:",s.activity); s.export_csv(); print("Exported session_events.csv")
