# ==========================================================
# 파일명: tools/web_search.py
# 목적: Tavily API를 이용해 웹 검색을 수행하고 RAG 노드에서 활용할 검색 결과를 반환
# 설명: LangChain의 TavilySearchResults 도구를 래핑하여 
#       간단한 검색 함수(get_tavily_tool, search_web) 형태로 제공
# ==========================================================

import warnings

# ----------------------------------------------------------
# 1. TavilySearch 모듈 Import (버전별 호환 처리)
# ----------------------------------------------------------
try:
    # LangChain 0.3.25 이후 권장 경로
    from langchain_tavily import TavilySearch
    TAVILY_AVAILABLE = True
except ImportError:
    # 구버전 호환: langchain_community 경로 사용
    from langchain_community.tools.tavily_search import TavilySearchResults
    TavilySearch = TavilySearchResults
    TAVILY_AVAILABLE = False
    warnings.warn(
        "Using deprecated TavilySearchResults from langchain_community.\n"
        "Install the updated package with: pip install -U langchain-tavily",
        DeprecationWarning
    )


# ==========================================================
# 2. Tavily 검색 도구 생성 함수
# ==========================================================
def get_tavily_tool(max_results: int = 5):
    """
    Tavily 검색 인스턴스를 생성한다.
    LangGraph 또는 LangChain 노드 내부에서 직접 호출 가능.

    Parameters
    ----------
    max_results : int, optional
        검색 결과 최대 개수 (기본값: 5)

    Returns
    -------
    TavilySearch | TavilySearchResults
        Tavily 검색 객체 (버전 호환 보장)
    """
    return TavilySearch(max_results=max_results)


# ==========================================================
# 3. 간단한 웹 검색 함수
# ==========================================================
def search_web(query: str, max_results: int = 5):
    """
    지정된 쿼리(query)에 대해 Tavily 웹 검색을 수행한다.
    LangGraph 내에서 보조 데이터 검색 또는 RAG 컨텍스트로 활용된다.

    Parameters
    ----------
    query : str
        검색어 (예: "Tesla EV strategy 2025")
    max_results : int, optional
        검색 결과 개수 (기본값: 5)

    Returns
    -------
    list | str
        검색 결과 객체 (TavilySearch.run() 결과)
    """
    tavily = TavilySearch(max_results=max_results)

    try:
        results = tavily.run(query)
        print(f"[Info] Tavily 검색 완료: '{query}' ({len(results)}건)")
        return results
    except Exception as e:
        print(f"[Error] Tavily 검색 중 오류 발생: {e}")
        return []
