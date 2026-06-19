# ==========================================================
# 파일명: graph/workflow.py
# 목적: EV-Trend-Agent LangGraph 기반 전체 워크플로우
# 설명: RAG(FAISS) + LLM 요약 + 웹/뉴스 검색 + 시각화 노드를 결합하여
#       전기차 시장 트렌드 리포트를 자동 생성하는 메인 파이프라인
# ==========================================================

from langgraph.graph import StateGraph, END
from langchain_openai import ChatOpenAI
from retriever.loaders import get_vectorstore
from tools.web_search import get_tavily_tool
from tools.news_api import get_brand_news
from graph.nodes_visual import run_visual_node
import os, json


# ----------------------------------------------------------
# 1. LLM 초기화 (영문 요약 + 한글 번역용)
# ----------------------------------------------------------
llm_en = ChatOpenAI(model="gpt-4o-mini", temperature=0.3)  # English summarization
llm_ko = ChatOpenAI(model="gpt-4o-mini", temperature=0.5)  # Korean translation/refinement


# ----------------------------------------------------------
# 2. 글로벌 시장 개요 노드
# ----------------------------------------------------------
def run_global_node(query: str):
    """
    글로벌 EV 시장 개요 요약 섹션 생성
    """
    vs = get_vectorstore("global")
    docs = vs.similarity_search(query, k=3)
    text = "\n\n".join([d.page_content for d in docs])

    # (1) 영어 요약
    prompt = f"""
    Summarize the following report excerpts into a concise English executive summary (max 400 words).
    Focus on global EV sales, policy trends, and future outlook.

    {text}
    """
    summary_en = llm_en.invoke(prompt).content

    # (2) 한국어 번역
    translate_prompt = f"""
    다음 영어 요약문을 자연스러운 한국어로 번역하고, 본문 내용만 간결히 정리해줘.
    영어 문장은 포함하지 말고, 표나 수치를 포함해도 좋지만 깔끔하게 정리해줘.

    영어 원문:
    {summary_en}
    """
    summary_ko = llm_ko.invoke(translate_prompt).content
    return summary_ko.strip()


# ----------------------------------------------------------
# 3. 주요 브랜드 트렌드 노드 (웹 + 뉴스 + 캐시)
# ----------------------------------------------------------
def run_brand_node(query: str):
    """
    주요 EV 브랜드 트렌드 분석 섹션 생성
    NewsAPI + Tavily 웹검색 결과를 캐싱하여 재사용
    """
    cache_path = "./data/brand_trends/brand_news_cache.json"

    # (1) 캐시 우선 로드
    news_result, web_result = [], []
    if os.path.exists(cache_path):
        with open(cache_path, "r", encoding="utf-8") as f:
            cache_data = json.load(f)
            if cache_data.get("query") == query:
                print("♻️ 캐시 재사용 중: brand_news_cache.json")
                news_result = cache_data.get("news_result", [])
                web_result = cache_data.get("web_result", [])

    # (2) 캐시 미존재 시 재수집
    if not news_result:
        from graph.nodes_brand import run_brand_node as run_brand_cache
        print("🆕 캐시가 없어 brand 노드 재실행 중...")
        run_brand_cache(query)
        if os.path.exists(cache_path):
            with open(cache_path, "r", encoding="utf-8") as f:
                cache_data = json.load(f)
                news_result = cache_data.get("news_result", [])
                web_result = cache_data.get("web_result", [])

    # (3) 뉴스 본문 정리
    news_text = "\n\n".join([
        f"{n.get('title', '')}\n{n.get('description', '') or n.get('content', '')}"
        for n in news_result[:5]
    ]) if news_result else "⚠️ 관련 뉴스 데이터를 찾을 수 없습니다."

    # (4) 영어 요약
    prompt = f"""
    Summarize the following EV brand news articles into a concise analysis (max 300 words).
    Focus on key brand strategies (Tesla, BYD, Hyundai, Rivian) and positioning.

    {news_text}
    """
    summary_en = llm_en.invoke(prompt).content

    # (5) 한글 번역
    translate_prompt = f"""
    다음 영어 요약문을 자연스러운 한국어로 번역하고, 브랜드별 전략 비교 중심으로 정리해줘.

    영어 원문:
    {summary_en}
    """
    summary_ko = llm_ko.invoke(translate_prompt).content
    return summary_ko.strip()


