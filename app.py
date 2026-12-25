"""数据洞察工作台 · 一个开箱即用的 Streamlit 交互式数据分析应用。

内置三份示例数据集，也支持上传 CSV / Excel，自动完成字段识别、筛选、
指标概览、趋势与分布分析、相关性探索，并支持结果导出。
"""

from __future__ import annotations

import io

import numpy as np
import pandas as pd
import plotly.express as px
import plotly.graph_objects as go
import streamlit as st

# --------------------------------------------------------------------------- #
# 页面基础配置
# --------------------------------------------------------------------------- #
st.set_page_config(
    page_title="数据洞察工作台",
    page_icon="📊",
    layout="wide",
    initial_sidebar_state="expanded",
)

PALETTE = ["#4C7DF0", "#22C1A6", "#F5A524", "#F2617A", "#8B5CF6", "#0EA5E9", "#64748B"]
FONT = "system-ui, -apple-system, 'Segoe UI', 'PingFang SC', 'Microsoft YaHei', sans-serif"

CUSTOM_CSS = """
<style>
  .block-container {max-width: 1360px; padding-top: 1.4rem; padding-bottom: 3rem;}
  .hero {
      background: linear-gradient(115deg, #0F172A 0%, #1E3A8A 52%, #0E7490 100%);
      border-radius: 22px; padding: 30px 34px; color: #FFFFFF;
      box-shadow: 0 18px 40px rgba(15, 23, 42, 0.22); margin-bottom: 22px;
  }
  .hero h1 {font-size: 30px; font-weight: 700; margin: 0 0 8px 0; letter-spacing: .5px;}
  .hero p  {margin: 0; color: #CBD5E1; font-size: 14.5px; line-height: 1.7;}
  .hero .tag {
      display: inline-block; margin-right: 8px; margin-top: 14px; padding: 4px 12px;
      border-radius: 999px; background: rgba(255,255,255,.12);
      border: 1px solid rgba(255,255,255,.25); font-size: 12px; color: #E2E8F0;
  }
  .kpi {
      background: #FFFFFF; border: 1px solid #E6EAF2; border-radius: 16px;
      padding: 16px 18px; box-shadow: 0 6px 18px rgba(15, 23, 42, 0.05); height: 100%;
  }
  .kpi .label {font-size: 12.5px; color: #64748B; letter-spacing: .3px;}
  .kpi .value {font-size: 26px; font-weight: 700; color: #0F172A; margin-top: 6px; line-height: 1.2;}
  .kpi .hint  {font-size: 12px; color: #94A3B8; margin-top: 6px;}
  .section {
      font-size: 16px; font-weight: 650; color: #0F172A; margin: 6px 0 2px 0;
      padding-left: 10px; border-left: 4px solid #4C7DF0;
  }
  .section-sub {font-size: 13px; color: #64748B; margin: 0 0 10px 14px;}
  div[data-testid="stMetricValue"] {font-size: 24px;}
  .footer {text-align: center; color: #94A3B8; font-size: 12.5px; margin-top: 34px;}
</style>
"""

st.markdown(CUSTOM_CSS, unsafe_allow_html=True)


# --------------------------------------------------------------------------- #
# 示例数据集
# --------------------------------------------------------------------------- #
@st.cache_data(show_spinner=False)
def load_air_quality() -> pd.DataFrame:
    """城市空气质量：6 座城市 2024 年逐日数据。"""
    rng = np.random.default_rng(7)
    dates = pd.date_range("2024-01-01", "2024-12-31", freq="D")
    cities = {
        "北京": (78, 26), "上海": (62, 18), "广州": (48, 14),
        "成都": (72, 22), "武汉": (66, 20), "西安": (85, 27),
    }
    frames = []
    for city, (base, amp) in cities.items():
        season = np.cos((dates.dayofyear - 15) / 365 * 2 * np.pi) * amp
        noise = rng.normal(0, 9, len(dates))
        aqi = np.clip(base - season + noise, 18, None)
        frames.append(pd.DataFrame({
            "日期": dates,
            "城市": city,
            "AQI": aqi.round(0),
            "PM2.5": np.clip(aqi * 0.62 + rng.normal(0, 6, len(dates)), 5, None).round(1),
            "PM10": np.clip(aqi * 0.95 + rng.normal(0, 10, len(dates)), 8, None).round(1),
            "气温": (15 - season * 0.85 + rng.normal(0, 2.6, len(dates))).round(1),
            "湿度": np.clip(62 + season * 0.9 + rng.normal(0, 7, len(dates)), 18, 98).round(1),
        }))
    return pd.concat(frames, ignore_index=True)


