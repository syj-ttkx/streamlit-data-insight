"""使用 Streamlit 官方 AppTest 冒烟测试：跑通三个内置数据集。"""

from streamlit.testing.v1 import AppTest

DATASETS = [
    "城市空气质量（2024 逐日）",
    "电商销售（月度 × 品类 × 渠道）",
    "学生学习行为（320 人）",
]

fails = 0
for name in DATASETS:
    at = AppTest.from_file("app.py", default_timeout=90).run()
    at.sidebar.selectbox[0].select(name).run()
    if at.exception:
        fails += 1
        print(f"[FAIL] {name}: {[e.message for e in at.exception]}")
    else:
        print(f"[OK] {name} | tabs={len(at.tabs)} charts={len(at.get('plotly_chart'))}")

print("FAILED" if fails else "ALL PASSED")
