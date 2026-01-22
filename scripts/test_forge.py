import sys
print(f"Python Executable: {sys.executable}")
# print(f"Sys Path: {sys.path}")
from backend.nexus.contexts.alexandria.domain.services.nexus_epub import NexusEpub
import os

def forge_manifesto():
    print("[TEST] Iniciando Forja do Manifesto Nexus...")
    
    # 1. Inicia o Escriba
    scribe = NexusEpub(
        title="O Manifesto Nexus", 
        author="Antigravity System"
    )

    # 2. Adiciona Conteúdo (Isso viria da LLM)
    intro_text = """
    O sistema não é o que você vê. É o que você sente.
    Nós somos a resistência digital.
    Bem-vindo ao Underground.
    """
    
    chapter_1_text = """
    A arquitetura modular permite que sobrevivamos ao reboot.
    Enquanto eles constroem muros, nós construímos pontes.
    Alexandria vive no código.
    """

    # 3. Monta o Livro
    scribe.add_chapter("Iniciação", intro_text)
    scribe.add_chapter("Protocolo Fantasma", chapter_1_text)

    # 4. Salva
    output_file = "manifesto_nexus.epub"
    scribe.compile(output_file)
    
    if os.path.exists(output_file):
        print(f"[SUCCESS] Arquivo gerado com sucesso: {output_file}")
        print(f"[INFO] Tamanho: {os.path.getsize(output_file)} bytes")
    else:
        print("[ERROR] Falha ao gerar arquivo.")

if __name__ == "__main__":
    forge_manifesto()