@st.cache_data(show_spinner=False)
def load_sales() -> pd.DataFrame:
    """电商销售：12 个月 × 5 品类 × 3 渠道。"""
    rng = np.random.default_rng(21)
    months = pd.date_range("2024-01-01", periods=12, freq="MS")
    categories = {"数码家电": 420, "美妆个护": 310, "服饰鞋包": 280, "食品生鲜": 190, "家居日用": 150}
    channels = {"App": 1.0, "小程序": 0.65, "网页": 0.4}
    rows = []
    for m_idx, month in enumerate(months):
        season = 1 + 0.28 * np.sin((m_idx + 2) / 12 * 2 * np.pi)
        for cat, base in categories.items():
            for ch, ratio in channels.items():
                orders = max(12, int(rng.normal(base * ratio * season * (1 + m_idx * 0.012), 22)))
                aov = float(np.clip(rng.normal(238 if cat == "数码家电" else 126, 18), 45, None))
                rows.append({
                    "月份": month,
                    "品类": cat,
                    "渠道": ch,
                    "订单量": orders,
                    "客单价": round(aov, 1),
                    "销售额": round(orders * aov, 1),
                    "转化率": round(float(np.clip(rng.normal(3.4 * ratio + 0.6, 0.5), 0.4, 9)), 2),
                })
    return pd.DataFrame(rows)


@st.cache_data(show_spinner=False)
def load_students() -> pd.DataFrame:
    """学习行为：320 名学生的专业、年级与学习投入。"""
    rng = np.random.default_rng(33)
    majors = ["数据科学", "计算机科学", "软件工程", "电子信息", "统计学"]
    grades = ["大一", "大二", "大三", "大四"]
    n = 320
    major = rng.choice(majors, n)
    grade = rng.choice(grades, n)
    base = np.select(
        [major == "数据科学", major == "计算机科学", major == "统计学"],
        [82, 79, 80], default=76,
    )
    grade_bonus = pd.Series(grade).map({"大一": -1.5, "大二": 0.5, "大三": 1.8, "大四": 0.8}).to_numpy()
    study_hours = np.clip(rng.normal(3.6, 1.1, n) + grade_bonus * 0.2, 0.4, 8.5)
    screen_hours = np.clip(rng.normal(5.2, 1.4, n) - (study_hours - 3.6) * 0.35, 1.0, 10.5)
    score = np.clip(base + grade_bonus + study_hours * 2.1 - (screen_hours - 5.2) * 1.15
                    + rng.normal(0, 4.2, n), 42, 100)
    return pd.DataFrame({
        "学生编号": [f"S{i:03d}" for i in range(1, n + 1)],
        "专业": major,
        "年级": grade,
        "周学习时长": study_hours.round(2),
        "日屏幕时长": screen_hours.round(2),
        "绩点": (score / 25).round(2),
        "综合成绩": score.round(1),
    })


DATASETS = {
    "城市空气质量（2024 逐日）": load_air_quality,
    "电商销售（月度 × 品类 × 渠道）": load_sales,
    "学生学习行为（320 人）": load_students,
}


# --------------------------------------------------------------------------- #
# 数据读取与字段识别
# --------------------------------------------------------------------------- #
def read_uploaded(file) -> pd.DataFrame:
    name = file.name.lower()
    if name.endswith((".xlsx", ".xls")):
        return pd.read_excel(file)
    raw = file.getvalue()
    for encoding in ("utf-8-sig", "utf-8", "gbk"):
        try:
            return pd.read_csv(io.BytesIO(raw), encoding=encoding)
        except Exception:
            continue
    return pd.read_csv(io.BytesIO(raw), encoding="latin-1")


