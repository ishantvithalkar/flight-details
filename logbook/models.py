from dataclasses import dataclass
from datetime import date


FLIGHT_TYPES = {
    "day_dual": "Day – Dual",
    "day_pilot": "Day – Pilot",
    "day_copilot": "Day – Co-Pilot",
    "night_dual": "Night – Dual",
    "night_pilot": "Night – Pilot",
    "night_copilot": "Night – Co-Pilot",
    "nvg": "NVG",
    "if_actual": "IF – Actual",
    "if_simulated": "IF – Simulated",
    "instrument_day": "Instrument Flying – Day",
    "instrument_night": "Instrument Flying – Night",
    "wso": "WSO",
}


@dataclass(frozen=True)
class FlightInput:
    flight_date: date
    aircraft_type: str
    tail_number: str
    pilot: str
    copilot: str
    sortie_remarks: str
    duration_minutes: int
    flight_type: str

    def validate(self) -> None:
        if not self.aircraft_type.strip():
            raise ValueError("Aircraft is required.")
        if not self.tail_number.strip():
            raise ValueError("Tail number is required.")
        if not self.pilot.strip():
            raise ValueError("Pilot is required.")
        if self.flight_type not in FLIGHT_TYPES:
            raise ValueError("Choose a valid type of flying.")
        if self.duration_minutes <= 0 or self.duration_minutes > 1440:
            raise ValueError("Hours flown must be greater than zero and no more than 24 hours.")


@dataclass(frozen=True)
class FlightEntry:
    id: int
    flight_date: date
    aircraft_type: str
    tail_number: str
    pilot: str
    copilot: str
    sortie_remarks: str
    duration_minutes: int
    flight_type: str
    created_at: str
    updated_at: str

    @property
    def duration_label(self) -> str:
        hours, minutes = divmod(self.duration_minutes, 60)
        return f"{hours:02d}:{minutes:02d}"

    @property
    def flight_type_label(self) -> str:
        return FLIGHT_TYPES[self.flight_type]
