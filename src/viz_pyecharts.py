# -*- coding: utf-8 -*-
from __future__ import annotations

import pandas as pd
from pyecharts.charts import Bar, Line, WordCloud, Map, Page
from pyecharts import options as opts

def city_salary_bar(top_city: pd.DataFrame) -> Bar:
    x = top_city["city"].tolist()
    y = (top_city["salary_median"] / 1000.0).round(1).tolist()

    # 不使用 JsCode，避免浏览器 SyntaxError（某些环境会因字符串/编码导致 JS 不可解析）
    return (
        Bar(init_opts=opts.InitOpts(width="1100px", height="420px"))
        .add_xaxis(x)
        .add_yaxis("中位月薪(k)", y)
        .set_global_opts(
            title_opts=opts.TitleOpts(title="城市薪资 Top10（中位月薪）"),
            tooltip_opts=opts.TooltipOpts(trigger="axis"),
            xaxis_opts=opts.AxisOpts(axislabel_opts=opts.LabelOpts(rotate=25)),
            datazoom_opts=[opts.DataZoomOpts(type_="inside"), opts.DataZoomOpts()],
        )
    )

def skill_wordcloud(skill_df: pd.DataFrame) -> WordCloud:
    data = list(zip(skill_df["skill"].tolist(), skill_df["count"].astype(int).tolist()))
    return (
        WordCloud(init_opts=opts.InitOpts(width="1100px", height="520px"))
        .add("", data, word_size_range=[10, 70], shape="circle")
        .set_global_opts(title_opts=opts.TitleOpts(title="技能需求词云（Top）"))
    )

def weekly_post_line(df: pd.DataFrame) -> Line:
    d = df.copy()
    d["post_date"] = pd.to_datetime(d["post_date"], errors="coerce")
    d = d.dropna(subset=["post_date"])
    g = d.groupby(d["post_date"].dt.to_period("W")).size().reset_index(name="count")
    g["week"] = g["post_date"].astype(str)

    return (
        Line(init_opts=opts.InitOpts(width="1100px", height="420px"))
        .add_xaxis(g["week"].tolist())
        .add_yaxis("岗位数", g["count"].tolist(), is_smooth=False)
        .set_global_opts(
            title_opts=opts.TitleOpts(title="岗位发布数量趋势（按周）"),
            xaxis_opts=opts.AxisOpts(axislabel_opts=opts.LabelOpts(rotate=20)),
            datazoom_opts=[opts.DataZoomOpts(type_="inside"), opts.DataZoomOpts()],
            tooltip_opts=opts.TooltipOpts(trigger="axis"),
        )
    )

def province_salary_map(df: pd.DataFrame) -> Map:
    """省份薪资分布（中位月薪）

    ✅ 修复：ECharts 的 china 地图区域名称通常带后缀（如“广东省”“北京市”“广西壮族自治区”）。
    如果传入“广东/北京”等简称会匹配不上，导致整张图看起来“没有数据”（tooltip 显示 NaN）。
    本函数会把省份名称标准化为地图可识别的名称。
    """

    # 直辖市（地图上通常是 *市）
    muni = {"北京": "北京市", "上海": "上海市", "天津": "天津市", "重庆": "重庆市"}

    # 自治区/特别行政区（地图上通常是完整名称）
    special = {
        "内蒙古": "内蒙古自治区",
        "广西": "广西壮族自治区",
        "西藏": "西藏自治区",
        "宁夏": "宁夏回族自治区",
        "新疆": "新疆维吾尔自治区",
        "香港": "香港特别行政区",
        "澳门": "澳门特别行政区",
        "台湾": "台湾省",
    }

    # 省份简称 -> “xx省”
    provinces = [
        "河北","山西","辽宁","吉林","黑龙江","江苏","浙江","安徽","福建","江西","山东",
        "河南","湖北","湖南","广东","海南","四川","贵州","云南","陕西","甘肃","青海"
    ]
    prov_to_full = {p: f"{p}省" for p in provinces}
    prov_to_full.update(muni)
    prov_to_full.update(special)

    def normalize_city_name(x: str) -> str:
        x = "" if x is None else str(x).strip()
        # 去掉常见后缀（适配 “南京市/杭州市/广州市”等）
        for suf in ("市", "地区", "盟", "州", "县", "区", "新区"):
            if x.endswith(suf) and len(x) > 2:
                x = x[:-len(suf)]
                break
        return x

    # city -> 省份简称（可扩展：换成真实数据时补充更多城市映射）
    city_to_prov_short = {
        "北京":"北京","上海":"上海","天津":"天津","重庆":"重庆",
        "广州":"广东","深圳":"广东",
        "杭州":"浙江","宁波":"浙江","温州":"浙江",
        "成都":"四川","绵阳":"四川",
        "武汉":"湖北",
        "南京":"江苏","苏州":"江苏","无锡":"江苏",
        "西安":"陕西",
    }

    d = df[df["salary_mid_month"].notna()].copy()
    d["city_norm"] = d["city"].apply(normalize_city_name)

    # 先尝试映射到省份简称
    d["prov_short"] = d["city_norm"].map(city_to_prov_short)

    # 若 city 本身就是“广东省/北京市/广西壮族自治区”等，直接当 full name 用
    def to_full_name(prov_short: str, raw_city: str) -> str:
        raw = "" if raw_city is None else str(raw_city).strip()
        if any(raw.endswith(suf) for suf in ("省", "市", "自治区", "特别行政区")):
            return raw
        if prov_short in prov_to_full:
            return prov_to_full[prov_short]
        if raw in prov_to_full:
            return prov_to_full[raw]
        return ""

    d["province_full"] = [to_full_name(ps, rc) for ps, rc in zip(d["prov_short"], d["city"])]

    # 丢弃无法识别的地区（否则会导致 NaN 或完全不上色）
    d = d[d["province_full"] != ""]

    prov = d.groupby("province_full").agg(
        salary_median=("salary_mid_month","median"),
        n=("job_id","count")
    ).reset_index()

    data = list(zip(prov["province_full"].tolist(), (prov["salary_median"]/1000.0).round(1).tolist()))
    vmax = max([v for _, v in data]) if data else None

    return (
        Map(init_opts=opts.InitOpts(width="1100px", height="520px"))
        .add("中位月薪(k)", data, "china")
        .set_global_opts(
            title_opts=opts.TitleOpts(title="省份薪资分布（中位月薪）"),
            visualmap_opts=opts.VisualMapOpts(is_piecewise=False, max_=vmax),
            tooltip_opts=opts.TooltipOpts(formatter="{b}<br/>{c}k"),
        )
    )

def build_dashboard(top_city: pd.DataFrame, skill_df: pd.DataFrame, df_clean: pd.DataFrame, out_html: str) -> None:
    # 用 SimplePageLayout：更稳定，不容易出现空框
    page = Page(page_title="招聘薪资与技能需求可视化看板（Pyecharts）", layout=Page.SimplePageLayout)
    page.add(
        city_salary_bar(top_city),
        skill_wordcloud(skill_df),
        weekly_post_line(df_clean),
        province_salary_map(df_clean),
    )
    page.render(out_html)