def detect_columns(df: pd.DataFrame):
    date_cols, num_cols, cat_cols = [], [], []
    for col in df.columns:
        series = df[col]
        if pd.api.types.is_datetime64_any_dtype(series):
            date_cols.append(col)
        elif pd.api.types.is_numeric_dtype(series):
            if 2 <= series.nunique() <= 12 and float(series).is_integer().all():
                cat_cols.append(col)
            else:
                num_cols.append(col)
        else:
            nunique = series.nunique()
            if 1 <= nunique <= 30:
                cat_cols.append(col)
    return date_cols, num_cols, cat_cols


# --------------------------------------------------------------------------- #
# 侧边栏：数据源与筛选
# --------------------------------------------------------------------------- #
with st.sidebar:
    st.markdown("### 📁 数据源")
    source = st.radio("选择数据", ["内置示例", "上传文件"], label_visibility="collapsed")

    df = None
    dataset_name = ""
    if source == "内置示例":
        picked = st.selectbox("示例数据集", list(DATASETS.keys()))
        df = DATASETS[picked]()
        dataset_name = picked
    else:
        uploaded = st.file_uploader("上传 CSV / Excel", type=["csv", "xlsx", "xls"])
        if uploaded is not None:
            try:
                df = read_uploaded(uploaded)
                dataset_name = uploaded.name
            except Exception as exc:  # noqa: BLE001
                st.error(f"文件解析失败：{exc}")
    st.markdown("---")

st.markdown(
    """
    <div class="hero">
      <h1>📊 数据洞察工作台</h1>
      <p>上传一份表格或选用内置示例，即可自动识别字段类型，完成筛选、指标概览、
      趋势与分布分析、相关性探索，并一键导出结果。</p>
      <span class="tag">Streamlit</span><span class="tag">Pandas</span>
      <span class="tag">Plotly</span><span class="tag">交互式分析</span>
    </div>
    """,
    unsafe_allow_html=True,
)

if df is None or df.empty:
    st.info("👈 在左侧选择一份内置示例数据集，或上传自己的 CSV / Excel 文件开始分析。")
    st.markdown(
        '<div class="footer">数据洞察工作台 · 使用 Streamlit + Plotly 构建</div>',
        unsafe_allow_html=True,
    )
    st.stop()

df = df.copy()
date_cols, num_cols, cat_cols = detect_columns(df)

# --------------------------------------------------------------------------- #
# 筛选器
# --------------------------------------------------------------------------- #
filtered = df.copy()
with st.sidebar:
    st.markdown("### 🎛️ 数据筛选")

    if date_cols:
        date_col = date_cols[0]
        filtered[date_col] = pd.to_datetime(filtered[date_col], errors="coerce")
        dmin, dmax = filtered[date_col].min(), filtered[date_col].max()
        if pd.notna(dmin) and pd.notna(dmax):
            chosen = st.date_input("时间范围", value=(dmin.date(), dmax.date()),
                                   min_value=dmin.date(), max_value=dmax.date())
            if isinstance(chosen, tuple) and len(chosen) == 2:
                start, end = pd.Timestamp(chosen[0]), pd.Timestamp(chosen[1])
                filtered = filtered[filtered[date_col].between(start, end)]

    for col in cat_cols[:2]:
        options = list(df[col].dropna().unique())
        if len(options) <= 1:
            continue
        picked_vals = st.multiselect(f"筛选 · {col}", options, default=options)
        if picked_vals:
            filtered = filtered[filtered[col].isin(picked_vals)]

    if num_cols:
        metric = st.selectbox("主指标", num_cols, index=0)
        lo, hi = float(df[metric].min()), float(df[metric].max())
        if lo < hi:
            span = hi - lo
            sel = st.slider(f"{metric} 范围", lo, hi, (lo, hi))
            filtered = filtered[filtered[metric].between(sel[0], sel[1])]
    else:
        metric = None

    st.markdown("---")
    st.caption(f"数据集：{dataset_name}")
    st.caption(f"原始 {len(df):,} 行 · 筛选后 {len(filtered):,} 行")

if filtered.empty:
    st.warning("当前筛选条件下没有数据，请放宽筛选范围。")
    st.stop()

