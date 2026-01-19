# nexus/infrastructure/persistence/sqlite/action_log_repository.py

from typing import Optional
from uuid import UUID
from sqlalchemy.orm import Session

from nexus.contexts.ethics.domain.entities.action_log import ActionLog
from nexus.contexts.ethics.domain.value_objects.verdict import Verdict, JudgmentEnum
from nexus.contexts.ethics.domain.ports.action_log_repository_port import ActionLogRepositoryPort
from backend.app.models.ethics import ActionLogDB

class SQLiteActionLogRepository(ActionLogRepositoryPort):
    def __init__(self, session: Session):
        self.session = session

    def _to_domain(self, db_log: ActionLogDB) -> Optional[ActionLog]:
        if not db_log:
            return None
        return ActionLog(
            id=UUID(db_log.id),
            action_id=UUID(db_log.action_id),
            operative_id=UUID(db_log.operative_id),
            action_context=db_log.action_context,
            input_payload=db_log.input_payload,
            verdict=Verdict(
                judgment=JudgmentEnum(db_log.verdict_judgment),
                karma_impact=db_log.verdict_impact,
                message=db_log.verdict_message
            ),
            timestamp=db_log.timestamp
        )

    def _to_db(self, entity: ActionLog) -> ActionLogDB:
        return ActionLogDB(
            id=str(entity.id),
            action_id=str(entity.action_id),
            operative_id=str(entity.operative_id),
            action_context=entity.action_context,
            input_payload=entity.input_payload,
            verdict_judgment=entity.verdict.judgment.value,
            verdict_impact=entity.verdict.karma_impact,
            verdict_message=entity.verdict.message,
            timestamp=entity.timestamp
        )

    def get_by_action_id(self, action_id: UUID) -> Optional[ActionLog]:
        db_log = self.session.query(ActionLogDB).filter_by(action_id=str(action_id)).first()
        return self._to_domain(db_log)

    def save(self, log: ActionLog) -> None:
        db_obj = self._to_db(log)
        self.session.add(db_obj)
        self.session.commit()
