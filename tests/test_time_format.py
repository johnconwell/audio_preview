import pytest

from audio_preview.time_format import format_ms


@pytest.mark.parametrize(
    "ms, expected",
    [
        (0, "00:00"),
        (999, "00:00"),
        (1_000, "00:01"),
        (59_000, "00:59"),
        (59_999, "00:59"),
        (61_000, "01:01"),
        (600_000, "10:00"),
        (3_599_000, "59:59"),
        (3_600_000, "1:00:00"),
        (3_723_000, "1:02:03"),
        (36_000_000, "10:00:00"),
        (-5_000, "00:00"),
        (None, "00:00"),
    ],
)
def test_format_ms(ms, expected):
    assert format_ms(ms) == expected
