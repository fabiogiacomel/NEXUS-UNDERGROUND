# Protocolo Genesis: Manual do Palestrante

## Introdução: O Palco é Seu
Este documento serve como guia tático para o Operador Principal (Palestrante) durante a demonstração do sistema **Nexus Underground**. O objetivo não é apenas mostrar software, mas induzir uma experiência de imersão narrativa.

**NOTA CRÍTICA**: Não usamos slides. O PowerPoint é ferramenta do velho mundo. O **Nexus** é a sua apresentação. Tudo deve ser demonstrado ao vivo, na interface, em tempo real.

## Configuração de Rede (CRUCIAL)
Para que o sistema funcione e a plateia possa conectar, o ambiente deve estar configurado conforme abaixo. O Nexus opera em uma *Darknet* local.

### 1. Ponto de Acesso (Gateway)
*   **SSID (Nome da Rede)**: `NEXUS_UNDERGROUND`
*   **Senha**: `liberdade_etica`
*   **Gateway IP**: `192.168.4.1`

### 2. Nó Central (Seu Notebook/Servidor)
*   **IP Estático**: `192.168.4.2` (Configure sua placa de rede para este IP fixo)
*   **Portas**: `80` (Frontend), `8000` (API/WebSocket)

> **Verificação**: Antes de começar, abra o terminal e pingue o gateway: `ping 192.168.4.1`.

## Fase 1: A Inicialização (The Hook)
*   **Cenário**: Tela preta ou terminal piscando. Silêncio.
*   **Ação**: Inicie o servidor. Deixe o log rolar visivelmente se possível (Matrix vibe).
*   **Narrativa**: Comece falando sobre a "Ilusão do Controle" na tecnologia moderna.
*   **Display**: Abra o **Painel Genesis** (`http://192.168.4.2:8000/dashboard`).
    *   *Destaque*: O status "ONLINE" pulsando. A estética crua. Mostre que isso é código vivo, não uma imagem estática.

## Fase 2: O Recrutamento (The Uplink)
*   **Conceito**: Quebra da quarta parede. A audiência conecta à rede local.
*   **Ação**: Aponte para o **Uplink Seguro (QR Code)** projetado no telão principal.
    *   *Nota*: O QR Code contém as credenciais WiFi automáticas (`WIFI:S:NEXUS_UNDERGROUND;T:WPA;P:liberdade_etica;;`).
*   **Comando**: *"Peguem seus dispositivos. O Nexus está recrutando nós de processamento ativos."*
*   **Demonstração**:
    1.  Peça para a plateia escanear o QR Code e entrar na rede.
    2.  Peça para acessarem `http://192.168.4.2` nos navegadores.
    3.  Observe o **Log de Recrutamento** preencher em tempo real:
        *   `SCANNING...` (O sistema vê eles)
        *   `VERIFIED` (O sistema os aceita)

## Fase 3: O Cyberdeck (The Terminal)
*   **Conceito**: Interface direta com o Núcleo. "A linha de comando é a varinha mágica do século 21."
*   **Ação**: Clique na janela do Terminal.
*   **Demonstração Rápida**:
    1.  **`help`**: Mostre a lista de comandos.
    2.  **`clear`** ou **`cls`**: Mostre a limpeza rápida (Client-side).
    3.  **`hint`**: Peça uma dica ao **Phantom** (AI). *("Veja a IA respondendo em tempo real")*.
    4.  **`tech [pergunta]`**: Pergunte algo técnico ao **Victorino**. Ex: `tech Como funciona a criptografia quântica?`
    5.  **Story Mode**: Digite livremente (Ex: `explorar a rede`) e mostre a narrativa se desenrolando. Use **Enter** vazio para continuar o diálogo.

## Fase 4: O Arquivo (Nexus Alexandria)
*   **Conceito**: Conhecimento Visual. Não é uma lista de arquivos, é um lugar.
*   **Ação**: Abra a **Ghost Backpack** (Ícone flutuante) e clique no **Pergaminho** (Scroll).
*   **Demonstração**:
    1.  **Mapa Imersivo**: Mostre o mapa antigo (Alexandria).
    2.  **Zoom Tríplice**: Clique numa região -> Zoom -> Clique num Livro.
    3.  **Grimoire Reader**: Abra um livro (Ex: Manifesto). Destaque a textura de papiro e a animação de virar página.
    4.  Explique que os livros (`EPUB`) são gerados e indexados automaticamente pelo backend.

## Fase 4: Encerramento (The Mic Drop)
*   **Ação**: Volte para o Dashboard.
*   **Discurso Final**: Reforce a missão do Nexus (Soberania Tecnológica, Human & AI Alliance).
*   **Comando**: Termine com a frase do Manifesto.
    *   *"Nós somos Antigravity. Nós somos Nexus. Start the uplink."*

## Contingências Técnicas
*   **Falha de Rede**: Se o WebSocket cair, mostre a Biblioteca (funciona via API REST tradicional).
*   **AI Offline**: Se o Ollama demorar, o sistema usará o *Protocolo de Emergência* (Fallback Determinístico). Continue a apresentação, a narrativa se adapta.
*   **Comandos Lentos**: A IA roda localmente (`Llama 3.1` no Docker). A primeira resposta pode levar ~60s (Cold Boot). Enrole na narrativa enquanto processa.
*   **Erro no Demo**: Use o erro a seu favor. *"Interferência detectada. O sistema está se defendendo."* (Imersão > Perfeição Técnica).
