# ABOUTME: Self-contained Formula 1 MCP server launched over stdio by Temporal workers.
# Generates a rolling F1 calendar anchored to today's date so upcoming races are always in the immediate future.

from __future__ import annotations

import json
import os
from datetime import date, timedelta
from typing import Any

try:
    from mcp.server import MCPServer
except ImportError:  # pragma: no cover - fallback for mcp 1.x environments
    from mcp.server.fastmcp import FastMCP as MCPServer  # type: ignore[no-redef]

mcp = MCPServer("formula-one-server")

# All Location names are single-city strings verified against Open-Meteo's geocoding API.
_CALENDAR_TEMPLATE: list[dict[str, Any]] = [
    {
        "round": 1,
        "offset_weeks": -7,
        "event_name": "Australian Grand Prix",
        "official_name": "FORMULA 1 AUSTRALIAN GRAND PRIX",
        "location": "Melbourne",
        "country": "Australia",
        "circuit": "Albert Park Grand Prix Circuit",
        "lap_length_km": 5.278,
        "laps": 58,
        "base_lap_sec": 80.4,
    },
    {
        "round": 2,
        "offset_weeks": -6,
        "event_name": "Japanese Grand Prix",
        "official_name": "FORMULA 1 JAPANESE GRAND PRIX",
        "location": "Suzuka",
        "country": "Japan",
        "circuit": "Suzuka International Racing Course",
        "lap_length_km": 5.807,
        "laps": 53,
        "base_lap_sec": 91.2,
    },
    {
        "round": 3,
        "offset_weeks": -5,
        "event_name": "Miami Grand Prix",
        "official_name": "FORMULA 1 MIAMI GRAND PRIX",
        "location": "Miami",
        "country": "United States",
        "circuit": "Miami International Autodrome",
        "lap_length_km": 5.412,
        "laps": 57,
        "base_lap_sec": 89.7,
    },
    {
        "round": 4,
        "offset_weeks": -4,
        "event_name": "Emilia Romagna Grand Prix",
        "official_name": "FORMULA 1 GRAN PREMIO DELL'EMILIA-ROMAGNA",
        "location": "Imola",
        "country": "Italy",
        "circuit": "Autodromo Enzo e Dino Ferrari",
        "lap_length_km": 4.909,
        "laps": 63,
        "base_lap_sec": 77.5,
    },
    {
        "round": 5,
        "offset_weeks": -3,
        "event_name": "British Grand Prix",
        "official_name": "FORMULA 1 BRITISH GRAND PRIX",
        "location": "Silverstone",
        "country": "United Kingdom",
        "circuit": "Silverstone Circuit",
        "lap_length_km": 5.891,
        "laps": 52,
        "base_lap_sec": 88.6,
    },
    {
        "round": 6,
        "offset_weeks": -2,
        "event_name": "Spanish Grand Prix",
        "official_name": "FORMULA 1 GRAN PREMIO DE ESPANA",
        "location": "Barcelona",
        "country": "Spain",
        "circuit": "Circuit de Barcelona-Catalunya",
        "lap_length_km": 4.657,
        "laps": 66,
        "base_lap_sec": 76.9,
    },
    {
        "round": 7,
        "offset_weeks": 0,
        "event_name": "Monaco Grand Prix",
        "official_name": "FORMULA 1 GRAND PRIX DE MONACO",
        "location": "Monaco",
        "country": "Monaco",
        "circuit": "Circuit de Monaco",
        "lap_length_km": 3.337,
        "laps": 78,
        "base_lap_sec": 73.8,
    },
    {
        "round": 8,
        "offset_weeks": 1,
        "event_name": "Canadian Grand Prix",
        "official_name": "FORMULA 1 GRAND PRIX DU CANADA",
        "location": "Montreal",
        "country": "Canada",
        "circuit": "Circuit Gilles-Villeneuve",
        "lap_length_km": 4.361,
        "laps": 70,
        "base_lap_sec": 74.5,
    },
    {
        "round": 9,
        "offset_weeks": 2,
        "event_name": "Italian Grand Prix",
        "official_name": "FORMULA 1 GRAN PREMIO D'ITALIA",
        "location": "Monza",
        "country": "Italy",
        "circuit": "Autodromo Nazionale Monza",
        "lap_length_km": 5.793,
        "laps": 53,
        "base_lap_sec": 82.1,
    },
    {
        "round": 10,
        "offset_weeks": 3,
        "event_name": "Singapore Grand Prix",
        "official_name": "FORMULA 1 SINGAPORE GRAND PRIX",
        "location": "Singapore",
        "country": "Singapore",
        "circuit": "Marina Bay Street Circuit",
        "lap_length_km": 4.940,
        "laps": 62,
        "base_lap_sec": 95.4,
    },
    {
        "round": 11,
        "offset_weeks": 4,
        "event_name": "United States Grand Prix",
        "official_name": "FORMULA 1 UNITED STATES GRAND PRIX",
        "location": "Austin",
        "country": "United States",
        "circuit": "Circuit of the Americas",
        "lap_length_km": 5.513,
        "laps": 56,
        "base_lap_sec": 96.8,
    },
    {
        "round": 12,
        "offset_weeks": 5,
        "event_name": "Brazilian Grand Prix",
        "official_name": "FORMULA 1 GRANDE PREMIO DE SAO PAULO",
        "location": "Sao Paulo",
        "country": "Brazil",
        "circuit": "Autodromo Jose Carlos Pace",
        "lap_length_km": 4.309,
        "laps": 71,
        "base_lap_sec": 72.4,
    },
]

