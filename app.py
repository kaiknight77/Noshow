import os
import matplotlib.font_manager as fm
import matplotlib.pyplot as plt
import pandas as pd
import seaborn as sns
import streamlit as st

st.set_page_config(page_title="호텔 예약 취소 분석", layout="wide")


# 나눔고딕 폰트 자동 다운로드 및 설정 함수
@st.cache_resource
def set_korean_font():
  font_path = "NanumGothic.ttf"
  if not os.path.exists(font_path):
    import urllib.request

    url = (
        "https://github.com/google/fonts/raw/main/ofl/nanumgothic/NanumGothic-Regular.ttf"
    )
    urllib.request.urlretrieve(url, font_path)

  fm.fontManager.addfont(font_path)
  font_name = fm.FontProperties(fname=font_path).get_name()
  plt.rc("font", family=font_name)
  plt.rcParams["axes.unicode_minus"] = False


set_korean_font()


@st.cache_data
def load_data():
  df = pd.read_csv("Hotel Reservations.csv")
  df_clean = df[(df["no_of_adults"] > 0) & (df["avg_price_per_room"] > 0)].copy()
  df_clean["canceled"] = (df_clean["booking_status"] == "Canceled").astype(int)
  return df, df_clean


df_raw, df = load_data()

st.title("🏨 호텔 예약 취소 데이터 분석 (EDA)")
st.write(
    f"전체 데이터: {len(df_raw):,}건 → 정제 후 데이터: {len(df):,}건 (취소율:"
    f" {df['canceled'].mean()*100:.1f}%)"
)

# 사이드바 필터
st.sidebar.header("필터")
selected_segments = st.sidebar.multiselect(
    "예약 채널 (market_segment_type)",
    options=sorted(df["market_segment_type"].unique()),
    default=sorted(df["market_segment_type"].unique()),
)
filtered_df = df[df["market_segment_type"].isin(selected_segments)]

st.divider()

# 시각화 1: 예약 채널별 취소율
st.subheader("시각화 1. 예약 채널(market_segment_type)별 취소율")
seg_summary = (
    filtered_df.groupby("market_segment_type")["canceled"]
    .agg(count="count", cancel_rate=lambda s: s.mean() * 100)
    .sort_values("cancel_rate", ascending=False)
)

fig1, ax1 = plt.subplots(figsize=(8, 4))
sns.barplot(
    x=seg_summary.index,
    y=seg_summary["cancel_rate"],
    ax=ax1,
    palette="Blues_r",
)
ax1.set_title("예약 채널별 취소율 (%)")
ax1.set_xlabel("예약 채널")
ax1.set_ylabel("취소율 (%)")
for i, v in enumerate(seg_summary["cancel_rate"]):
  ax1.text(i, v + 1, f"{v:.1f}%", ha="center", fontsize=9)
st.pyplot(fig1)

# 시각화 2: 리드 타임 구간별 취소율
st.subheader("시각화 2. 리드 타임(lead_time) 구간별 취소율")
lead_bins = [-1, 14, 60, 180, 500]
lead_labels = ["0~14일", "15~60일", "61~180일", "181일 이상"]
filtered_df = filtered_df.copy()
filtered_df["lead_time_group"] = pd.cut(
    filtered_df["lead_time"], bins=lead_bins, labels=lead_labels
)

lead_summary = filtered_df.groupby("lead_time_group", observed=False)[
    "canceled"
].agg(count="count", cancel_rate=lambda s: s.mean() * 100)

fig2, ax2 = plt.subplots(figsize=(8, 4))
sns.barplot(
    x=lead_summary.index.astype(str),
    y=lead_summary["cancel_rate"],
    ax=ax2,
    palette="Oranges",
)
ax2.set_title("리드 타임 구간별 취소율 (%)")
ax2.set_xlabel("체크인까지 남은 일수 (lead_time)")
ax2.set_ylabel("취소율 (%)")
for i, v in enumerate(lead_summary["cancel_rate"]):
  ax2.text(i, v + 1, f"{v:.1f}%", ha="center", fontsize=9)
st.pyplot(fig2)

# 시각화 3: 특별 요청 횟수별 취소율
st.subheader("시각화 3. 특별 요청 횟수(no_of_special_requests)별 취소율")
req_summary = filtered_df.groupby("no_of_special_requests")["canceled"].agg(
    count="count", cancel_rate=lambda s: s.mean() * 100
)

fig3, ax3 = plt.subplots(figsize=(8, 4))
sns.lineplot(
    x=req_summary.index,
    y=req_summary["cancel_rate"],
    marker="o",
    ax=ax3,
    color="crimson",
)
ax3.set_title("특별 요청 횟수별 취소율 (%)")
ax3.set_xlabel("특별 요청 횟수 (no_of_special_requests)")
ax3.set_ylabel("취소율 (%)")
ax3.set_xticks(req_summary.index)
for x_val, y_val in zip(req_summary.index, req_summary["cancel_rate"]):
  ax3.text(x_val, y_val + 1.5, f"{y_val:.1f}%", ha="center", fontsize=9)
st.pyplot(fig3)
