# ==========================================================
# 파일명: graph/nodes_brand.py
# 목적: 주요 EV 브랜드 트렌드 섹션 노드
# 설명: Tavily 웹 검색과 NewsAPI 결과를 통합 수집하고, 
#       캐시(JSON)로 저장하여 보고서 생성 시 재활용 가능하도록 함
# ==========================================================

import os
import json
from tools.web_search import search_web
from tools.news_api import get_brand_news


# ==========================================================
# 1. 브랜드 트렌드 노드 실행 함수
# ==========================================================
def run_brand_node(query: str):
    """
    주요 브랜드 트렌드 섹션을 생성한다.

    1) Tavily 기반 웹 검색 수행
    2) NewsAPI를 통한 뉴스 기사 수집
    3) 결과를 캐시(JSON)로 저장
    4) Streamlit 보고서용 Markdown 텍스트 반환

    Parameters
    ----------
    query : str
        분석 주제 또는 브랜드 관련 키워드
        (예: "Tesla EV market trend 2025")

    Returns
    -------
    str
        보고서(Markdown) 형식의 텍스트
    """

    # ------------------------------
    # (1) 웹 검색 및 뉴스 수집
    # ------------------------------
    web_result = search_web(query + " electric vehicle brand strategy 2025")
    news_result = get_brand_news(query + " EV brand trend 2025")

    # ------------------------------
    # (2) 캐시 파일 저장 경로 설정
    # ------------------------------
    cache_path = "./data/brand_trends/brand_news_cache.json"
    os.makedirs(os.path.dirname(cache_path), exist_ok=True)

    cache_data = {
        "query": query,
        "web_result": web_result,
        "news_result": news_result,
    }

    # ------------------------------
    # (3) 결과 JSON 캐시 저장
    # ------------------------------
    try:
        with open(cache_path, "w", encoding="utf-8") as f:
            json.dump(cache_data, f, ensure_ascii=False, indent=2)
        print(f"[Info] 브랜드 뉴스 캐시 저장 완료: {cache_path}")
    except Exception as e:
        print(f"[Warning] 캐시 저장 중 오류 발생: {e}")

    # ------------------------------
    # (4) Markdown 보고서용 텍스트 구성
    # ------------------------------
    if news_result:
        news_text = "\n\n".join([
            f"- {n.get('title', '')} ({n.get('url', '')})"
            for n in news_result
        ])
    else:
        news_text = "관련 뉴스 데이터를 찾을 수 없습니다."

    report_text = f"""
### 주요 브랜드 트렌드

#### 웹 및 뉴스 기반 주요 인사이트
{news_text}
    """

    # ------------------------------
    # (5) 결과 반환
    # ------------------------------
    return report_text.strip()
