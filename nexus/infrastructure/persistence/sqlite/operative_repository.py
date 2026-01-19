# nexus/infrastructure/persistence/sqlite/operative_repository.py

from typing import Optional
from uuid import UUID
from sqlalchemy.orm import Session

# Domain Imports
from nexus.contexts.core.domain.entities.operative import Operative, StatusEnum
from nexus.contexts.core.domain.value_objects.nickname import Nickname
from nexus.contexts.core.domain.value_objects.karma_score import KarmaScore
from nexus.contexts.core.domain.ports.repositories import OperativeRepositoryPort

# Backend Models (Legacy/Infra) - reused for table definition
from backend.app.models import Operative as DBOperative


class SQLiteOperativeRepository(OperativeRepositoryPort):
    """Adaptador de Infraestrutura: Converte Domain <-> SQLAlchemy."""

    def __init__(self, session: Session):
        self.session = session

    def _to_domain(self, db_op: DBOperative) -> Optional[Operative]:
        if not db_op:
            return None
        return Operative(
            id=UUID(db_op.id),
            nickname=Nickname(db_op.nickname),
            hardware_id=db_op.mac_address,
            status=StatusEnum(db_op.status if hasattr(db_op, 'status') else "ACTIVE"),
            karma=KarmaScore(db_op.xp if db_op.xp else 0)
        )

    def _to_db(self, entity: Operative) -> DBOperative:
        return DBOperative(
            id=str(entity.id),
            nickname=entity.nickname.value,
            mac_address=entity.hardware_id,
            xp=entity.karma.value,
            status=entity.status.value 
        )

    def save(self, operative: Operative) -> None:
        existing = self.session.query(DBOperative).filter_by(id=str(operative.id)).first()
        if existing:
            existing.nickname = operative.nickname.value
            existing.xp = operative.karma.value
            existing.status = operative.status.value
        else:
            db_obj = self._to_db(operative)
            self.session.add(db_obj)
        self.session.commit()

    def find_by_id(self, operative_id: UUID) -> Optional[Operative]:
        db_op = self.session.query(DBOperative).filter_by(id=str(operative_id)).first()
        return self._to_domain(db_op)

    def get_by_hardware_id(self, hardware_id: str) -> Optional[Operative]:
        db_op = self.session.query(DBOperative).filter_by(mac_address=hardware_id).first()
        return self._to_domain(db_op)
