import datetime
from zoneinfo import ZoneInfo
from freezegun import freeze_time
from main import is_it_tomorrow, check_midnight_cutoff

#Testing logic for midnight crossover.
def test_midnight_transition():
    #Define timezone and date.
    nyc_tz = ZoneInfo("America/New_York")
    tracked_date = datetime.date(2026, 12, 5)
    #Freeze time at 23:59:30.
    with freeze_time("2026-12-05 23:59:30-05:00", tick=True) as frozen_time:
        #It's still Dec 5th
        assert is_it_tomorrow(tracked_date, nyc_tz) is False
        #Move time forward by 35 seconds, crossing the midnight boundary
        frozen_time.tick(delta=datetime.timedelta(seconds=35))
        #It is now Dec 6th (midnight has passed)
        assert is_it_tomorrow(tracked_date, nyc_tz) is True

#Testing logic for ending timer and prompting user during crossover.
def test_timer_stops_at_midnight_and_logs_message(capsys):
    nyc_tz = ZoneInfo("America/New_York")
    fake_log = {}
    #Start the timer 30 seconds before midnight on Dec 5, 2026
    with freeze_time("2026-12-05 23:59:30-05:00") as frozen_time:
        start_dt = datetime.datetime.now(nyc_tz)
        #At 23:59:59, it is still Dec 5 -> timer must keep running
        frozen_time.move_to("2026-12-05 23:59:59-05:00")
        result = check_midnight_cutoff(start_dt, fake_log, nyc_tz, save_to_disk=False)
        assert result == start_dt
        assert fake_log == {}
        #Move time past midnight to 00:05:00 on Dec 6.
        frozen_time.move_to("2026-12-06 00:05:00-05:00")
        result = check_midnight_cutoff(start_dt, fake_log, nyc_tz, save_to_disk=False)
        # Timer should now be stopped (None)
        assert result is None
        #Only the 29 seconds between 23:59:30 and 23:59:59 should be logged to Dec 5.
        assert fake_log["2026-12-05"] == 29.0
        assert "2026-12-06" not in fake_log
        #Confirm the exact console output message
        captured = capsys.readouterr()
        assert (
            "It is now the next day, the timer has stopped at 11:59:59. "
            "If you would like to continue studying, please select Option 1. Start Timer again."
            in captured.out
        )