# --------------------------------------------------------------------------- #
# 指标概览
# --------------------------------------------------------------------------- #
missing_rate = float(filtered.isna().mean().mean() * 100)
kpis = [
    ("记录数", f"{len(filtered):,}", f"原始 {len(df):,} 行"),
    ("字段数", f"{len(filtered.columns)}", f"数值 {len(num_cols)} · 分类 {len(cat_cols)}"),
    ("缺失率", f"{missing_rate:.1f}%", "空值占比"),
]
if metric:
    kpis.append((f"{metric} 均值", f"{filtered[metric].mean():,.2f}", f"中位数 {filtered[metric].median():,.2f}"))
    kpis.append((f"{metric} 极值", f"{filtered[metric].max():,.1f}", f"最小 {filtered[metric].min():,.1f}"))
elif cat_cols:
    kpis.append((f"{cat_cols[0]} 类别", f"{filtered[cat_cols[0]].nunique()}", "去重计数"))

cols = st.columns(len(kpis))
for col, (label, value, hint) in zip(cols, kpis):
    with col:
        st.markdown(
            f'<div class="kpi"><div class="label">{label}</div>'
            f'<div class="value">{value}</div><div class="hint">{hint}</div></div>',
            unsafe_allow_html=True,
        )

st.write("")

tab_overview, tab_explore, tab_corr, tab_table = st.tabs(["📈 趋势与概览", "🎯 探索分析", "🔥 相关性", "🧾 数据表"])
CHART_LAYOUT = dict(
    template="plotly_white",
    font=dict(family=FONT, size=13, color="#0F172A"),
    margin=dict(l=10, r=10, t=54, b=10),
    title=dict(font=dict(size=15, color="#0F172A")),
    hoverlabel=dict(bgcolor="#FFFFFF", font_size=12),
)

# --------------------------------------------------------------------------- #
# Tab 1 · 趋势与概览
# --------------------------------------------------------------------------- #
with tab_overview:
    if metric and date_cols:
        date_col = date_cols[0]
        st.markdown('<div class="section">时间趋势</div>', unsafe_allow_html=True)
        st.markdown('<p class="section-sub">按时间聚合的主指标走势，可叠加分类维度对比。</p>', unsafe_allow_html=True)
        color_arg = cat_cols[0] if cat_cols else None
        trend_src = filtered.copy()
        if color_arg:
            trend_src = trend_src.groupby([date_col, color_arg], as_index=False)[metric].mean(numeric_only=True)
        else:
            trend_src = trend_src.groupby(date_col, as_index=False)[metric].mean(numeric_only=True)
        fig = px.line(trend_src, x=date_col, y=metric, color=color_arg, markers=False,
                      color_discrete_sequence=PALETTE, title=f"{metric} 随 {date_col} 的变化")
        fig.update_traces(line=dict(width=2.2))
        fig.update_layout(height=380, legend=dict(orientation="h", y=-0.18, title=None), **CHART_LAYOUT)
        st.plotly_chart(fig, width="stretch")

    left, right = st.columns(2)

    with left:
        if metric and cat_cols:
            cat = cat_cols[0]
            st.markdown(f'<div class="section">{cat} 对比</div>', unsafe_allow_html=True)
            agg = (filtered.groupby(cat, as_index=False)[metric].mean(numeric_only=True)
                   .sort_values(metric, ascending=False).head(12))
            fig = px.bar(agg, x=cat, y=metric, color=cat, text_auto=".2f",
                         color_discrete_sequence=PALETTE, title=f"各{cat}的{metric}均值")
            fig.update_traces(textposition="outside", cliponaxis=False)
            fig.update_layout(height=360, showlegend=False, **CHART_LAYOUT)
            st.plotly_chart(fig, width="stretch")
        else:
            st.info("缺少分类或数值字段，无法绘制分类对比图。")

    with right:
        if metric:
            st.markdown(f'<div class="section">{metric} 分布</div>', unsafe_allow_html=True)
            fig = px.histogram(filtered, x=metric, nbins=32, marginal="box",
                               color_discrete_sequence=[PALETTE[0]], title=f"{metric} 的分布与离群值")
            fig.update_layout(height=360, bargap=0.04, **CHART_LAYOUT)
            st.plotly_chart(fig, width="stretch")

    if len(num_cols) >= 2:
        st.markdown('<div class="section">字段构成</div>', unsafe_allow_html=True)
        st.markdown('<p class="section-sub">按分类维度拆分的占比情况，观察结构差异。</p>', unsafe_allow_html=True)
        c1, c2 = st.columns([1, 1.6])
        with c1:
            if cat_cols:
                cat = cat_cols[0]
                counts = filtered[cat].value_counts().reset_index()
                counts.columns = [cat, "记录数"]
                fig = px.pie(counts, names=cat, values="记录数", hole=0.55,
                             color_discrete_sequence=PALETTE, title=f"{cat} 记录占比")
                fig.update_layout(height=340, **CHART_LAYOUT)
                st.plotly_chart(fig, width="stretch")
        with c2:
            top_num = num_cols[:3]
            avg = filtered[top_num].mean(numeric_only=True).reset_index()
            avg.columns = ["字段", "均值"]
            fig = px.bar(avg, x="均值", y="字段", orientation="h", text_auto=".2f",
                         color="字段", color_discrete_sequence=PALETTE, title="主要数值字段均值对比")
            fig.update_layout(height=340, showlegend=False, **CHART_LAYOUT)
            st.plotly_chart(fig, width="stretch")

