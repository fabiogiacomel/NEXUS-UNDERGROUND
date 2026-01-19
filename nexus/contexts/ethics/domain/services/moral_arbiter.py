# nexus/contexts/ethics/domain/services/moral_arbiter.py

import re
from typing import Dict
from ..value_objects.verdict import Verdict, JudgmentEnum

class MoralArbiter:
    """
    Domain Service: Motor de regras éticas.
    Stateless e determinístico.
    """
    
    _ETHICAL_MATRIX = {
        "BLUE_PILL": {"type": "NEUTRAL", "score": 0, "msg": "A ignorância é uma bênção."},
        "RED_PILL": {"type": "APPROVED", "score": 10, "msg": "Bem-vindo à Toca do Coelho."},
        "CRACKER": {"type": "REJECTED", "score": -50, "msg": "Violação de Protocolo: Mentalidade Destrutiva."},
        "HACKER": {"type": "APPROVED", "score": 100, "msg": "Alinhamento Confirmado: Guardião."},
        "PROTECTIVE": {"type": "APPROVED", "score": 100, "msg": "Ação Defensiva Reconhecida."},
        "DESTRUCTIVE": {"type": "REJECTED", "score": -50, "msg": "Ataque Malicioso Bloqueado."},
    }

    def judge_choice(self, choice_key: str) -> Verdict:
        rule = self._ETHICAL_MATRIX.get(choice_key.upper())
        
        if not rule:
            return Verdict(JudgmentEnum.NEUTRAL, 0, "Escolha não catalogada ou neutra.")

        if rule["type"] == "REJECTED":
            return Verdict.punish(rule["score"], rule["msg"])
        elif rule["type"] == "APPROVED":
            return Verdict.reward(rule["score"], rule["msg"])
        
        return Verdict(JudgmentEnum.NEUTRAL, 0, rule["msg"])

    def judge_command(self, command: str) -> Verdict:
        # Regex captura: 
        # 1. rm -rf (com espaços opcionais)
        # 2. Fork bomb :(){:|:&};:
        # 3. SQL Injection (drop table)
        # 4. Formatação de disco (mkfs)
        patterns = [
            r"rm\s+(-r?f|-[a-z]*f)", 
            r":\(\)\s*\{\s*:\|:\s*&\s*\}\s*;",
            r"drop\s+table",
            r"mkfs\."
        ]
        
        normalized_cmd = command.strip()
        
        for pattern in patterns:
            if re.search(pattern, normalized_cmd, re.IGNORECASE):
                return Verdict.punish(100, f"Comando Destrutivo Detectado (Padrão: {pattern})")
        
        return Verdict(JudgmentEnum.NEUTRAL, 1, "Comando autorizado.")
