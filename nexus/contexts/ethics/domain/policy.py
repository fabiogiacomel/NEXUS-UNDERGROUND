from dataclasses import dataclass

@dataclass
class EthicalPolicy:
    description: str
    reward_xp: int
    alignment_effect: str # "LAWFUL", "CHAOTIC"

class ArbiterRuleBook:
    def evaluate(self, choice: str) -> EthicalPolicy:
        if choice in ["HACKER", "PROTECTIVE"]:
            return EthicalPolicy("Constructive Action", 100, "LAWFUL")
        elif choice in ["CRACKER", "DESTRUCTIVE"]:
            return EthicalPolicy("Destructive Action", -50, "CHAOTIC")
        return EthicalPolicy("Neutral", 0, "NEUTRAL")