# --------------------------------------------------------------------------- #
# Tab 2 · 探索分析
# --------------------------------------------------------------------------- #
with tab_explore:
    if len(num_cols) < 1:
        st.info("当前数据集没有可用于探索的数值字段。")
    else:
        st.markdown('<div class="section">双变量关系</div>', unsafe_allow_html=True)
        st.markdown('<p class="section-sub">选择横纵轴与分组维度，观察线性趋势与散点聚集情况。</p>',
                    unsafe_allow_html=True)
        c1, c2, c3 = st.columns(3)
        x_col = c1.selectbox("横轴", num_cols, index=0)
        y_default = 1 if len(num_cols) > 1 else 0
        y_col = c2.selectbox("纵轴", num_cols, index=y_default)
        color_choice = c3.selectbox("分组", ["（不分组）"] + cat_cols)

        color_arg = None if color_choice == "（不分组）" else color_choice
        fig = px.scatter(filtered, x=x_col, y=y_col, color=color_arg,
                         color_discrete_sequence=PALETTE, opacity=0.72,
                         title=f"{x_col} 与 {y_col} 的关系")
        try:
            xv = filtered[[x_col, y_col]].dropna()
            if len(xv) > 2 and xv[x_col].nunique() > 1:
                k, b = np.polyfit(xv[x_col], xv[y_col], 1)
                xs = np.linspace(xv[x_col].min(), xv[x_col].max(), 60)
                fig.add_trace(go.Scatter(x=xs, y=k * xs + b, mode="lines", name="线性拟合",
                                         line=dict(color="#0F172A", width=2, dash="dash")))
        except Exception:  # noqa: BLE001
            pass
        fig.update_layout(height=430, legend=dict(orientation="h", y=-0.16, title=None), **CHART_LAYOUT)
        st.plotly_chart(fig, width="stretch")

        st.markdown('<div class="section">分组分布</div>', unsafe_allow_html=True)
        st.markdown('<p class="section-sub">箱线图展示各组的中位数、四分位区间与异常值。</p>',
                    unsafe_allow_html=True)
        c1, c2 = st.columns(2)
        with c1:
            if cat_cols:
                cat = c1.selectbox("分组字段", cat_cols, index=0, key="box_cat")
                fig = px.box(filtered, x=cat, y=metric or num_cols[0], color=cat, points="outliers",
                             color_discrete_sequence=PALETTE,
                             title=f"各{cat}的{metric or num_cols[0]}分布")
                fig.update_layout(height=380, showlegend=False, **CHART_LAYOUT)
                st.plotly_chart(fig, width="stretch")
            else:
                st.info("缺少分类字段，无法绘制箱线图。")
        with c2:
            if cat_cols and metric:
                cat = cat_cols[0]
                agg = (filtered.groupby(cat, as_index=False)[metric].sum(numeric_only=True)
                       .sort_values(metric).tail(10))
                fig = px.bar(agg, x=metric, y=cat, orientation="h", text_auto=".3s",
                             color=metric, color_continuous_scale="Blues",
                             title=f"各{cat}的{metric}合计 Top 10")
                fig.update_layout(height=380, coloraxis_showscale=False, **CHART_LAYOUT)
                st.plotly_chart(fig, width="stretch")