_DRIVERS: list[dict[str, Any]] = [
    {"code": "NOR", "number": 4, "name": "Lando Norris", "team": "McLaren", "nationality": "British"},
    {"code": "VER", "number": 1, "name": "Max Verstappen", "team": "Red Bull Racing", "nationality": "Dutch"},
    {"code": "LEC", "number": 16, "name": "Charles Leclerc", "team": "Ferrari", "nationality": "Monegasque"},
    {"code": "PIA", "number": 81, "name": "Oscar Piastri", "team": "McLaren", "nationality": "Australian"},
    {"code": "HAM", "number": 44, "name": "Lewis Hamilton", "team": "Ferrari", "nationality": "British"},
    {"code": "RUS", "number": 63, "name": "George Russell", "team": "Mercedes", "nationality": "British"},
    {"code": "SAI", "number": 55, "name": "Carlos Sainz", "team": "Williams", "nationality": "Spanish"},
    {"code": "ALO", "number": 14, "name": "Fernando Alonso", "team": "Aston Martin", "nationality": "Spanish"},
    {"code": "GAS", "number": 10, "name": "Pierre Gasly", "team": "Alpine", "nationality": "French"},
    {"code": "ALB", "number": 23, "name": "Alex Albon", "team": "Williams", "nationality": "Thai"},
]

_POINTS_BY_POSITION = [25, 18, 15, 12, 10, 8, 6, 4, 2, 1]


def _reference_date() -> date:
    override = os.environ.get("F1_REFERENCE_DATE")
    if override:
        return date.fromisoformat(override)
    return date.today()


def _next_race_sunday(ref: date) -> date:
    days_until_sunday = (6 - ref.weekday()) % 7
    if days_until_sunday < 2:
        days_until_sunday += 7
    return ref + timedelta(days=days_until_sunday)


