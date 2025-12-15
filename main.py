# -*- coding: utf-8 -*-
from __future__ import annotations
import os
import pandas as pd

from src.load_and_clean import load_raw, clean_jobs
from src.analysis import city_salary_top, edu_salary, city_exp_heatmap_matrix, skill_top
from src.viz_matplotlib import save_box_salary_by_exp, save_heatmap_city_exp, save_scatter_exp_vs_salary
from src.viz_pyecharts import build_dashboard

def get_skill_dict():
    return {
        "Python": ["python"], "SQL":["sql"], "Excel":["excel"], "Tableau":["tableau"], "PowerBI":["powerbi","power bi"],
        "Pandas":["pandas"], "NumPy":["numpy"], "Matplotlib":["matplotlib"], "Pyecharts":["pyecharts"],
        "Spark":["spark"], "Hadoop":["hadoop"], "Hive":["hive"], "Flink":["flink"], "Kafka":["kafka"], "Airflow":["airflow"],
        "Docker":["docker"], "Linux":["linux"],
        "机器学习":["机器学习","ml","machine learning"], "深度学习":["深度学习","deep learning"], "NLP":["nlp","自然语言"],
        "推荐系统":["推荐","recommend"], "统计学":["统计","statistics"], "A/B测试":["a/b","ab测试","ab test","a/b测试"],
        "数据可视化":["数据可视化","可视化","visualization"],
        "XGBoost":["xgboost"], "LightGBM":["lightgbm","lgbm"], "PyTorch":["pytorch"], "TensorFlow":["tensorflow"],
        "LLM":["llm","大模型"], "R":["r语言"," stata","stata"," r "]
    }

def ensure_dirs(*paths):
    for p in paths:
        os.makedirs(p, exist_ok=True)

def main():
    root = os.path.dirname(os.path.abspath(__file__))
    data_dir = os.path.join(root, "data")
    out_fig = os.path.join(root, "outputs", "figures")
    out_html_dir = os.path.join(root, "outputs", "html")
    out_dir = os.path.join(root, "outputs")
    ensure_dirs(data_dir, out_fig, out_html_dir, out_dir)

    raw_path = os.path.join(data_dir, "jobs_raw.csv")
    clean_path = os.path.join(data_dir, "jobs_clean.csv")

    df_raw = load_raw(raw_path)
    df_clean = clean_jobs(df_raw, get_skill_dict())
    df_clean.to_csv(clean_path, index=False, encoding="utf-8-sig")

    top_city = city_salary_top(df_clean, topn=10)
    edu_df = edu_salary(df_clean)
    heat = city_exp_heatmap_matrix(df_clean, top_cities=10)
    skills = skill_top(df_clean, topn=25)

    metrics_path = os.path.join(out_dir, "metrics_summary.xlsx")
    with pd.ExcelWriter(metrics_path, engine="openpyxl") as w:
        top_city.to_excel(w, sheet_name="city_top", index=False)
        edu_df.to_excel(w, sheet_name="education", index=False)
        heat.reset_index().to_excel(w, sheet_name="city_exp_heat", index=False)
        skills.to_excel(w, sheet_name="skills_top", index=False)

    save_box_salary_by_exp(df_clean, os.path.join(out_fig, "box_salary_by_exp.png"))
    save_heatmap_city_exp(heat, os.path.join(out_fig, "heatmap_city_exp.png"))
    save_scatter_exp_vs_salary(df_clean, os.path.join(out_fig, "scatter_exp_vs_salary.png"))

    dashboard_path = os.path.join(out_html_dir, "dashboard_pyecharts.html")
    build_dashboard(top_city, skills, df_clean, dashboard_path)

    print("✅ 生成完成：")
    print(" -", dashboard_path)
    print(" -", metrics_path)

if __name__ == "__main__":
    main()
