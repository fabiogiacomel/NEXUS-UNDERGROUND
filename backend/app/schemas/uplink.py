from pydantic import BaseModel

class TokenHandshake(BaseModel):
    mac_address: str
    secret_token: str # Para evitar acessos fora do app

class EthicalChoiceInput(BaseModel):
    task_id: str
    decision: str # "BLUE_PILL", "RED_PILL", "CRACKER", "HACKER"
    session_id: str # Legacy support, or extract from token later

class CommandInput(BaseModel):
    session_id: str
    task_id: str
    command_line: str # "ls -la", "ping 192.168.0.1"
