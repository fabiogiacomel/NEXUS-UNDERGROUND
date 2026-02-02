# Diagrama de Classes (Domínio Nexus)

```mermaid
classDiagram
    direction LR

    class Operative {
        +UUID id
        +Nickname nickname
        +str hardware_id
        +StatusEnum status
        +KarmaScore karma
        +recruit(nickname, hardware_id) Operative
        +is_active() bool
        +promote() void
        +freeze() void
        +apply_karma(delta) void
    }

    class StatusEnum {
        <<enumeration>>
        ACTIVE
        FROZEN
        ELITE
    }

    class Nickname {
        +str value
        +__post_init__() void
        +__str__() str
    }

    class KarmaScore {
        +int value
        +MIN
        +MAX
        +apply(delta) KarmaScore
    }

    class OperativeRepositoryPort {
        <<interface>>
        +save(operative) void
        +find_by_id(operative_id) Operative?
        +get_by_hardware_id(hardware_id) Operative?
    }

    class RegisterOperativeInput {
        +str nickname
        +str mac_address
    }

    class RegisterOperativeOutput {
        +Operative operative
        +bool is_new
        +str message
    }

    class RegisterOperative {
        +execute(input_dto) RegisterOperativeOutput
    }

    class ActionLog {
        +UUID id
        +UUID action_id
        +UUID operative_id
        +str action_context
        +str input_payload
        +Verdict verdict
        +datetime timestamp
        +record(action_id, operative_id, context, payload, verdict) ActionLog
    }

    class Verdict {
        +JudgmentEnum judgment
        +int karma_impact
        +str message
        +punish(severity, reason) Verdict
        +reward(merit, reason) Verdict
    }

    class JudgmentEnum {
        <<enumeration>>
        APPROVED
        REJECTED
        NEUTRAL
    }

    class MoralArbiter {
        +judge_choice(choice_key) Verdict
        +judge_command(command) Verdict
    }

    class ActionLogRepositoryPort {
        <<interface>>
        +get_by_action_id(action_id) ActionLog?
        +save(log) void
    }

    class EvaluateOperativeChoiceInput {
        +UUID action_id
        +UUID operative_id
        +str action_context
        +str payload
        +ChoiceKind kind
    }

    class EvaluateOperativeChoiceOutput {
        +Verdict verdict
        +int new_karma_score
    }

    class EvaluateOperativeChoice {
        +execute(inp) EvaluateOperativeChoiceOutput
    }

    class SQLiteOperativeRepository {
        +save(operative) void
        +find_by_id(operative_id) Operative?
        +get_by_hardware_id(hardware_id) Operative?
    }

    class SQLiteActionLogRepository {
        +get_by_action_id(action_id) ActionLog?
        +save(log) void
    }

    Operative *-- Nickname
    Operative *-- KarmaScore
    Operative --> StatusEnum

    OperativeRepositoryPort <|.. SQLiteOperativeRepository
    ActionLogRepositoryPort <|.. SQLiteActionLogRepository

    RegisterOperative --> OperativeRepositoryPort
    RegisterOperative --> Nickname
    RegisterOperative --> Operative
    RegisterOperative --> RegisterOperativeInput
    RegisterOperative --> RegisterOperativeOutput

    ActionLog *-- Verdict
    Verdict --> JudgmentEnum

    EvaluateOperativeChoice --> MoralArbiter
    EvaluateOperativeChoice --> OperativeRepositoryPort
    EvaluateOperativeChoice --> ActionLogRepositoryPort
    EvaluateOperativeChoice --> EvaluateOperativeChoiceInput
    EvaluateOperativeChoice --> EvaluateOperativeChoiceOutput

    MoralArbiter --> Verdict
```
