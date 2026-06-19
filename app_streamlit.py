# ==========================================================
# 파일명: app_streamlit.py
# 목적: EV Trend Agent의 Streamlit 기반 사용자 인터페이스(UI)
# 설명: 사용자가 분석 주제를 입력하면, LangGraph 기반 보고서를 생성하고
#       Markdown 파일로 저장하거나 브라우저에서 바로 미리보기 가능
# ==========================================================

import streamlit as st
from report_export import generate_report, save_as_markdown


# ----------------------------------------------------------
# 1. 기본 페이지 설정
# ----------------------------------------------------------
st.set_page_config(
    page_title="EV Trend Agent",
    page_icon="🔋",
    layout="centered"
)

st.title("📊 EV Trend Agent")
st.caption("AI 기반 전기차 트렌드 분석 리포트 생성기")


# ----------------------------------------------------------
# 2. 입력 영역 (사용자 분석 주제 입력)
# ----------------------------------------------------------
st.subheader("🔍 분석 주제 입력")

query = st.text_input(
    label="분석 주제",
    value="2025년 글로벌 전기차 시장 트렌드 분석",  # 기본 예시
    placeholder="예: 전기차 산업별 시장 동향 분석"
)

save_markdown = st.checkbox("📄 Markdown 파일로 저장", value=True)


# ----------------------------------------------------------
# 3. 보고서 생성 트리거 (버튼 클릭 시 실행)
# ----------------------------------------------------------
if st.button("리포트 생성"):
    # (1) 입력값 검증
    if not query.strip():
        st.warning("분석 주제를 입력해주세요.")
    else:
        with st.spinner("리포트 생성 중... 잠시만 기다려주세요."):
            try:
                # (2) 보고서 생성 (LangGraph 워크플로우 실행)
                report_text = generate_report(query)

                # (3) UI 표시
                st.success("✅ 리포트 생성 완료!")
                st.markdown("### 🧾 리포트 미리보기")
                st.markdown(report_text)

                # (4) Markdown 저장 옵션
                if save_markdown:
                    md_path = save_as_markdown(report_text)
                    st.download_button(
                        label="⬇️ Markdown 다운로드",
                        data=open(md_path, "r", encoding="utf-8").read(),
                        file_name=md_path.split("/")[-1],
                        mime="text/markdown"
                    )

            # (5) 예외 처리
            except Exception as e:
                st.error(f"❌ 오류 발생: {e}")
