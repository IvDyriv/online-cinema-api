from sqlalchemy import Enum, Integer
from sqlalchemy.orm import Mapped, mapped_column, relationship
from app.db.base import Base
from app.db.models.enums import UserRole

class UserGroup(Base):
    __tablename__ = "user_groups"

    id: Mapped[int] = mapped_column(Integer, primary_key=True)
    name: Mapped[UserRole] = mapped_column(Enum(UserRole, name="user_role_enum"), unique=True, nullable=False)

    users = relationship("User", back_populates="group")
