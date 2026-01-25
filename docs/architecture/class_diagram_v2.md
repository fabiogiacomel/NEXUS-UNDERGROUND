```mermaid
classDiagram
    note "Nexus Underground v2.0 Architecture\nState/Strategy Pattern for Mission Management"

    class NexusKernel {
        -MissionContext current_context
        -Dict session_data
        +input(command: str, operative: Operative) Response
        +load_context(mission_id: str)
        +get_state() dict
    }

    class MissionContext {
        <<Abstract>>
        -str mission_id
        -Dict state_data
        +process_command(cmd: str, operative: Operative) Response*
        +handle_global_commands(cmd: str) Response
        +get_intro_text() str*
        +update_state(key: str, value: any)
    }

    class Ep1BootMission {
        -Dict hidden_knowledge
        -str current_node
        +process_command(cmd: str, operative: Operative) Response
        -check_boot_sequence(cmd: str)
        -check_hidden_knowledge(cmd: str)
    }

    class Ep2NetworkMission {
        -NetworkMap map
        +process_command(cmd: str, operative: Operative) Response
        -scan_network()
    }

    NexusKernel --> MissionContext : delegates to
    Ep1BootMission --|> MissionContext : inherits
    Ep2NetworkMission --|> MissionContext : inherits

    note for MissionContext "Base class that handles\nuniversal commands like 'help', 'exit'"
    note for Ep1BootMission "Specialized logic for\nBoot Protocol (keywords, FSM)"
```

## Architectural Decisions

1.  **State Pattern**: The `NexusKernel` delegates command processing to the currently active `MissionContext`. This allows for completely different behavior depending on the mission (e.g., a "Boot" mission behaves differently from a "Network Hacking" mission).
2.  **Encapsulation**: Each Mission class encapsulates its own logic, valid commands, and state transitions, preventing the `engine.py` "god object" anti-pattern.
3.  **Inheritance**: Common functionality (logging, global commands, state persistence) is handled in the abstract base class `MissionContext`.
4.  **Persistence**: The `NexusKernel` is responsible for persisting the session state to PostgreSQL, while the Contexts operate on memory-mapped state that is committed by the Kernel.
