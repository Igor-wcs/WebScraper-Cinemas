import datetime

from sqlalchemy import Boolean, Column, DateTime, Float, ForeignKey, Integer, String
from sqlalchemy.ext.declarative import declarative_base
from sqlalchemy.orm import relationship

Base = declarative_base()


class CityDB(Base):
    __tablename__ = "cities"

    id = Column(String, primary_key=True)
    name = Column(String, nullable=False)
    slug = Column(String)

    theaters = relationship("TheaterDB", back_populates="city")


class TheaterDB(Base):
    __tablename__ = "theaters"

    id = Column(String, primary_key=True)
    name = Column(String, nullable=False)
    address = Column(String)
    city_id = Column(String, ForeignKey("cities.id"))

    city = relationship("CityDB", back_populates="theaters")
    sessions = relationship("SessionDB", back_populates="theater")


class SessionDB(Base):
    __tablename__ = "sessions"

    id = Column(Integer, primary_key=True, autoincrement=True)
    api_id = Column(String, unique=True, index=True)
    theater_id = Column(String, ForeignKey("theaters.id"))
    date = Column(String)
    day_of_week = Column(String)
    movie_title = Column(String, nullable=False)
    time = Column(String)
    is_dubbed = Column(Boolean, default=False)
    is_subtitled = Column(Boolean, default=False)
    is_3d = Column(Boolean, default=False)
    is_xd = Column(Boolean, default=False)
    is_vip = Column(Boolean, default=False)
    is_laser = Column(Boolean, default=False)
    is_normal = Column(Boolean, default=False)
    is_dbox = Column(Boolean, default=False)
    is_imax = Column(Boolean, default=False)
    is_macroxe = Column(Boolean, default=False)
    is_cinepic = Column(Boolean, default=False)
    is_4dx = Column(Boolean, default=False)
    is_xplus = Column(Boolean, default=False)
    is_dolby_atmos = Column(Boolean, default=False)
    is_nacional = Column(Boolean, default=False)
    extracted_at = Column(DateTime, default=datetime.datetime.utcnow)

    theater = relationship("TheaterDB", back_populates="sessions")
    tickets = relationship(
        "TicketDB", back_populates="session", cascade="all, delete-orphan"
    )


class TicketDB(Base):
    __tablename__ = "tickets"

    id = Column(Integer, primary_key=True, autoincrement=True)
    session_id = Column(Integer, ForeignKey("sessions.id"))
    type = Column(String, nullable=False)
    price = Column(Float, nullable=False)

    session = relationship("SessionDB", back_populates="tickets")
