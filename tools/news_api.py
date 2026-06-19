# ==========================================================
# 파일명: tools/news_api.py
# 목적: NewsAPI를 통해 브랜드 관련 최신 뉴스 데이터를 수집
# 설명: 지정된 브랜드명을 기준으로 뉴스 기사 검색 및 요약 데이터 반환
# ==========================================================

import os
from dotenv import load_dotenv
from newsapi import NewsApiClient

# ==========================================================
# 1. 환경 변수 로드
# ==========================================================
load_dotenv()


# ==========================================================
# 2. 브랜드 뉴스 조회 함수
# ==========================================================
def get_brand_news(brand_name: str, page_size: int = 5, language: str = "en"):
    """
    지정된 브랜드명(brand_name)에 대한 최신 뉴스 기사를 NewsAPI로부터 가져온다.

    Parameters
    ----------
    brand_name : str
        검색할 브랜드명 (예: 'Tesla', 'Hyundai', 'BYD')
    page_size : int, optional
        한 번에 가져올 기사 수 (기본값: 5)
    language : str, optional
        기사 언어 (기본값: 'en')

    Returns
    -------
    list[dict]
        각 뉴스 기사의 주요 정보(title, source, url, description 등)를 담은 리스트
        예외 발생 시 빈 리스트 반환
    """

    # ------------------------------
    # (1) API 키 및 클라이언트 초기화
    # ------------------------------
    api_key = os.getenv("NEWS_API_KEY")
    if not api_key:
        print("[Warning] NEWS_API_KEY 환경 변수가 설정되지 않았습니다.")
        return []

    newsapi = NewsApiClient(api_key=api_key)

    # ------------------------------
    # (2) 검색어 전처리 (연도 제거)
    # ------------------------------
    # NewsAPI 내부 파서가 '2025' 같은 숫자에 민감할 수 있어 제거 처리
    clean_query = brand_name
    for y in ["2025", "2024", "2023"]:
        clean_query = clean_query.replace(y, "")
    clean_query = clean_query.strip()

    # ------------------------------
    # (3) API 호출 및 예외 처리
    # ------------------------------
    try:
        response = newsapi.get_everything(
            q=clean_query,
            language=language,
            sort_by="publishedAt",
            page_size=page_size
        )
        articles = response.get("articles", [])

    except Exception as e:
        print(f"[Error] NewsAPI 요청 실패: {e}")
        return []

    # ------------------------------
    # (4) 결과 파싱
    # ------------------------------
    results = []
    for article in articles:
        results.append({
            "title": article.get("title", ""),
            "source": article.get("source", {}).get("name", ""),
            "url": article.get("url", ""),
            "publishedAt": article.get("publishedAt", ""),
            "description": article.get("description", ""),
            "content": article.get("content", "")
        })

    # ------------------------------
    # (5) 반환
    # ------------------------------
    print(f"[Info] NewsAPI 결과 반환: {len(results)}건 (query='{clean_query}')")
    return results
