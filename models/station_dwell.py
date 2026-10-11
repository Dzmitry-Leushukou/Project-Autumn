"""Время стоянки.

dwell = dwell_base + doors * (open + close) + (off + on) / boarding_rate + delay
"""


def base_dwell(station):
    return station.dwell_base_s + (
        station.door_open_s + station.door_close_s if station.platform_doors else 0
    )


def dwell_time(station, off, on, delay):
    return base_dwell(station) + (off + on) / station.boarding_rate_pps + delay
