# -*- coding: utf-8 -*-
from __future__ import annotations
import re
from typing import Dict, List, Tuple, Optional
import pandas as pd
import numpy as np
from .salary_parser import parse_salary

def parse_experience(exp_raw: str) -> Tuple[Optional[float], Optional[float], str]:
    if exp_raw is None or (isinstance(exp_raw, float) and np.isnan(exp_raw)):
        return None, None, "不限"
    s = str(exp_raw).strip()
    if "应届" in s or "无经验" in s:
        return 0.0, 0.0, "0-1"
    if "不限" in s:
        return None, None, "不限"
    m = re.search(r"(\d+)\s*年\s*以上", s)
    if m:
        return float(m.group(1)), None, "10+"
    m = re.search(r"(\d+)\s*[-~]\s*(\d+)\s*年", s)
    if m:
        lo = float(m.group(1)); hi = float(m.group(2))
        lvl = "0-1" if hi<=1 else "1-3" if hi<=3 else "3-5" if hi<=5 else "5-10" if hi<=10 else "10+"
        return lo, hi, lvl
    return None, None, "不限"

def build_skill_flags(text: str, skill_dict: Dict[str, List[str]]) -> Dict[str, int]:
    t = "" if text is None or (isinstance(text, float) and np.isnan(text)) else str(text)
    t = t.lower()
    return {f"skill_{k}": int(any(a.lower() in t for a in v)) for k, v in skill_dict.items()}

def load_raw(path: str) -> pd.DataFrame:
    return pd.read_csv(path, encoding="utf-8-sig")

def clean_jobs(df: pd.DataFrame, skill_dict: Dict[str, List[str]]) -> pd.DataFrame:
    out = df.copy()

    parsed = out["salary_raw"].apply(parse_salary)
    out["salary_min_month"] = parsed.apply(lambda x: x.salary_min_month)
    out["salary_max_month"] = parsed.apply(lambda x: x.salary_max_month)
    out["salary_mid_month"] = parsed.apply(lambda x: x.salary_mid_month)
    out["salary_months"] = parsed.apply(lambda x: x.salary_months)
    out["salary_ok"] = parsed.apply(lambda x: x.ok)

    exp = out["experience_raw"].apply(parse_experience)
    out["exp_min_year"] = exp.apply(lambda x: x[0])
    out["exp_max_year"] = exp.apply(lambda x: x[1])
    out["exp_level"] = exp.apply(lambda x: x[2])
    out["exp_mid_year"] = out[["exp_min_year","exp_max_year"]].mean(axis=1)

    skill_flags = out["skills_raw"].apply(lambda x: build_skill_flags(x, skill_dict))
    out = pd.concat([out, pd.DataFrame(list(skill_flags))], axis=1)

    out.loc[(out["salary_mid_month"] < 3000) | (out["salary_mid_month"] > 200000), "salary_mid_month"] = np.nan
    return out
