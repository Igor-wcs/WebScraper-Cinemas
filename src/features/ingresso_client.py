from typing import Any

import httpx
from loguru import logger

from src.models.schemas import City, Session, Ticket


class IngressoClient:
    """Client to interact with Ingresso.com Content API."""

    BASE_URL = "https://api-content.ingresso.com/v0"

    def __init__(self, partnership: str = "site"):
        self.partnership = partnership
        self.headers = {
            "User-Agent": (
                "Mozilla/5.0 (Windows NT 10.0; Win64; x64) "
                "AppleWebKit/537.36 (KHTML, like Gecko) "
                "Chrome/120.0.0.0 Safari/537.36"
            ),
            "Accept": "application/json",
            "Origin": "https://www.ingresso.com",
            "Referer": "https://www.ingresso.com/",
        }

    def _get(
        self,
        endpoint: str,
        params: dict[str, Any] = None,
        use_path_partnership: bool = False,
    ) -> dict[str, Any]:
        """Generic GET request with error handling."""
        if params is None:
            params = {}

        url_suffix = ""
        if use_path_partnership:
            url_suffix = f"/partnership/{self.partnership}"
        else:
            params["partnership"] = self.partnership

        url = f"{self.BASE_URL}{endpoint}{url_suffix}"

        try:
            with httpx.Client(headers=self.headers, timeout=15.0) as client:
                # Disable following redirects to avoid being looped if bot-detected
                response = client.get(url, params=params, follow_redirects=True)
                response.raise_for_status()
                return response.json()
        except httpx.HTTPStatusError as e:
            logger.error(f"HTTP error occurred: {e.response.status_code} for {url}")
            raise
        except Exception as e:
            logger.error(f"An unexpected error occurred: {e}")
            raise

    def list_cities(self) -> list[City]:
        """Returns a list of all available cities using the states endpoint."""
        logger.info("Fetching all cities in Brazil...")
        try:
            # The /states endpoint returns all cities grouped by state
            data = self._get("/states")

            all_cities = []
            for state in data:
                for item in state.get("cities", []):
                    all_cities.append(
                        City(
                            id=str(item["id"]),
                            name=item["name"],
                            slug=item.get("urlKey", ""),
                        )
                    )

            logger.info(f"Successfully discovered {len(all_cities)} cities.")
            return all_cities

        except Exception as e:
            logger.warning(f"Failed to discover cities via /states: {e}")
            return []

    def list_theaters(self, city_id: str) -> list[dict[str, Any]]:
        """Returns raw theater data for a specific city."""
        logger.info(f"Fetching theaters for city_id: {city_id}")
        try:
            return self._get(f"/theaters/city/{city_id}")
        except Exception:
            return self._get(f"/theaters/city/{city_id}", use_path_partnership=True)

    def get_sessions(self, city_id: str, theater_id: str) -> list[Session]:
        """Fetches and parses sessions for a specific theater (v0 structure)."""
        logger.info(f"Fetching sessions for theater {theater_id} in city {city_id}")
        endpoint = f"/sessions/city/{city_id}/theater/{theater_id}"

        try:
            data = self._get(endpoint)
        except Exception:
            try:
                data = self._get(endpoint, use_path_partnership=True)
            except Exception as e:
                logger.error(f"Failed to fetch sessions for theater {theater_id}: {e}")
                return []

        sessions = []
        # v0 Structure: Dates -> Movies -> Rooms -> Sessions
        for date_data in data:
            session_date = date_data.get("date", "0000-00-00")
            day_of_week = date_data.get("dayOfWeek", "N/A")
            for movie_data in date_data.get("movies", []):
                movie_title = movie_data.get("title", "Unknown")
                for room_data in movie_data.get("rooms", []):
                    # Room name is used to check for VIP/XD if not in session types
                    room_name = room_data.get("name", "").upper()

                    for s in room_data.get("sessions", []):
                        # Extracting attributes from 'types' list or 'type' array
                        types_names = s.get("type", [])
                        if not types_names:
                            types_names = [
                                t.get("name", "") for t in s.get("types", [])
                            ]

                        # Normalize types for checking
                        types_upper = [str(t).upper() for t in types_names]
                        all_metadata = " ".join(types_upper) + " " + room_name

                        # --- Pricing Inference Logic (Senior MLE Strategy) ---
                        # 1. Advanced Discovery: Look for detailed 'prices' array
                        # 2. Legacy Fallback: Use flat 'price' field
                        tickets = []
                        raw_prices = s.get("prices", [])

                        if raw_prices:
                            for p_item in raw_prices:
                                ticket_type = p_item.get("name", "Desconhecido")
                                # Filter: Exclude half-price tickets (Meia, Meia-entrada, etc.)
                                if "MEIA" not in ticket_type.upper():
                                    tickets.append(
                                        Ticket(
                                            type=ticket_type,
                                            price=float(p_item.get("price", 0.0)),
                                        )
                                    )
                        else:
                            base_price = float(s.get("price", 0.0))
                            if base_price > 0:
                                tickets.append(Ticket(type="Inteira", price=base_price))
                            else:
                                tickets.append(
                                    Ticket(type="Preço não informado", price=0.0)
                                )
                        # ----------------------------------------------------

                        sessions.append(
                            Session(
                                id=s.get("id", ""),
                                date=session_date,
                                dayOfWeek=day_of_week,
                                movieTitle=movie_title,
                                time=s.get("time", "00:00"),
                                isDubbed="DUBLADO" in types_upper
                                or "DUB" in types_upper,
                                isSubtitled="LEGENDADO" in types_upper
                                or "LEG" in types_upper,
                                is3D="3D" in types_upper,
                                isXD="XD" in all_metadata,
                                isVIP="VIP" in all_metadata,
                                isLaser="LASER" in all_metadata,
                                isNormal="NORMAL" in all_metadata
                                or (
                                    not any(
                                        x in all_metadata
                                        for x in ["XD", "VIP", "IMAX", "4DX", "CINEPIC"]
                                    )
                                ),
                                isDBox="D-BOX" in all_metadata
                                or "DBOX" in all_metadata,
                                isIMAX="IMAX" in all_metadata,
                                isMacroXE="MACRO XE" in all_metadata
                                or "MACROXE" in all_metadata,
                                isCinepic="CINEPIC" in all_metadata,
                                is4DX="4DX" in all_metadata,
                                isXPlus="XPLUS" in all_metadata
                                or "X-PLUS" in all_metadata,
                                isDolbyAtmos="DOLBY ATMOS" in all_metadata
                                or "ATMOS" in all_metadata,
                                isNacional="NACIONAL" in all_metadata,
                                tickets=tickets,
                            )
                        )
        return sessions
