# ==========================================================
# 파일명: graph/nodes_global.py
# 목적: 글로벌 전기차 시장 개요 섹션 노드
# 설명: FAISS 벡터스토어 기반 RAG 검색 결과와 Tavily 웹 검색 결과를 통합하여
#       글로벌 EV 시장 현황 및 트렌드 요약 보고서를 생성한다.
# ==========================================================

from langchain_community.vectorstores import FAISS
from langchain_openai import OpenAIEmbeddings
from tools.web_search import search_web


# ==========================================================
# 1. 글로벌 시장 개요 노드 실행 함수
# ==========================================================
def run_global_node(query: str) -> str:
    """
    글로벌 EV 시장 개요 섹션을 생성한다.

    1) FAISS 벡터스토어 로드 및 임베딩 초기화
    2) 쿼리 기반 유사 문서 검색 (RAG)
    3) Tavily 웹 검색 결과 수집
    4) Markdown 보고서 형태로 결과 반환

    Parameters
    ----------
    query : str
        분석 주제 또는 검색 키워드
        (예: "2025년 글로벌 전기차 시장 트렌드 분석")

    Returns
    -------
    str
        RAG 및 웹 검색 기반 요약 텍스트 (Markdown 형식)
    """

    # ------------------------------
    # (1) 벡터스토어 로드
    # ------------------------------
    embeddings = OpenAIEmbeddings(model="text-embedding-3-small")
    db = FAISS.load_local(
        "retriever/faiss_index_global",
        embeddings,
        allow_dangerous_deserialization=True
    )

    # ------------------------------
    # (2) RAG 기반 유사 문서 검색
    # ------------------------------
    rag_docs = db.similarity_search(query, k=3)
    rag_text = "\n".join([doc.page_content for doc in rag_docs])

    # ------------------------------
    # (3) 웹 검색 (Tavily)
    # ------------------------------
    web_result = search_web(query + " global EV market 2025")

    # ------------------------------
    # (4) Markdown 보고서 구성
    # ------------------------------
    report_text = f"""
### 글로벌 시장 개요
{rag_text}

#### 최신 글로벌 EV 시장 뉴스 및 웹 요약
{web_result}
    """

    # ------------------------------
    # (5) 결과 반환
    # ------------------------------
    return report_text.strip()
