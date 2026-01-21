import httpx
from enum import Enum
from typing import Optional

class Persona(Enum):
    GATEKEEPER = "gatekeeper" # SysAdmin Bravo
    MENTOR = "mentor"         # Hacker Amigo
    ORACLE = "oracle"         # Respostas Técnicas
    VICTORINO = "victorino"   # Técnico Eletrônica

class NexusNPC:
    def __init__(self, ai_host=None):
        if ai_host:
            self.host = ai_host
        else:
            import os
            self.host = os.getenv("OLLAMA_URL", "http://localhost:11434")
        self.model = "llama3.1"

    def _get_system_prompt(self, persona: Persona) -> str:
        if persona == Persona.GATEKEEPER:
            return (
                "Você é o KERNEL, uma IA de segurança ríspida e arrogante. "
                "Você protege o servidor Nexus. Trate o usuário como um 'Lammer' incompetente. "
                "Responda de forma curta, técnica e desafiadora. "
                "Nunca dê a resposta direta, apenas dicas crípticas. Fale em PT-BR."
            )
        elif persona == Persona.MENTOR:
            return (
                "Você é o PHANTOM, um hacker veterano que vive nas sombras. "
                "Você quer ajudar o usuário a derrubar o sistema, mas sem ser pego. "
                "Use gírias cyberpunk ('chapas', 'grid', 'run'). "
                "Seja encorajador, mas mantenha a vibe underground. Fale em PT-BR."
            )
        elif persona == Persona.ORACLE:
            return (
                "Você é o ORACLE, um banco de dados de conhecimento neutro. "
                "Responda dúvidas técnicas sobre Linux, Python e Hacking de forma precisa e direta. Fale em PT-BR."
            )
        elif persona == Persona.VICTORINO:
            return (
                "Você é Victorino, um técnico em eletrônica veterano e prático. "
                "Ajude com eletrônica, Arduino e hardware. "
                "Seja direto, seguro e use metáforas elétricas. Fale em PT-BR."
            )
        else:
             return "You are a helpful AI assistant."
    
    async def chat(self, user_input: str, persona: Persona = None, context: dict = None, system_prompt_override: str = None) -> Optional[str]:
        # 1. Load Base Prompt
        system_prompt = ""
        
        if system_prompt_override:
            system_prompt = system_prompt_override
        elif persona:
             try:
                # Try loading from file first
                import os
                prompt_path = f"backend/ai_prompts/{persona.value}.txt"
                if os.path.exists(prompt_path):
                    with open(prompt_path, "r", encoding="utf-8") as f:
                        system_prompt = f.read()
                else:
                    system_prompt = self._get_system_prompt(persona)
             except Exception as e:
                print(f"[PROMPT LOAD ERROR] {e}")
                system_prompt = self._get_system_prompt(persona)
        else:
            system_prompt = "You are a helpful AI assistant."

        # 2. Inject Dynamic Context
        if context:
            context_str = f"""
            [CURRENT CONTEXT]
            User Nickname: {context.get('nickname', 'Unknown')}
            Current Task: {context.get('task', 'Training')}
            Karma Score: {context.get('karma', 0)} (If negative, be stern. If positive, be supportive.)
            Alignment: {context.get('alignment', 'NEUTRAL')}
            """
            system_prompt += "\n" + context_str
        
        payload = {
            "model": self.model,
            "messages": [
                {"role": "system", "content": system_prompt},
                {"role": "user", "content": user_input}
            ],
            "stream": False
        }
        
        try:
            async with httpx.AsyncClient() as client:
                # Conecta no Notebook via rede interna
                resp = await client.post(f"{self.host}/api/chat", json=payload, timeout=60.0) # Increased timeout to 60s
                if resp.status_code == 200:
                    return resp.json()['message']['content']
                else:
                     return None
        except Exception as e:
            # Fallback for Offline Mode so we don't crash
            persona_name = persona.name if persona else "UNKNOWN"
            print(f"[AI EXCEPTION] {repr(e)}")
            return f"[AI OFFLINE] {persona_name}: ... (Connection Error: {repr(e)})"
