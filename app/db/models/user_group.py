from sqlalchemy import Enum as SAEnum,Integer
from sqlalchemy.orm import Mapped, mapped_column, relationship
from app.db.base import Base
from app.db.models.enums import UserRole


user_group_enum = SAEnum(
    UserRole,
    name="user_group_enum",
    values_callable=lambda enum_cls: [e.value for e in enum_cls],
)
class UserGroup(Base):
    __tablename__ = "user_groups"

    id: Mapped[int] = mapped_column(Integer, primary_key=True)
    name: Mapped[UserRole] = mapped_column(user_group_enum, unique=True, nullable=False)

    users = relationship("User", back_populates="group")
