import time

from loguru import logger
from tqdm import tqdm

from src.features.database_manager import DatabaseManager
from src.features.ingresso_client import IngressoClient


def main():
    client = IngressoClient()
    db = DatabaseManager()

    try:
        # 1. Total City Discovery: Fetch ALL cities dynamically
        cities = client.list_cities()

        if not cities:
            logger.error(
                "Total discovery failed. Check API status or partnership code."
            )
            return

        logger.info(
            f"Discovery Mode: Starting extraction for {len(cities)} cities."
        )

        # Real-time progress bar using tqdm
        progress_bar = tqdm(cities, desc="Scraping Brazil", unit="city")
        for city in progress_bar:
            progress_bar.set_description(f"Processing: {city.name}")

            try:
                # Save city to DB
                db.save_city(city)

                # 2. List theaters for the city
                theaters_raw = client.list_theaters(city.id)
                logger.info(f"Found {len(theaters_raw)} theaters in {city.name}.")

                for t_raw in theaters_raw:
                    t_id = t_raw["id"]
                    t_name = t_raw["name"]

                    # Save theater to DB
                    db.save_theater(t_raw, city.id)

                    try:
                        # 3. Fetch and Save sessions
                        sessions = client.get_sessions(city.id, t_id)
                        if sessions:
                            db.save_sessions(t_id, sessions)

                        # Rate limiting: Small delay between theaters
                        time.sleep(0.3)

                    except Exception as e:
                        logger.error(
                            f"Failed to process sessions for theater {t_name}: {e}"
                        )

                # Rate limiting: Delay between cities
                time.sleep(1.0)

            except Exception as e:
                logger.error(f"Failed to process city {city.name}: {e}")

        logger.success("Full extraction and persistence to SQL completed successfully.")

        # 3. Final Export: Generate Parquet snapshot for analytics
        db.export_to_parquet()

    except Exception as e:
        logger.critical(f"Global scraper failure: {e}")


if __name__ == "__main__":
    main()
