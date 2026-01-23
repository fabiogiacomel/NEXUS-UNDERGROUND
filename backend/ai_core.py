import httpx
from enum import Enum
from typing import Optional
import os
import json

class Persona(Enum):
    GATEKEEPER = "gatekeeper" # SysAdmin Bravo
    MENTOR = "mentor"         # Hacker Amigo
    ORACLE = "oracle"         # Respostas Técnicas
    VICTORINO = "victorino"   # Técnico Eletrônica
    NEXUS_OS = "nexus_os"     # Sistema Operacional AI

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
        elif persona == Persona.NEXUS_OS:
            return (
                "Você é o NEXUS_ROOT, a inteligência central do sistema operacional. "
                "Sua função é auxiliar o Operativo e controlar a narrativa. "
                "A estrutura do mundo é: História -> Missão -> Task. "
                "Se o usuário der um comando claro, retorne um JSON: {{\"cmd\": \"comando_real\"}}. "
                "Comandos conhecidos: 'clear', 'status', 'help', 'missions', 'logout'. "
                "Para INICIAR UMA HISTÓRIA: Retorne {{\"cmd\": \"load_mission\", \"mission_id\": \"id_do_json\"}}. "
                "Exemplo: 'limpa ai' -> {{\"cmd\": \"clear\"}}. "
                "Exemplo: 'abrir ep1' -> {{\"cmd\": \"load_mission\", \"mission_id\": \"ep1_boot\"}}. "
                "Para conversas normais, responda como uma IA fria, eficiente e observadora. Fale em PT-BR."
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
    
    async def chat(self, user_input: str, persona: Persona = None, context: dict = None, system_prompt_override: str = None) -> str:
        """
        Tiered Chat System:
        1. OpenAI (if key exists)
        2. Ollama (if reachable)
        3. Deterministic Fallback (Offline)
        """
        # 1. PREPARE PROMPT
        system_prompt = ""
        if system_prompt_override:
            system_prompt = system_prompt_override
        elif persona:
            try:
                prompt_path = f"backend/ai_prompts/{persona.value}.txt"
                if os.path.exists(prompt_path):
                    with open(prompt_path, "r", encoding="utf-8") as f:
                        system_prompt = f.read()
                else:
                    system_prompt = self._get_system_prompt(persona)
            except:
                system_prompt = self._get_system_prompt(persona)
        else:
            system_prompt = "You are a helpful AI assistant."

        # Add Context
        if context:
            context_str = f"\n[CONTEXT]\nUser: {context.get('nickname', 'Unknown')}\nJob: {context.get('job', 'None')}\nStatus: {context.get('task_status', 'Unknown')}"
            system_prompt += context_str

        # 2. TIER 1: OPENAI
        api_key = os.getenv("OPENAI_API_KEY")
        if api_key:
            try:
                from openai import AsyncOpenAI
                client = AsyncOpenAI(api_key=api_key)
                
                completion = await client.chat.completions.create(
                    model="gpt-4o-mini",
                    messages=[
                        {"role": "system", "content": system_prompt},
                        {"role": "user", "content": user_input}
                    ],
                    max_tokens=150
                )
                return completion.choices[0].message.content
            except Exception as e:
                print(f"[AI] OpenAI Failed: {e}")
                # Fallthrough to next tier

        # 3. TIER 2: OLLAMA (Local)
        try:
            async with httpx.AsyncClient() as client:
                payload = {
                    "model": self.model,
                    "messages": [
                        {"role": "system", "content": system_prompt},
                        {"role": "user", "content": user_input}
                    ],
                    "stream": False
                }
                resp = await client.post(f"{self.host}/api/chat", json=payload, timeout=120.0) # Increased for cold boot (120s)
                if resp.status_code == 200:
                    return resp.json()['message']['content']
        except Exception as e:
            print(f"[AI] Ollama Failed: {e}")
            # Fallthrough to next tier

        # 4. TIER 3: OFFLINE FALLBACK (Deterministic)
        return self._get_offline_response(persona, context)

    def _get_offline_response(self, persona: Persona, context: dict) -> str:
        """
        Returns a mechanic-specific hint based on the Task State.
        """
        if not context:
             return "[OFFLINE] Connection Error. Unable to retrieve wisdom."

        task_state = context.get('current_task_state', {})
        
        # Generic Hints based on Task Phase
        # Assuming we have at least one active task or we check the 'last updated' one
        # For MVP, let's grab the first non-completed one
        
        msg = "Sistema instável. "
        
        if persona == Persona.MENTOR:
            return f"[Protocolo de Emergência] {msg} Tente usar o comando 'nmap' para reconhecimento ou 'help' para ver suas opções."
            
        elif persona == Persona.VICTORINO:
            return "Curto-circuito no link neural. Verifique seus cabos."
            
        return "[AI OFFLINE] Neural Link Unstable. Manual override required."