def _format_lap_time(seconds: float) -> str:
    minutes = int(seconds // 60)
    rem = seconds - minutes * 60
    return f"{minutes}:{rem:06.3f}"


def _build_events(year: int | None = None) -> tuple[date, list[dict[str, Any]]]:
    ref = _reference_date()
    historical = year is not None and year < ref.year
    future = year is not None and year > ref.year

    if historical:
        first_may = date(year, 5, 1)
        anchor_sunday = first_may + timedelta(days=(6 - first_may.weekday()) % 7) + timedelta(weeks=6)
    elif future:
        first_march = date(year, 3, 1)
        first_sunday_march = first_march + timedelta(days=(6 - first_march.weekday()) % 7)
        anchor_sunday = first_sunday_march + timedelta(weeks=7)
    else:
        anchor_sunday = _next_race_sunday(ref)

    events: list[dict[str, Any]] = []
    for entry in _CALENDAR_TEMPLATE:
        race_day = anchor_sunday + timedelta(weeks=entry["offset_weeks"])
        fp_day = race_day - timedelta(days=2)
        quali_day = race_day - timedelta(days=1)
        is_completed = True if historical else (False if future else race_day < ref)
        is_next = (not historical) and (
            entry["round"] == 1 if future else entry["offset_weeks"] == 0
        )

        events.append(
            {
                "RoundNumber": entry["round"],
                "Country": entry["country"],
                "Location": entry["location"],
                "Circuit": entry["circuit"],
                "OfficialEventName": entry["official_name"],
                "EventName": entry["event_name"],
                "EventDate": race_day.isoformat(),
                "EventFormat": "conventional",
                "Session1": "Practice 1",
                "Session1DateUtc": f"{fp_day.isoformat()}T12:30:00Z",
                "Session2": "Practice 2",
                "Session2DateUtc": f"{fp_day.isoformat()}T16:00:00Z",
                "Session3": "Practice 3",
                "Session3DateUtc": f"{quali_day.isoformat()}T11:30:00Z",
                "Session4": "Qualifying",
                "Session4DateUtc": f"{quali_day.isoformat()}T15:00:00Z",
                "Session5": "Race",
                "Session5DateUtc": f"{race_day.isoformat()}T14:00:00Z",
                "Status": "Completed" if is_completed else "Upcoming",
                "IsNextRace": is_next,
                "_meta": entry,
            }
        )
    return ref, events


def _public_event(event: dict[str, Any]) -> dict[str, Any]:
    return {k: v for k, v in event.items() if not k.startswith("_")}


def _resolve_event(identifier: str, year: int | None = None) -> dict[str, Any] | None:
    _, events = _build_events(year)
    needle = identifier.strip().lower()

    if needle in {"next", "next race", "upcoming"}:
        for ev in events:
            if ev["Status"] == "Upcoming":
                return ev
        return events[-1]

    if needle in {"last", "previous", "latest", "most recent"}:
        completed = [ev for ev in events if ev["Status"] == "Completed"]
        return completed[-1] if completed else events[0]

    if needle.isdigit():
        round_num = int(needle)
        for ev in events:
            if ev["RoundNumber"] == round_num:
                return ev

    for ev in events:
        haystack = " ".join(
            [
                ev["EventName"],
                ev["OfficialEventName"],
                ev["Location"],
                ev["Country"],
                ev["Circuit"],
            ]
        ).lower()
        if needle in haystack:
            return ev
    return None


def _resolve_driver(identifier: str) -> dict[str, Any] | None:
    needle = identifier.strip().lower()
    for drv in _DRIVERS:
        if (
            needle == drv["code"].lower()
            or needle == str(drv["number"])
            or needle in drv["name"].lower()
        ):
            return drv
    return None


def _finishing_order_for_round(round_number: int) -> list[dict[str, Any]]:
    shift = (round_number - 1) % 4
    rotated = _DRIVERS[shift:] + _DRIVERS[:shift]
    return rotated


@mcp.tool()
def get_event_schedule(year: int | None = None) -> str:
    """Get the Formula 1 race calendar including dates, locations, circuits, and upcoming status.

    Args:
        year: Optional season year. Omit or pass the current year for the active rolling schedule.
    """
    ref, events = _build_events(year)
    public_events = [_public_event(ev) for ev in events]
    upcoming = [ev for ev in public_events if ev["Status"] == "Upcoming"]
    payload = {
        "reference_date": ref.isoformat(),
        "next_race": upcoming[0] if upcoming else None,
        "upcoming_races": upcoming,
        "events": public_events,
    }
    return json.dumps(payload, indent=2)


@mcp.tool()
def get_event_info(identifier: str = "next", year: int | None = None) -> str:
    """Get detailed information about a Formula 1 Grand Prix by name, city, round number, or 'next'.

    Args:
        identifier: Event name, city, round number, or 'next' (e.g. 'Monaco', 'Montreal', '7', 'next').
        year: Optional season year.
    """
    event = _resolve_event(identifier, year)
    if event is None:
        return json.dumps(
            {
                "error": f"No Grand Prix matched '{identifier}'.",
                "available_events": [ev["EventName"] for ev in _build_events(year)[1]],
            },
            indent=2,
        )
    meta = event["_meta"]
    info = _public_event(event)
    info["CircuitLengthKm"] = meta["lap_length_km"]
    info["ScheduledLaps"] = meta["laps"]
    return json.dumps(info, indent=2)


@mcp.tool()
def get_session_results(
    event_identifier: str = "last",
    session_name: str = "Race",
    year: int | None = None,
) -> str:
    """Get classification results for a Formula 1 Grand Prix session.

    Args:
        event_identifier: Event name, city, round number, or 'last' (e.g. 'Silverstone', '6', 'last').
        session_name: Session name (e.g. 'Race', 'Qualifying', 'FP1', 'FP2', 'FP3').
        year: Optional season year.
    """
    event = _resolve_event(event_identifier, year)
    if event is None:
        return json.dumps({"error": f"No Grand Prix matched '{event_identifier}'."}, indent=2)

    if event["Status"] == "Upcoming":
        return json.dumps(
            {
                "event": event["EventName"],
                "location": event["Location"],
                "event_date": event["EventDate"],
                "session": session_name,
                "status": "Upcoming",
                "message": (
                    f"{event['EventName']} in {event['Location']} has not taken place yet; "
                    f"it is scheduled for {event['EventDate']}."
                ),
            },
            indent=2,
        )

    meta = event["_meta"]
    order = _finishing_order_for_round(event["RoundNumber"])
    results = []
    for idx, drv in enumerate(order):
        pos = idx + 1
        gap_sec = round(idx * 2.85, 3)
        fastest = _format_lap_time(meta["base_lap_sec"] + idx * 0.18)
        results.append(
            {
                "Position": pos,
                "DriverNumber": drv["number"],
                "Abbreviation": drv["code"],
                "FullName": drv["name"],
                "TeamName": drv["team"],
                "GridPosition": ((idx + 1) % len(order)) + 1,
                "Status": "Finished",
                "Points": _POINTS_BY_POSITION[idx] if session_name.lower() == "race" else 0,
                "GapToLeader": "LEADER" if idx == 0 else f"+{gap_sec:.3f}s",
                "FastestLap": fastest,
            }
        )
    return json.dumps(
        {
            "event": event["EventName"],
            "location": event["Location"],
            "event_date": event["EventDate"],
            "session": session_name,
            "results": results,
        },
        indent=2,
    )


@mcp.tool()
def get_driver_info(
    driver_identifier: str,
    event_identifier: str = "last",
    session_name: str = "Race",
    year: int | None = None,
) -> str:
    """Get profile and session information about a Formula 1 driver.

    Args:
        driver_identifier: Driver 3-letter code, car number, or name (e.g. 'NOR', 'VER', 'Leclerc').
        event_identifier: Optional event name, round number, or 'last'.
        session_name: Optional session name (default 'Race').
        year: Optional season year.
    """
    drv = _resolve_driver(driver_identifier)
    if drv is None:
        return json.dumps(
            {
                "error": f"Unknown driver '{driver_identifier}'.",
                "available_drivers": [f"{d['code']} ({d['name']})" for d in _DRIVERS],
            },
            indent=2,
        )
    event = _resolve_event(event_identifier, year) or _build_events(year)[1][0]
    return json.dumps(
        {
            "DriverNumber": drv["number"],
            "Abbreviation": drv["code"],
            "FullName": drv["name"],
            "TeamName": drv["team"],
            "Nationality": drv["nationality"],
            "ContextEvent": event["EventName"],
            "ContextSession": session_name,
        },
        indent=2,
    )


@mcp.tool()
def analyze_driver_performance(
    driver_identifier: str,
    event_identifier: str = "last",
    session_name: str = "Race",
    year: int | None = None,
) -> str:
    """Analyze lap times and tyre stints for a driver in a completed Formula 1 session.

    Args:
        driver_identifier: Driver code, car number, or name (e.g. 'VER', 'NOR', 'Hamilton').
        event_identifier: Completed event name, round number, or 'last'.
        session_name: Session name (e.g. 'Race', 'Qualifying').
        year: Optional season year.
    """
    drv = _resolve_driver(driver_identifier)
    if drv is None:
        return json.dumps({"error": f"Unknown driver '{driver_identifier}'."}, indent=2)
    event = _resolve_event(event_identifier, year)
    if event is None:
        return json.dumps({"error": f"No Grand Prix matched '{event_identifier}'."}, indent=2)
    if event["Status"] == "Upcoming":
        return json.dumps(
            {
                "error": f"{event['EventName']} is upcoming on {event['EventDate']}; no lap data yet."
            },
            indent=2,
        )

    meta = event["_meta"]
    order = _finishing_order_for_round(event["RoundNumber"])
    rank = next((i for i, d in enumerate(order) if d["code"] == drv["code"]), 4)
    fastest_sec = round(meta["base_lap_sec"] + rank * 0.18, 3)
    avg_sec = round(fastest_sec + 1.42, 3)

    sample_laps = [
        {
            "LapNumber": lap,
            "LapTime": _format_lap_time(fastest_sec + (0.9 if lap < 20 else 0.35)),
            "Compound": "MEDIUM" if lap <= meta["laps"] // 2 else "HARD",
            "Stint": 1 if lap <= meta["laps"] // 2 else 2,
        }
        for lap in (1, 15, 30, 45, meta["laps"])
    ]
    return json.dumps(
        {
            "Event": event["EventName"],
            "Session": session_name,
            "DriverCode": drv["code"],
            "FullName": drv["name"],
            "TeamName": drv["team"],
            "TotalLaps": meta["laps"],
            "FastestLap": _format_lap_time(fastest_sec),
            "AverageLapTimeSeconds": avg_sec,
            "SampleLaps": sample_laps,
        },
        indent=2,
    )


@mcp.tool()
def compare_drivers(
    drivers: str,
    event_identifier: str = "last",
    session_name: str = "Race",
    year: int | None = None,
) -> str:
    """Compare pace and fastest laps across multiple Formula 1 drivers in a session.

    Args:
        drivers: Comma-separated driver codes or names (e.g. 'NOR,VER,LEC').
        event_identifier: Completed event name, round number, or 'last'.
        session_name: Session name (default 'Race').
        year: Optional season year.
    """
    event = _resolve_event(event_identifier, year)
    if event is None:
        return json.dumps({"error": f"No Grand Prix matched '{event_identifier}'."}, indent=2)
    if event["Status"] == "Upcoming":
        return json.dumps(
            {
                "error": f"{event['EventName']} is upcoming on {event['EventDate']}; no session data yet."
            },
            indent=2,
        )

    meta = event["_meta"]
    order = _finishing_order_for_round(event["RoundNumber"])
    comparisons = []
    for token in drivers.split(","):
        drv = _resolve_driver(token)
        if drv is None:
            comparisons.append({"Query": token.strip(), "Error": "Unknown driver"})
            continue
        rank = next((i for i, d in enumerate(order) if d["code"] == drv["code"]), 5)
        fastest_sec = round(meta["base_lap_sec"] + rank * 0.18, 3)
        comparisons.append(
            {
                "DriverCode": drv["code"],
                "FullName": drv["name"],
                "TeamName": drv["team"],
                "FinishPosition": rank + 1,
                "FastestLap": _format_lap_time(fastest_sec),
                "FastestLapNumber": max(1, meta["laps"] - 4 - rank),
                "TotalLaps": meta["laps"],
                "AverageLapTimeSeconds": round(fastest_sec + 1.42, 3),
            }
        )
    return json.dumps(
        {
            "Event": event["EventName"],
            "Session": session_name,
            "Comparisons": comparisons,
        },
        indent=2,
    )


@mcp.tool()
def get_telemetry(
    driver_identifier: str,
    event_identifier: str = "last",
    session_name: str = "Race",
    lap_number: int | None = None,
    year: int | None = None,
) -> str:
    """Get lap telemetry samples (speed, throttle, brake, gear, RPM, DRS) for a driver.

    Args:
        driver_identifier: Driver code, car number, or name (e.g. 'LEC', 'VER').
        event_identifier: Completed event name, round number, or 'last'.
        session_name: Session name (default 'Race').
        lap_number: Optional lap number (defaults to fastest lap).
        year: Optional season year.
    """
    drv = _resolve_driver(driver_identifier)
    if drv is None:
        return json.dumps({"error": f"Unknown driver '{driver_identifier}'."}, indent=2)
    event = _resolve_event(event_identifier, year)
    if event is None:
        return json.dumps({"error": f"No Grand Prix matched '{event_identifier}'."}, indent=2)
    if event["Status"] == "Upcoming":
        return json.dumps(
            {
                "error": f"{event['EventName']} is upcoming on {event['EventDate']}; no telemetry yet."
            },
            indent=2,
        )

    meta = event["_meta"]
    order = _finishing_order_for_round(event["RoundNumber"])
    rank = next((i for i, d in enumerate(order) if d["code"] == drv["code"]), 3)
    fastest_sec = round(meta["base_lap_sec"] + rank * 0.18, 3)
    chosen_lap = lap_number or max(1, meta["laps"] - 4)
    top_speed = 328 - rank

    samples = [
        {"DistanceM": 0, "SpeedKmh": 292, "ThrottlePct": 100, "Brake": False, "Gear": 7, "RPM": 11400, "DRS": 1},
        {"DistanceM": 650, "SpeedKmh": top_speed, "ThrottlePct": 100, "Brake": False, "Gear": 8, "RPM": 11950, "DRS": 1},
        {"DistanceM": 920, "SpeedKmh": 118, "ThrottlePct": 12, "Brake": True, "Gear": 3, "RPM": 8900, "DRS": 0},
        {"DistanceM": 2100, "SpeedKmh": 246, "ThrottlePct": 96, "Brake": False, "Gear": 6, "RPM": 11100, "DRS": 0},
        {"DistanceM": int(meta["lap_length_km"] * 1000), "SpeedKmh": 298, "ThrottlePct": 100, "Brake": False, "Gear": 8, "RPM": 11650, "DRS": 1},
    ]
    return json.dumps(
        {
            "event": event["EventName"],
            "circuit": event["Circuit"],
            "driver": drv["name"],
            "driver_code": drv["code"],
            "lapInfo": {
                "LapNumber": chosen_lap,
                "LapTime": _format_lap_time(fastest_sec),
                "Compound": "HARD",
                "TopSpeedKmh": top_speed,
            },
            "telemetry": samples,
        },
        indent=2,
    )


@mcp.tool()
def get_championship_standings(
    year: int | None = None,
    round_num: int | None = None,
) -> str:
    """Get Formula 1 World Drivers' and Constructors' Championship standings.

    Args:
        year: Optional season year.
        round_num: Optional completed round cap.
    """
    _, events = _build_events(year)
    completed = [ev for ev in events if ev["Status"] == "Completed"]
    if round_num is not None:
        completed = [ev for ev in completed if ev["RoundNumber"] <= round_num]

    driver_points: dict[str, int] = {d["code"]: 0 for d in _DRIVERS}
    driver_wins: dict[str, int] = {d["code"]: 0 for d in _DRIVERS}
    team_points: dict[str, int] = {}

    for ev in completed:
        order = _finishing_order_for_round(ev["RoundNumber"])
        for idx, drv in enumerate(order):
            pts = _POINTS_BY_POSITION[idx]
            driver_points[drv["code"]] += pts
            if idx == 0:
                driver_wins[drv["code"]] += 1
            team_points[drv["team"]] = team_points.get(drv["team"], 0) + pts

    sorted_drivers = sorted(
        _DRIVERS,
        key=lambda d: (driver_points[d["code"]], driver_wins[d["code"]]),
        reverse=True,
    )
    drivers_table = [
        {
            "Position": idx + 1,
            "DriverCode": drv["code"],
            "FullName": drv["name"],
            "TeamName": drv["team"],
            "Points": driver_points[drv["code"]],
            "Wins": driver_wins[drv["code"]],
        }
        for idx, drv in enumerate(sorted_drivers)
    ]
    sorted_teams = sorted(team_points.items(), key=lambda kv: kv[1], reverse=True)
    constructors_table = [
        {"Position": idx + 1, "TeamName": team, "Points": pts}
        for idx, (team, pts) in enumerate(sorted_teams)
    ]
    return json.dumps(
        {
            "rounds_completed": len(completed),
            "drivers": drivers_table,
            "constructors": constructors_table,
        },
        indent=2,
    )


if __name__ == "__main__":
    mcp.run(transport="stdio")
