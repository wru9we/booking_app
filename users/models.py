from sqlalchemy import Column, Integer, String, Boolean
from sqlalchemy.orm import relationship

from datebase import Base


class Users(Base):
    __tablename__ = "users"

    id = Column(Integer, primary_key=True, nullable=False)
    email = Column(String, nullable=False, unique=True)
    hashed_password = Column(String, nullable=False)
    is_admin = Column(Boolean, nullable=False, default=False, server_default="false")


    booking = relationship("Bookings", back_populates="user")

    def __str__(self):
        return f"Пользователь #{self.email}"