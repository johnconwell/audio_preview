"""Format playback times for display."""


def format_ms(ms: int | None) -> str:
    """Format a time in milliseconds as ``mm:ss``, or ``h:mm:ss`` past an hour.

    Partial seconds are dropped. Negative or unknown values give ``00:00``.
    """
    if ms is None or ms < 0:
        ms = 0
    total_seconds = int(ms) // 1000
    hours, remainder = divmod(total_seconds, 3600)
    minutes, seconds = divmod(remainder, 60)
    if hours:
        return f"{hours}:{minutes:02d}:{seconds:02d}"
    return f"{minutes:02d}:{seconds:02d}"
