from typing import Optional
from ..domain.entities import Operative, Alignment
from ..ports.repositories import OperativeRepository

class RecruitmentService:
    def __init__(self, operative_repo: OperativeRepository):
        self.repo = operative_repo

    def register_candidate(self, nickname: str, mac: str) -> Operative:
        # Check existing
        existing = self.repo.get_by_mac(mac)
        if existing:
            # Maybe update nickname?
            return existing
            
        # Create new
        new_op = Operative(nickname=nickname, mac_address=mac)
        self.repo.save(new_op)
        return new_op

    def process_ethical_choice(self, oid: str, choice: str) -> dict:
        op = self.repo.get_by_id(oid)
        if not op:
            return {"status": "ERROR", "msg": "Operative not found"}

        # Use Ethics Domain Logic (Here simple logic for now, or call EthicsContext)
        # Ideally: EthicsService.evaluate(op, choice)
        
        if choice in ["HACKER", "PROTECTIVE"]:
            op.set_alignment(Alignment.LAWFUL)
            op.add_xp(100)
            msg = "Accepted. Welcome to the White Hats."
        elif choice in ["CRACKER", "DESTRUCTIVE"]:
            op.set_alignment(Alignment.CHAOTIC)
            op.add_xp(-50)
            msg = "Rejected. Destructive mindset detected."
        else:
            return {"status": "UNKNOWN"}
            
        self.repo.save(op)
        return {"status": "OK", "msg": msg, "alignment": op.alignment.value}
