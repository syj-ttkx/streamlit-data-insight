# 📊 数据洞察工作台

一个开箱即用的 Streamlit 交互式数据分析应用：选一份内置示例或上传自己的 CSV / Excel，自动识别字段类型，完成筛选、指标概览、趋势与分布分析、相关性探索，并一键导出结果。

## 功能

- **两种数据来源**：3 份内置示例（城市空气质量逐日数据、电商销售、学生学习行为）+ 本地 CSV / Excel 上传
- **自动化字段识别**：自动区分日期、数值、分类字段，生成对应控件
- **交互式筛选**：时间范围、分类多选、数值区间，实时联动全部图表
- **趋势与概览**：多序列时间趋势、分类对比、分布直方图、结构占比、字段均值对比
- **探索分析**：双变量散点 + 线性拟合、分组箱线图、Top N 排序条形图
- **相关性**：Pearson 热力图、相关性排行、散点矩阵
- **结果交付**：明细表浏览、字段质量报告、CSV 一键导出

## 本地运行

```bash
pip install -r requirements.txt
streamlit run app.py
```

默认地址：http://localhost:8501

## 一键部署

1. 把仓库推到 GitHub（需包含 `app.py` 与 `requirements.txt`）
2. 打开 [share.streamlit.io](https://share.streamlit.io)，用 GitHub 账号登录并授权
3. New app → 选择本仓库与 `main` 分支、主文件 `app.py` → Deploy

## 技术栈

Streamlit · Pandas · NumPy · Plotly

## 目录结构

```
.
├── app.py                  # 应用主文件（单文件即可运行）
├── requirements.txt        # 依赖清单
├── .streamlit/config.toml  # 主题与服务器配置
└── README.md
```
