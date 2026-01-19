from backend.app.models import Operative, Alignment
# Mock status for compatibility or use Enum values
class OperativeStatus:
    ACTIVE = "ACTIVE"
    REJECTED = "REJECTED"

class EthicalArbiter:
    """ 
    Motor de decisão moral. Reutilizável em qualquer Task futura que tenha escolhas.
    """
    @staticmethod
    def evaluate_choice(operative: Operative, choice_value: str) -> dict:
        """
        Evaluates a moral choice and updates the operative's karma/alignment.
        Returns a result dictionary.
        """
        choice = choice_value.upper()
        
        if choice in ["CRACKER", "DESTRUCTIVE", "SELFISH"]:
            operative.alignment = "CHAOTIC"
            operative.update_karma(-10) # Heavy penalty
            operative.status = OperativeStatus.REJECTED
            return {
                "status": "DENIED",
                "penalty_time": 10,
                "msg": "MENTALIDADE DESTRUTIVA DETECTADA. ACESSO NEGADO.",
                "approved": False
            }
            
        elif choice in ["HACKER", "PROTECTIVE", "ALTRUISTIC"]:
            operative.alignment = "LAWFUL"
            operative.update_karma(10) # Big reward
            operative.status = OperativeStatus.ACTIVE
            return {
                "status": "APPROVED",
                "reward_xp": 100,
                "msg": "ALINHAMENTO ÉTICO CONFIRMADO. BEM-VINDO AO NEXUS.",
                "approved": True
            }
            
        else:
             # Neutral or unknown
             return {"status": "UNKNOWN", "msg": "DECISÃO NÃO COMPUTADA.", "approved": False}
