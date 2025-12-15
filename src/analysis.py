# -*- coding: utf-8 -*-
from __future__ import annotations
import pandas as pd

def city_salary_top(df: pd.DataFrame, topn: int = 10) -> pd.DataFrame:
    d = df[df["salary_mid_month"].notna()].copy()
    g = d.groupby("city").agg(
        n=("job_id","count"),
        salary_mean=("salary_mid_month","mean"),
        salary_median=("salary_mid_month","median")
    ).reset_index()
    # 保证柱状图稳定：过滤样本过少的城市
    g = g[g["n"] >= 10].sort_values("salary_median", ascending=False).head(topn)
    return g

def edu_salary(df: pd.DataFrame) -> pd.DataFrame:
    d = df[df["salary_mid_month"].notna()].copy()
    order = ["不限","大专","本科","硕士","博士"]
    return d.groupby("education").agg(
        n=("job_id","count"),
        salary_median=("salary_mid_month","median"),
        salary_mean=("salary_mid_month","mean")
    ).reindex(order).reset_index()

def city_exp_heatmap_matrix(df: pd.DataFrame, top_cities: int = 10) -> pd.DataFrame:
    d = df[df["salary_mid_month"].notna()].copy()
    top = d["city"].value_counts().head(top_cities).index.tolist()
    d = d[d["city"].isin(top)]
    pivot = d.pivot_table(index="city", columns="exp_level", values="salary_mid_month", aggfunc="median")
    return pivot.reindex(columns=["0-1","1-3","3-5","5-10","10+","不限"])

def skill_top(df: pd.DataFrame, topn: int = 25) -> pd.DataFrame:
    cols = [c for c in df.columns if c.startswith("skill_")]
    out = [(c.replace("skill_",""), int(df[c].fillna(0).sum())) for c in cols]
    return pd.DataFrame(out, columns=["skill","count"]).sort_values("count", ascending=False).head(topn)
