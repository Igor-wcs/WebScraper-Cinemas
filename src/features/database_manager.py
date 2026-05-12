import pandas as pd
from loguru import logger
from sqlalchemy import create_engine, text
from sqlalchemy.orm import sessionmaker

from src.models.database import Base, CityDB, SessionDB, TheaterDB, TicketDB


class DatabaseManager:
    """Manages database operations for the WebScraping project."""

    def __init__(self, db_url: str = "sqlite:///data/ingresso.db"):
        self.engine = create_engine(db_url)
        Base.metadata.create_all(self.engine)
        self._create_consolidated_view()
        self.Session = sessionmaker(bind=self.engine)

    def _create_consolidated_view(self):
        """Creates a SQL View that joins all tables for easy reporting.

        Joins all tables for easy reporting with all attributes.
        """
        view_sql = """
        CREATE VIEW IF NOT EXISTS vw_consolidated_prices AS
        SELECT 
            c.name AS cidade,
            th.name AS cinema,
            s.date AS data_sessao,
            s.day_of_week AS dia_semana,
            s.movie_title AS filme,
            s.time AS horario,
            CASE WHEN s.is_dubbed = 1 THEN 'SIM' ELSE 'NÃO' END AS dublado,
            CASE WHEN s.is_subtitled = 1 THEN 'SIM' ELSE 'NÃO' END AS legendado,
            CASE WHEN s.is_3d = 1 THEN 'SIM' ELSE 'NÃO' END AS "3d",
            CASE WHEN s.is_xd = 1 THEN 'SIM' ELSE 'NÃO' END AS xd,
            CASE WHEN s.is_vip = 1 THEN 'SIM' ELSE 'NÃO' END AS vip,
            CASE WHEN s.is_laser = 1 THEN 'SIM' ELSE 'NÃO' END AS laser,
            CASE WHEN s.is_imax = 1 THEN 'SIM' ELSE 'NÃO' END AS imax,
            CASE WHEN s.is_dbox = 1 THEN 'SIM' ELSE 'NÃO' END AS dbox,
            CASE WHEN s.is_macroxe = 1 THEN 'SIM' ELSE 'NÃO' END AS macroxe,
            CASE WHEN s.is_cinepic = 1 THEN 'SIM' ELSE 'NÃO' END AS cinepic,
            CASE WHEN s.is_4dx = 1 THEN 'SIM' ELSE 'NÃO' END AS "4dx",
            CASE WHEN s.is_xplus = 1 THEN 'SIM' ELSE 'NÃO' END AS xplus,
            CASE WHEN s.is_dolby_atmos = 1 THEN 'SIM' ELSE 'NÃO' END AS dolby_atmos,
            CASE WHEN s.is_nacional = 1 THEN 'SIM' ELSE 'NÃO' END AS nacional,
            CASE WHEN s.is_normal = 1 THEN 'SIM' ELSE 'NÃO' END AS normal,
            t.type AS tipo_ingresso,
            t.price AS preco,
            s.extracted_at
        FROM sessions s
        JOIN tickets t ON s.id = t.session_id
        JOIN theaters th ON s.theater_id = th.id
        JOIN cities c ON th.city_id = c.id;
        """
        try:
            with self.engine.connect() as conn:
                # SQLite needs a separate execution for CREATE VIEW
                conn.execute(text("DROP VIEW IF EXISTS vw_consolidated_prices"))
                conn.execute(text(view_sql))
                conn.commit()
            logger.info("Database View 'vw_consolidated_prices' created successfully.")
        except Exception as e:
            logger.warning(f"Could not create database view: {e}")

    def save_city(self, city_data):
        """Saves or updates a city in the database."""
        session = self.Session()
        try:
            city = session.query(CityDB).filter_by(id=city_data.id).first()
            if not city:
                city = CityDB(id=city_data.id, name=city_data.name, slug=city_data.slug)
                session.add(city)
                session.commit()
            return city
        except Exception as e:
            session.rollback()
            logger.error(f"Error saving city {city_data.name}: {e}")
            raise
        finally:
            session.close()

    def save_theater(self, theater_data, city_id):
        """Saves or updates a theater in the database."""
        session = self.Session()
        try:
            theater = session.query(TheaterDB).filter_by(id=theater_data["id"]).first()
            if not theater:
                theater = TheaterDB(
                    id=theater_data["id"],
                    name=theater_data["name"],
                    address=theater_data.get("address", "N/A"),
                    city_id=city_id,
                )
                session.add(theater)
                session.commit()
            return theater
        except Exception as e:
            session.rollback()
            logger.error(f"Error saving theater {theater_data['name']}: {e}")
            raise
        finally:
            session.close()

    def save_sessions(self, theater_id, sessions):
        """Saves multiple sessions for a theater with prices (Upsert logic)."""
        session = self.Session()
        try:
            for s_data in sessions:
                # Upsert check: Does this specific API session ID already exist?
                existing = (
                    session.query(SessionDB).filter_by(api_id=s_data.api_id).first()
                )

                if existing:
                    # Update date/time just in case, and refresh tickets
                    existing.date = s_data.date
                    existing.day_of_week = s_data.day_of_week
                    existing.time = s_data.time
                    # Delete old tickets and add new ones (prices might have changed)
                    session.query(TicketDB).filter_by(session_id=existing.id).delete()
                    for t_data in s_data.tickets:
                        db_ticket = TicketDB(
                            type=t_data.type, price=t_data.price, session_id=existing.id
                        )
                        session.add(db_ticket)
                else:
                    db_session = SessionDB(
                        api_id=s_data.api_id,
                        theater_id=theater_id,
                        date=s_data.date,
                        day_of_week=s_data.day_of_week,
                        movie_title=s_data.movie_title,
                        time=s_data.time,
                        is_dubbed=s_data.is_dubbed,
                        is_subtitled=s_data.is_subtitled,
                        is_3d=s_data.is_3d,
                        is_xd=s_data.is_xd,
                        is_vip=s_data.is_vip,
                        is_laser=s_data.is_laser,
                        is_normal=s_data.is_normal,
                        is_dbox=s_data.is_dbox,
                        is_imax=s_data.is_imax,
                        is_macroxe=s_data.is_macroxe,
                        is_cinepic=s_data.is_cinepic,
                        is_4dx=s_data.is_4dx,
                        is_xplus=s_data.is_xplus,
                        is_dolby_atmos=s_data.is_dolby_atmos,
                        is_nacional=s_data.is_nacional,
                    )

                    # Add tickets for this new session
                    for t_data in s_data.tickets:
                        db_ticket = TicketDB(type=t_data.type, price=t_data.price)
                        db_session.tickets.append(db_ticket)

                    session.add(db_session)

            session.commit()
            logger.info(
                f"Synchronized {len(sessions)} sessions for theater {theater_id}"
            )
        except Exception as e:
            session.rollback()
            logger.error(f"Error saving sessions for theater {theater_id}: {e}")
            raise
        finally:
            session.close()

    def export_to_parquet(self, file_path: str = "data/ingresso.parquet"):
        """Exports the consolidated view to a Parquet file for high-performance analytics."""
        logger.info(f"Exporting data to Parquet: {file_path}")
        try:
            # Read from the consolidated view using pandas
            df = pd.read_sql("SELECT * FROM vw_consolidated_prices", self.engine)

            if df.empty:
                logger.warning("No data found in the consolidated view to export.")
                return

            # Export to Parquet with snappy compression
            df.to_parquet(file_path, engine="pyarrow", compression="snappy", index=False)
            logger.success(f"Successfully exported {len(df)} rows to {file_path}")
        except Exception as e:
            logger.error(f"Failed to export to Parquet: {e}")
            raise