# ----------------------------------------------------------
# 4. 기술 발전 현황 노드
# ----------------------------------------------------------
def run_tech_node(query: str):
    """
    EV 기술 발전 섹션 생성 (배터리·충전 기술 중심)
    """
    vs = get_vectorstore("tech")
    docs = vs.similarity_search(query, k=3)
    text = "\n\n".join([d.page_content for d in docs])

    prompt = f"""
    Summarize the following English technical reports (max 400 words).
    Focus on battery density, LFP vs NCM, charging infrastructure, and innovation trends.

    {text}
    """
    summary_en = llm_en.invoke(prompt).content

    translate_prompt = f"""
    다음 영어 요약문을 자연스러운 한국어로 번역하고, 배터리·충전·혁신 기술 중심으로 요약해줘.

    영어 원문:
    {summary_en}
    """
    summary_ko = llm_ko.invoke(translate_prompt).content
    return summary_ko.strip()


# ----------------------------------------------------------
# 5. 한국 시장 분석 노드
# ----------------------------------------------------------
def run_korea_node(query: str):
    """
    한국 EV 시장 분석 섹션 생성
    """
    vs = get_vectorstore("korea")
    docs = vs.similarity_search(query, k=3)
    text = "\n\n".join([d.page_content for d in docs])

    prompt = f"""
    Summarize the following English research papers about Korea's EV market (max 300 words).
    Include policy incentives, charging infrastructure, and market adoption.

    {text}
    """
    summary_en = llm_en.invoke(prompt).content

    translate_prompt = f"""
    다음 영어 요약문을 자연스러운 한국어로 번역하고, 정책·인프라·시장 요인을 중심으로 정리해줘.

    영어 원문:
    {summary_en}
    """
    summary_ko = llm_ko.invoke(translate_prompt).content
    return summary_ko.strip()


# ----------------------------------------------------------
# 6. 향후 전망 노드
# ----------------------------------------------------------
def run_outlook_node(query: str):
    """
    EV 산업의 미래 전망 섹션 생성
    """
    vs = get_vectorstore("outlook")
    docs = vs.similarity_search(query, k=3)
    text = "\n\n".join([d.page_content for d in docs])

    prompt = f"""
    Summarize the following EV outlook reports (max 400 words).
    Focus on future market growth, investment risk, and ESG trends.

    {text}
    """
    summary_en = llm_en.invoke(prompt).content

    translate_prompt = f"""
    다음 영어 요약문을 자연스러운 한국어로 번역하고, 성장률·투자 리스크·ESG 중심으로 요약해줘.

    영어 원문:
    {summary_en}
    """
    summary_ko = llm_ko.invoke(translate_prompt).content
    return summary_ko.strip()


# ----------------------------------------------------------
# 7. 전체 워크플로우 실행 (통합 보고서 생성)
# ----------------------------------------------------------
def run_ev_trend_workflow(query: str):
    """
    LangGraph 기반 EV 트렌드 전체 리포트 생성

    - 각 RAG 노드 실행 (Global → Brand → Tech → Korea → Outlook)
    - 시각화 노드 실행
    - Markdown 형식으로 리포트 통합
    """
    sections = [
        "## 1. 글로벌 시장 개요\n" + run_global_node(query),
        "## 2. 주요 브랜드 트렌드\n" + run_brand_node(query),
        "## 3. 기술 발전 현황\n" + run_tech_node(query),
        "## 4. 한국 시장 분석\n" + run_korea_node(query),
        "## 5. 향후 전망\n" + run_outlook_node(query)
    ]

    # (6) 시각화 결과 추가
    img_base64 = run_visual_node()
    sections.append("## 6. 데이터 시각화 결과\n![EV Trend Chart](data:image/png;base64," + img_base64 + ")")

    return "\n\n".join(sections)
