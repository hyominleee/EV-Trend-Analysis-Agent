# ==========================================================
# 파일명: report_export.py
# 목적: EV-Trend-Agent 결과 보고서를 Markdown 및 PDF 형식으로 자동 저장
# 설명: LangGraph 워크플로우에서 생성된 EV 트렌드 리포트를
#       Markdown(.md) 파일 및 PDF(.pdf) 파일로 변환 및 저장
# ==========================================================

import os
import re
from datetime import datetime
from markdown2 import markdown
from fpdf import FPDF
from dotenv import load_dotenv
from graph.workflow import run_ev_trend_workflow


# ----------------------------------------------------------
# 0. 필수 모듈 자동 설치
# ----------------------------------------------------------
try:
    from markdown2 import markdown
    from fpdf import FPDF
except ImportError:
    os.system("pip install markdown2 fpdf -q")
    from markdown2 import markdown
    from fpdf import FPDF


# ----------------------------------------------------------
# 1. 보고서 생성 (LangGraph 워크플로우 실행)
# ----------------------------------------------------------
def generate_report(query: str) -> str:
    """
    LangGraph 워크플로우를 실행하여 EV 트렌드 보고서를 생성한다.

    Parameters
    ----------
    query : str
        분석 주제 또는 사용자 입력 (예: "2025년 글로벌 전기차 시장 트렌드 분석")

    Returns
    -------
    str
        완성된 보고서 텍스트 (Markdown 형식)
    """
    print(f"📊 Generating EV Trend Report for: {query}")
    report_text = run_ev_trend_workflow(query)
    final_text = report_text.replace("<br>", "\n").strip()
    return final_text


# ----------------------------------------------------------
# 2. Markdown 파일로 저장
# ----------------------------------------------------------
def save_as_markdown(report_text: str, output_dir: str = "./reports") -> str:
    """
    생성된 보고서를 Markdown 파일로 저장한다.

    Parameters
    ----------
    report_text : str
        생성된 보고서 텍스트 (Markdown 포맷)
    output_dir : str
        저장 경로 (기본값: ./reports)

    Returns
    -------
    str
        저장된 Markdown 파일의 전체 경로
    """
    os.makedirs(output_dir, exist_ok=True)

    # (1) 파일명 자동 생성
    filename = f"EV_Trend_Report_{datetime.now().strftime('%Y%m%d_%H%M')}.md"
    filepath = os.path.join(output_dir, filename)

    # (2) 문서 상단 메타 정보 추가
    title_block = (
        f"# EV 트렌드 리포트\n\n"
        f"_자동 생성일: {datetime.now().strftime('%Y-%m-%d %H:%M')}_\n\n"
    )
    final_text = title_block + report_text.strip()

    # (3) 저장
    with open(filepath, "w", encoding="utf-8") as f:
        f.write(final_text)

    print(f"✅ Markdown saved: {filepath}")
    return filepath


# ----------------------------------------------------------
# 3. PDF 파일로 변환 저장 (Markdown → PDF)
# ----------------------------------------------------------
def save_as_pdf(markdown_path: str) -> None:
    """
    Markdown 파일을 PDF로 변환 및 저장한다.
    NanumGothic 폰트가 있을 경우 한글 지원 폰트를 적용한다.

    Parameters
    ----------
    markdown_path : str
        변환할 Markdown 파일 경로
    """
    # (1) Markdown 파일 로드
    with open(markdown_path, "r", encoding="utf-8") as f:
        md_text = f.read()

    # (2) Markdown → HTML → Plain Text 변환
    html = markdown(md_text)
    plain_text = (
        html.replace("<h1>", "\n# ").replace("</h1>", "\n")
        .replace("<h2>", "\n## ").replace("</h2>", "\n")
        .replace("<h3>", "\n### ").replace("</h3>", "\n")
        .replace("<li>", "- ").replace("</li>", "\n")
        .replace("<br>", "\n").replace("<p>", "").replace("</p>", "\n")
    )

    # (3) 이모지 및 비표준 문자 제거
    plain_text = re.sub(
        r"[^\x00-\x7F가-힣ㄱ-ㅎㅏ-ㅣ0-9\s\.,:;!?()\[\]\-_%#@·“”‘’\"\'\n]",
        "",
        plain_text
    )

    # (4) PDF 생성
    pdf_name = markdown_path.replace(".md", ".pdf")
    pdf = FPDF()
    pdf.add_page()
    pdf.set_auto_page_break(auto=True, margin=15)

    # (5) 한글 폰트 적용 (NanumGothic)
    font_path = "./fonts/NanumGothic.ttf"
    if os.path.exists(font_path):
        pdf.add_font("NanumGothic", "", font_path, uni=True)
        pdf.set_font("NanumGothic", size=12)
    else:
        pdf.set_font("Helvetica", size=12)

    # (6) 본문 출력
    for line in plain_text.split("\n"):
        pdf.multi_cell(0, 8, line)

    # (7) 저장
    pdf.output(pdf_name, "F")
    print(f"📄 PDF saved: {pdf_name}")


# ----------------------------------------------------------
# 4. 메인 실행 (단독 실행 시)
# ----------------------------------------------------------
if __name__ == "__main__":
    load_dotenv()
    query = "2025년 글로벌 전기차 시장 트렌드 분석"

    # 전체 보고서 생성 및 저장
    report_text = generate_report(query)
    md_path = save_as_markdown(report_text)
    save_as_pdf(md_path)

    print("\n🎉 Report generation complete!")
