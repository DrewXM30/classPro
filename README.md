# 招聘岗位薪资与技能需求可视化（Pyecharts 真交互版 · 最终修复版）

## 安装依赖
```bash
pip install -r requirements.txt
```

## 运行
```bash
python main.py
```

## 打开交互看板（推荐）
不要用 file:// 打开，建议用本地静态服务器：
```bash
python -m http.server 8000
```
浏览器打开：
`http://localhost:8000/outputs/html/dashboard_pyecharts.html`

## 输出
- outputs/html/dashboard_pyecharts.html（地图/词云/缩放）
- outputs/figures/*.png（箱线图/热力图/散点图）
- outputs/metrics_summary.xlsx


## 地图没有数据怎么办？
地图需要“省份名称”和 ECharts 地图区域名称完全一致（如“广东省”“北京市”“广西壮族自治区”）。本项目已做标准化修复；如果你换成真实数据，记得在 `src/viz_pyecharts.py` 的 `city_to_prov_short` 中补充更多城市映射。