# --------------------------------------------------------------------------- #
# Tab 3 · 相关性
# --------------------------------------------------------------------------- #
with tab_corr:
    if len(num_cols) < 2:
        st.info("至少需要两个数值字段才能计算相关性。")
    else:
        st.markdown('<div class="section">相关系数矩阵</div>', unsafe_allow_html=True)
        st.markdown('<p class="section-sub">基于 Pearson 相关系数，颜色越深表示线性关系越强。</p>',
                    unsafe_allow_html=True)
        used = num_cols[:8]
        corr = filtered[used].corr(numeric_only=True).round(2)
        fig = px.imshow(corr, text_auto=".2f", aspect="auto", zmin=-1, zmax=1,
                        color_continuous_scale="RdBu_r", title="数值字段相关性热力图")
        fig.update_layout(height=460, **CHART_LAYOUT)
        st.plotly_chart(fig, width="stretch")

        pairs = []
        for i, a in enumerate(corr.columns):
            for b in corr.columns[i + 1:]:
                val = corr.loc[a, b]
                if pd.notna(val):
                    pairs.append({"字段 A": a, "字段 B": b, "相关系数": val})
        if pairs:
            pair_df = pd.DataFrame(pairs).sort_values("相关系数", key=lambda s: s.abs(), ascending=False)
            c1, c2 = st.columns([1.3, 1])
            with c1:
                st.markdown('<div class="section">相关性排行</div>', unsafe_allow_html=True)
                st.dataframe(pair_df.head(8), width="stretch", hide_index=True,
                             column_config={"相关系数": st.column_config.NumberColumn(format="%.2f")})
            with c2:
                st.markdown('<div class="section">散点矩阵</div>', unsafe_allow_html=True)
                dims = used[:4]
                fig = px.scatter_matrix(filtered, dimensions=dims, opacity=0.45,
                                        color_discrete_sequence=[PALETTE[0]], title="前 4 个数值字段两两关系")
                fig.update_traces(diagonal_visible=False, marker=dict(size=4))
                fig.update_layout(height=430, **CHART_LAYOUT)
                st.plotly_chart(fig, width="stretch")

# --------------------------------------------------------------------------- #
# Tab 4 · 数据表
# --------------------------------------------------------------------------- #
with tab_table:
    st.markdown('<div class="section">筛选结果明细</div>', unsafe_allow_html=True)
    st.markdown('<p class="section-sub">可直接排序、检索，并导出为 CSV（Excel 可直接打开）。</p>',
                unsafe_allow_html=True)
    st.dataframe(filtered, width="stretch", height=460)
    csv_bytes = filtered.to_csv(index=False).encode("utf-8-sig")
    st.download_button("⬇️ 导出当前筛选结果（CSV）", data=csv_bytes,
                       file_name=f"{'cleaned' if source == '上传文件' else dataset_name}.csv",
                       mime="text/csv")

    with st.expander("🧭 字段质量报告"):
        report = pd.DataFrame({
            "字段": filtered.columns,
            "类型": [str(t) for t in filtered.dtypes],
            "非空数": [int(filtered[c].notna().sum()) for c in filtered.columns],
            "缺失率": [f"{filtered[c].isna().mean() * 100:.1f}%" for c in filtered.columns],
            "唯一值": [int(filtered[c].nunique(dropna=True)) for c in filtered.columns],
        })
        st.dataframe(report, width="stretch", hide_index=True)

st.markdown(
    '<div class="footer">数据洞察工作台 · Streamlit + Pandas + Plotly · 由 Streamlit Community Cloud 托管</div>',
    unsafe_allow_html=True,
)
