from sqlalchemy import String, Boolean, ForeignKey, Integer
from sqlalchemy.orm import Mapped, mapped_column, relationship
from app.db.base import Base

class User(Base):
    __tablename__ = "users"

    id: Mapped[int] = mapped_column(Integer, primary_key=True)
    email: Mapped[str] = mapped_column(String, unique=True, nullable=False)
    hashed_password: Mapped[str] = mapped_column(String, nullable=False)

    group_id: Mapped[int] = mapped_column(ForeignKey("user_groups.id"), nullable=False)
    is_active: Mapped[bool] = mapped_column(Boolean, default=True)

    group = relationship("UserGroup", back_populates="users")

    @property
    def role(self):
        return self.group.name if self.group else None

    refresh_tokens = relationship(
        "RefreshToken",
        back_populates="user",
        cascade="all, delete-orphan",
        passive_deletes=True,
    )

    activation_token = relationship(
        "ActivationToken",
        back_populates="user",
        uselist=False,
        cascade="all, delete-orphan",
    )
