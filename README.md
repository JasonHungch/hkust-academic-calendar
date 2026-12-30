# HKUST Academic Calendar to iCalendar

A Python generator for an iCalendar file containing HKUST's 2026–27 academic dates. The result can be imported into calendar applications such as Apple Calendar or Google Calendar.

The events are manually encoded in the script from the official HKUST calendar; the script does not parse the PDF automatically. Check dates against the official source before relying on them.

## Usage

Run `python3 build_hkust_calendar.py`. It writes `HKUST_2026-27_Calendar.ics` beside the script. Python 3 and its standard library are sufficient.

Source: https://registry.hkust.edu.hk/calendar_dates/dates26-27confirmed.pdf
