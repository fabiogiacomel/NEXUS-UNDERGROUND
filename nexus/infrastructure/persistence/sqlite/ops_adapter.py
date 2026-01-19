from typing import Optional
from sqlalchemy.orm import Session
from nexus.contexts.core.domain.entities import Operative as DomainOperative, Alignment
from nexus.contexts.core.ports.repositories import OperativeRepository
from datetime import datetime
from backend.app.models import Operative as DB_Operative # Using existing SQLAlchemy model

class SQLiteOperativeRepository(OperativeRepository):
    def __init__(self, db_session: Session):
        self.db = db_session

    def to_domain(self, db_op: DB_Operative) -> DomainOperative:
        if not db_op: return None
        return DomainOperative(
            id=db_op.id,
            nickname=db_op.nickname,
            mac_address=db_op.mac_address,
            level=db_op.level,
            xp=db_op.xp,
            alignment=Alignment(db_op.alignment),
            created_at=db_op.created_at
        )

    def to_db(self, domain_op: DomainOperative) -> DB_Operative:
        return DB_Operative(
            id=domain_op.id,
            nickname=domain_op.nickname,
            mac_address=domain_op.mac_address,
            level=domain_op.level,
            xp=domain_op.xp,
            alignment=domain_op.alignment.value,
            created_at=domain_op.created_at,
            last_active=datetime.utcnow()
        )

    def save(self, operative: DomainOperative) -> DomainOperative:
        # Check if exists to update or create
        existing = self.db.query(DB_Operative).filter_by(id=operative.id).first()
        if existing:
            existing.nickname = operative.nickname
            existing.xp = operative.xp
            existing.alignment = operative.alignment.value
            # ... other fields
        else:
            new_db_op = self.to_db(operative)
            self.db.add(new_db_op)
        
        self.db.commit()
        return operative

    def get_by_id(self, oid: str) -> Optional[DomainOperative]:
        db_op = self.db.query(DB_Operative).filter_by(id=oid).first()
        return self.to_domain(db_op)

    def get_by_mac(self, mac: str) -> Optional[DomainOperative]:
        db_op = self.db.query(DB_Operative).filter_by(mac_address=mac).first()
        return self.to_domain(db_op)
