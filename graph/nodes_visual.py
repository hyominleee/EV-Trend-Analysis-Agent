# ==========================================================
# 파일명: graph/nodes_visual.py
# 목적: EVDataExplorer2025.xlsx 기반 시각화 노드
# 설명: 연도별 EV 보급량 데이터를 불러와 Matplotlib을 이용해
#       전기차 시장 성장 추세를 시각화하고, Streamlit에서 표시 가능한
#       Base64 인코딩 이미지로 반환
# ==========================================================

import pandas as pd
import matplotlib.pyplot as plt
import matplotlib.font_manager as fm
import io
import base64


# ----------------------------------------------------------
# 1. 한글 폰트 설정 (macOS 환경 기준)
# ----------------------------------------------------------
plt.rcParams["font.family"] = "AppleGothic"   # macOS 기본 폰트
plt.rcParams["axes.unicode_minus"] = False    # 마이너스(-) 기호 깨짐 방지


# ----------------------------------------------------------
# 2. 시각화 노드 실행 함수
# ----------------------------------------------------------
def run_visual_node():
    """
    EVDataExplorer2025.xlsx 기반으로 연도별 EV 보급량(value) 시각화

    1) Excel 데이터 로드
    2) 컬럼명 통일 및 연도별 집계
    3) Matplotlib 그래프 생성
    4) Streamlit에서 표시 가능한 Base64 이미지로 변환

    Returns
    -------
    str : Base64 인코딩된 PNG 이미지 문자열
    """

    # ------------------------------
    # (1) 엑셀 데이터 로드
    # ------------------------------
    excel_path = "data/global_trends/EVDataExplorer2025.xlsx"
    df = pd.read_excel(excel_path, sheet_name=0)

    # ------------------------------
    # (2) 컬럼명 표준화
    # ------------------------------
    df.columns = [col.strip().lower() for col in df.columns]

    # ------------------------------
    # (3) 연도별 EV 보급량 합계 계산
    # ------------------------------
    if "year" not in df.columns or "value" not in df.columns:
        raise KeyError("Excel 파일에 'year' 또는 'value' 컬럼이 없습니다.")

    sales_by_year = df.groupby("year")["value"].sum().reset_index()

    # ------------------------------
    # (4) 그래프 생성
    # ------------------------------
    fig, ax = plt.subplots(figsize=(6, 3))
    ax.plot(
        sales_by_year["year"],
        sales_by_year["value"],
        marker="o",
        linewidth=2,
        color="#1f77b4"
    )

    # ------------------------------
    # (5) 그래프 제목 및 라벨
    # ------------------------------
    ax.set_title("글로벌 EV 보급량 추세", fontsize=13, pad=10)
    ax.set_xlabel("연도", fontsize=11)
    ax.set_ylabel("보급량 (단위: 대)", fontsize=11)
    ax.grid(True, linestyle="--", alpha=0.5)

    # ------------------------------
    # (6) Base64 변환 (Streamlit 표시용)
    # ------------------------------
    buf = io.BytesIO()
    fig.savefig(buf, format="png", bbox_inches="tight")
    plt.close(fig)
    buf.seek(0)
    img_base64 = base64.b64encode(buf.read()).decode("utf-8")

    return img_base64
