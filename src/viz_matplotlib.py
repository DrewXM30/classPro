# -*- coding: utf-8 -*-
from __future__ import annotations
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np
import pandas as pd

# Windows 中文字体兼容（若字体存在）
try:
    plt.rcParams["font.sans-serif"] = ["Microsoft YaHei", "SimHei", "Arial Unicode MS"]
    plt.rcParams["axes.unicode_minus"] = False
except Exception:
    pass

def save_box_salary_by_exp(df: pd.DataFrame, out_path: str) -> None:
    d = df[df["salary_mid_month"].notna()].copy()
    order = ["0-1","1-3","3-5","5-10","10+","不限"]
    d = d[d["exp_level"].isin(order)]
    data = [d.loc[d["exp_level"]==lvl, "salary_mid_month"].values for lvl in order]
    plt.figure(figsize=(10,5))
    plt.boxplot(data, labels=order, showfliers=True)
    plt.xlabel("经验要求（年）"); plt.ylabel("月薪中位数（RMB）"); plt.title("不同经验要求的薪资分布（箱线图）")
    plt.tight_layout(); plt.savefig(out_path, dpi=200); plt.close()

def save_heatmap_city_exp(pivot: pd.DataFrame, out_path: str) -> None:
    plt.figure(figsize=(12,6))
    mat = pivot.values.astype(float)
    im = plt.imshow(mat, aspect="auto")
    plt.colorbar(im, label="中位月薪（RMB）")
    plt.yticks(range(len(pivot.index)), pivot.index.tolist())
    plt.xticks(range(len(pivot.columns)), pivot.columns.tolist())
    plt.xlabel("经验要求（年）"); plt.ylabel("城市"); plt.title("城市×经验 的薪资中位数热力图")
    plt.tight_layout(); plt.savefig(out_path, dpi=200); plt.close()

def save_scatter_exp_vs_salary(df: pd.DataFrame, out_path: str) -> None:
    d = df[df["salary_mid_month"].notna() & df["exp_mid_year"].notna()].copy()
    x = d["exp_mid_year"].astype(float).values
    y = d["salary_mid_month"].astype(float).values
    plt.figure(figsize=(8,5))
    plt.scatter(x, y, alpha=0.35)
    if len(x) > 5:
        coef = np.polyfit(x, y, 1)
        xs = np.linspace(np.nanmin(x), np.nanmax(x), 100)
        ys = coef[0]*xs + coef[1]
        plt.plot(xs, ys)
    plt.xlabel("经验（年，区间中值）"); plt.ylabel("月薪中位数（RMB）"); plt.title("经验与薪资关系（散点图）")
    plt.tight_layout(); plt.savefig(out_path, dpi=200); plt.close()
