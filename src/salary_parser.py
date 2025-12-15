# -*- coding: utf-8 -*-
from __future__ import annotations
import re
from dataclasses import dataclass
from typing import Optional

@dataclass
class SalaryParsed:
    salary_min_month: Optional[float]
    salary_max_month: Optional[float]
    salary_mid_month: Optional[float]
    salary_months: Optional[int]
    ok: bool

K_RANGE_RE = re.compile(r"(?P<lo>\d+(?:\.\d+)?)\s*[-~]\s*(?P<hi>\d+(?:\.\d+)?)\s*(?P<k>[kK])")
ANNUAL_WAN_RE = re.compile(r"(?P<lo>\d+(?:\.\d+)?)\s*[-~]\s*(?P<hi>\d+(?:\.\d+)?)\s*万\s*/?\s*年")
MONTHS_RE = re.compile(r"(?P<m>\d{2})\s*薪")

def parse_salary(s: str) -> SalaryParsed:
    if s is None:
        return SalaryParsed(None, None, None, None, False)
    s = str(s).strip()
    if (not s) or ("面议" in s) or ("面谈" in s):
        return SalaryParsed(None, None, None, None, False)

    mm = MONTHS_RE.search(s)
    months = int(mm.group("m")) if mm else 12

    ma = ANNUAL_WAN_RE.search(s)
    if ma:
        lo = float(ma.group("lo")) * 10000.0 / 12.0
        hi = float(ma.group("hi")) * 10000.0 / 12.0
        return SalaryParsed(lo, hi, (lo+hi)/2.0, months, True)

    mk = K_RANGE_RE.search(s)
    if mk:
        lo = float(mk.group("lo")) * 1000.0
        hi = float(mk.group("hi")) * 1000.0
        return SalaryParsed(lo, hi, (lo+hi)/2.0, months, True)

    return SalaryParsed(None, None, None, months, False)
