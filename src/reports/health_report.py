import datetime
import sqlite3

import pandas as pd
from loguru import logger


def generate_health_report(db_path="data/ingresso.db"):
    """Generates a data health report from the SQL database."""
    try:
        conn = sqlite3.connect(db_path)

        # 1. General Metrics
        total_cities = pd.read_sql("SELECT COUNT(*) FROM cities", conn).iloc[0, 0]
        total_theaters = pd.read_sql("SELECT COUNT(*) FROM theaters", conn).iloc[0, 0]
        total_sessions = pd.read_sql("SELECT COUNT(*) FROM sessions", conn).iloc[0, 0]
        total_tickets = pd.read_sql("SELECT COUNT(*) FROM tickets", conn).iloc[0, 0]

        # 2. Theater Success Rate (Theaters with at least one session)
        theaters_with_sessions = pd.read_sql(
            "SELECT COUNT(DISTINCT theater_id) FROM sessions", conn
        ).iloc[0, 0]
        success_rate = (
            (theaters_with_sessions / total_theaters) * 100 if total_theaters > 0 else 0
        )

        # 3. Price Integrity (Based on tickets table)
        null_prices = pd.read_sql(
            "SELECT COUNT(*) FROM tickets WHERE price IS NULL OR price = 0", conn
        ).iloc[0, 0]
        price_integrity = (
            100 - ((null_prices / total_tickets) * 100) if total_tickets > 0 else 0
        )

        # 4. Sessions by Date (Temporal Distribution)
        sessions_by_date = pd.read_sql(
            """
            SELECT date, day_of_week, COUNT(*) as count 
            FROM sessions 
            GROUP BY date 
            ORDER BY date ASC
        """,
            conn,
        )

        # 5. Top Cities by Movie Variety
        top_cities = pd.read_sql(
            """
            SELECT c.name, COUNT(DISTINCT s.movie_title) as movie_count
            FROM sessions s
            JOIN theaters t ON s.theater_id = t.id
            JOIN cities c ON t.city_id = c.id
            GROUP BY c.name
            ORDER BY movie_count DESC
            LIMIT 5
        """,
            conn,
        )

        # 5. Identify Failed Theaters (Theaters with 0 sessions)
        failed_theaters = pd.read_sql(
            """
            SELECT t.name as theater_name, c.name as city_name
            FROM theaters t
            LEFT JOIN sessions s ON t.id = s.theater_id
            JOIN cities c ON t.city_id = c.id
            WHERE s.id IS NULL
            ORDER BY c.name ASC
        """,
            conn,
        )

        print("\n" + "=" * 40)
        print("📊 WEB SCRAPING DATA HEALTH REPORT")
        now = datetime.datetime.now().strftime("%Y-%m-%d %H:%M:%S")
        print("=" * 40)
        print(f"📅 Report Date:      {now}")
        print(f"📍 Total Cities:     {total_cities}")
        print(f"🎬 Total Theaters:   {total_theaters}")
        print(f"🎟️ Total Sessions:   {total_sessions}")
        print(f"✅ Success Rate:     {success_rate:.2f}% (Theaters with data)")
        print(f"💰 Price Integrity:  {price_integrity:.2f}% (Non-zero prices)")
        print("-" * 40)
        print("📅 SESSIONS BY DATE:")
        print(sessions_by_date.to_string(index=False))
        print("-" * 40)
        print("🔝 TOP CITIES BY MOVIE VARIETY:")
        print(top_cities.to_string(index=False))
        print("-" * 40)
        print(f"❌ FAILED THEATERS ({len(failed_theaters)} total):")
        if not failed_theaters.empty:
            print(failed_theaters.to_string(index=False))
        else:
            print("No failures detected! 100% coverage.")
        print("=" * 40 + "\n")

        conn.close()
    except Exception as e:
        logger.error(f"Failed to generate health report: {e}")


if __name__ == "__main__":
    generate_health_report()
