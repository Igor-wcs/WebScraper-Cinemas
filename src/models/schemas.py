from pydantic import BaseModel, Field


class PriceDetail(BaseModel):
    """Details of the ticket price."""

    price: float = Field(..., description="Base price of the ticket")
    service_tax: float = Field(
        default=0.0, alias="serviceTax", description="Convenience fee"
    )
    total: float = Field(..., description="Total price (base + tax)")


class Ticket(BaseModel):
    """Information about a specific ticket type and its price."""

    type: str = Field(..., description="Type of ticket (Inteira, Meia, etc.)")
    price: float = Field(..., description="Value of the ticket")


class Session(BaseModel):
    """Information about a specific movie session."""

    api_id: str = Field(..., alias="id", description="Unique identifier from the API")
    date: str = Field(..., description="Date of the session (YYYY-MM-DD)")
    day_of_week: str = Field(
        ..., alias="dayOfWeek", description="Day of the week (e.g., Segunda-feira)"
    )
    movie_title: str = Field(..., alias="movieTitle", description="Title of the movie")
    time: str = Field(..., description="Start time of the session")
    is_dubbed: bool = Field(default=False, alias="isDubbed")
    is_subtitled: bool = Field(default=False, alias="isSubtitled")
    is_3d: bool = Field(default=False, alias="is3D")
    is_xd: bool = Field(default=False, alias="isXD")
    is_vip: bool = Field(default=False, alias="isVIP")
    is_laser: bool = Field(default=False, alias="isLaser")
    is_normal: bool = Field(default=False, alias="isNormal")
    is_dbox: bool = Field(default=False, alias="isDBox")
    is_imax: bool = Field(default=False, alias="isIMAX")
    is_macroxe: bool = Field(default=False, alias="isMacroXE")
    is_cinepic: bool = Field(default=False, alias="isCinepic")
    is_4dx: bool = Field(default=False, alias="is4DX")
    is_xplus: bool = Field(default=False, alias="isXPlus")
    is_dolby_atmos: bool = Field(default=False, alias="isDolbyAtmos")
    is_nacional: bool = Field(default=False, alias="isNacional")
    tickets: list[Ticket] = Field(
        default_factory=list, description="List of available ticket types and prices"
    )


class Theater(BaseModel):
    """Information about a cinema theater."""

    id: str
    name: str
    address: str
    city: str
    sessions: list[Session] = []


class City(BaseModel):
    """Information about a city."""

    id: str
    name: str
    slug: str
