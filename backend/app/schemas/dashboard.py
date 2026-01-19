from pydantic import BaseModel

class OperativePublicStatus(BaseModel):
    nickname: str
    status: str # "VERIFIED", "REJECTED"
    alignment: str

class TaskState(BaseModel):
    task_id: str
    current_step: str # "RECON", "WEAPONIZATION", "EXPLOIT"
    terminal_output: str # O feedback do comando
    glitch_effect: bool # Se deve tremer a tela
