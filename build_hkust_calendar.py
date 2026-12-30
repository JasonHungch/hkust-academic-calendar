#!/usr/bin/env python3
"""HKUST 2026-27 官方校历 -> .ics (可导入 Apple Calendar / Google Calendar)

数据来源: https://registry.hkust.edu.hk/calendar_dates/dates26-27confirmed.pdf
分类(CATEGORIES): 学期节点 / 考试 / 假期 / 选课

用法: python3 build_hkust_calendar.py
输出: HKUST_2026-27_Calendar.ics
"""

from datetime import date, datetime, timedelta
from pathlib import Path

CAL_NAME = "HKUST 2026-27 校历"
OUT = Path(__file__).with_name("HKUST_2026-27_Calendar.ics")

# (开始, 结束含, 分类, 标题, 备注)
EVENTS = [
    # ---------- 学期节点 ----------
    ((2026, 9, 1), (2026, 9, 1), "学期节点", "2026-27 学年开始 / Fall Term 开学", "Commencement of the 2026-27 Academic Year; Fall Term commences"),
    ((2026, 11, 30), (2026, 11, 30), "学期节点", "Fall Term 最后一天上课", "Last day of Fall Term classes"),
    ((2026, 12, 1), (2026, 12, 5), "学期节点", "Study Break", "Study Break 1-5 Dec"),
    ((2026, 12, 19), (2026, 12, 19), "学期节点", "Fall Term 结束", "Last day of Fall Term"),
    ((2027, 1, 2), (2027, 1, 2), "学期节点", "Winter Term 开始", "Winter Term commences"),
    ((2027, 1, 29), (2027, 1, 29), "学期节点", "Winter Term 结束", "Last day of Winter Term"),
    ((2027, 2, 1), (2027, 2, 1), "学期节点", "Spring Term 开学", "Spring Term commences"),
    ((2027, 5, 8), (2027, 5, 8), "学期节点", "Spring Term 最后一天上课", "Last day of Spring Term classes"),
    ((2027, 5, 10), (2027, 5, 15), "学期节点", "Study Break", "Study Break 10-15 May"),
    ((2027, 5, 28), (2027, 5, 28), "学期节点", "Spring Term 结束", "Last day of Spring Term"),
    ((2027, 6, 14), (2027, 8, 7), "学期节点", "Summer Term", "Summer Term 14 Jun - 7 Aug"),

    # ---------- 考试 ----------
    ((2026, 12, 7), (2026, 12, 19), "考试", "Fall Term 考试周", "Fall Term Examinations 7-19 Dec"),
    ((2027, 5, 17), (2027, 5, 28), "考试", "Spring Term 考试周", "Spring Term Examinations 17-28 May"),

    # ---------- 假期 ----------
    ((2026, 9, 26), (2026, 9, 26), "假期", "中秋节翌日", "The day following the Chinese Mid-Autumn Festival"),
    ((2026, 10, 1), (2026, 10, 1), "假期", "国庆日", "National Day"),
    ((2026, 10, 19), (2026, 10, 19), "假期", "重阳节翌日", "The day following the Chung Yeung Festival"),
    ((2026, 12, 25), (2026, 12, 25), "假期", "圣诞节", "Christmas Day"),
    ((2026, 12, 26), (2026, 12, 26), "假期", "圣诞节后第一个工作日", "The first weekday after Christmas Day"),
    ((2027, 1, 1), (2027, 1, 1), "假期", "一月一日", "The first day of January"),
    ((2027, 2, 6), (2027, 2, 6), "假期", "农历年初一", "Lunar New Year's Day"),
    ((2027, 2, 8), (2027, 2, 8), "假期", "农历年初三", "The third day of Lunar New Year"),
    ((2027, 2, 9), (2027, 2, 9), "假期", "农历年初四", "The fourth day of Lunar New Year"),
    ((2027, 3, 25), (2027, 3, 30), "假期", "Mid-Term Break", "Mid-Term Break 25-30 Mar"),
    ((2027, 3, 26), (2027, 3, 26), "假期", "耶稣受难节", "Good Friday"),
    ((2027, 3, 27), (2027, 3, 27), "假期", "耶稣受难节翌日", "The day following Good Friday"),
    ((2027, 3, 29), (2027, 3, 29), "假期", "复活节星期一", "Easter Monday"),
    ((2027, 4, 5), (2027, 4, 5), "假期", "清明节", "Ching Ming Festival"),
    ((2027, 5, 1), (2027, 5, 1), "假期", "劳动节", "Labor Day"),
    ((2027, 5, 13), (2027, 5, 13), "假期", "佛诞", "The Birthday of the Buddha"),
    ((2027, 6, 9), (2027, 6, 9), "假期", "端午节", "Tuen Ng Festival"),
    ((2027, 7, 1), (2027, 7, 1), "假期", "香港特别行政区成立纪念日", "HKSAR Establishment Day"),

    # ---------- 选课 ----------
    ((2026, 8, 25), (2026, 8, 26), "选课", "Class Enrollment 开始 (UG)", "All UG students"),
    ((2026, 9, 1), (2026, 9, 14), "选课", "Add/Drop Period", "Fall 2026-27"),
    ((2027, 1, 26), (2027, 1, 27), "选课", "Class Enrollment 开始 (UG)", "All UG students"),
    ((2027, 2, 1), (2027, 2, 17), "选课", "Add/Drop Period", "Spring 2026-27"),
]


