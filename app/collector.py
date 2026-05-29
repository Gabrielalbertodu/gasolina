from app.collectors import collect_all, collect_fuel_prices


def collect_once() -> int:
    result = collect_all()
    return int(result.get("fuel_rows", 0))


def start_scheduler() -> None:
    from app.scheduler import start_scheduler as start_apscheduler

    start_apscheduler()


__all__ = ["collect_all", "collect_fuel_prices", "collect_once", "start_scheduler"]