def dt(d: tuple[int, int, int]) -> date:
    return date(*d)


def esc(text: str) -> str:
    return (text.replace("\\", "\\\\").replace(";", "\\;")
                .replace(",", "\\,").replace("\n", "\\n"))


def fold(line: str) -> str:
    """RFC 5545: 每行不超过 75 字节，超出部分折行（续行前加一个空格）。"""
    out, buf = [], line.encode("utf-8")
    while len(buf) > 75:
        cut = 75
        while cut > 0 and (buf[cut] & 0xC0) == 0x80:  # 不要切断多字节字符
            cut -= 1
        out.append(buf[:cut].decode("utf-8"))
        buf = buf[cut:]
    out.append(buf.decode("utf-8"))
    return "\r\n ".join(out)


def build() -> str:
    stamp = datetime.now().strftime("%Y%m%dT%H%M%SZ")
    lines = [
        "BEGIN:VCALENDAR",
        "VERSION:2.0",
        "PRODID:-//Calendar Project//HKUST Academic Calendar 2026-27//EN",
        "CALSCALE:GREGORIAN",
        "METHOD:PUBLISH",
        f"X-WR-CALNAME:{esc(CAL_NAME)}",
        "X-WR-TIMEZONE:Asia/Hong_Kong",
    ]
    for start, end, cat, title, desc in EVENTS:
        s, e = dt(start), dt(end)
        lines += [
            "BEGIN:VEVENT",
            f"UID:{s.strftime('%Y%m%d')}-{abs(hash(title)) % 10**8}@hkust-calendar",
            f"DTSTAMP:{stamp}",
            f"DTSTART;VALUE=DATE:{s.strftime('%Y%m%d')}",
            f"DTEND;VALUE=DATE:{(e + timedelta(days=1)).strftime('%Y%m%d')}",  # DTEND 不含当天
            f"SUMMARY:{esc(title)}",
            f"DESCRIPTION:{esc(desc)}",
            f"CATEGORIES:{esc(cat)}",
            "TRANSP:TRANSPARENT",
            "END:VEVENT",
        ]
    lines.append("END:VCALENDAR")
    return "\r\n".join(fold(l) for l in lines) + "\r\n"


if __name__ == "__main__":
    OUT.write_text(build(), encoding="utf-8")
    print(f"wrote {OUT} ({len(EVENTS)} events)")
