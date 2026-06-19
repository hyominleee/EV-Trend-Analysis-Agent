# ==========================================================
# 파일명: graph/nodes_tech.py
# 목적: 전기차 기술 발전 현황 섹션 노드
# 설명: FAISS 벡터스토어 기반 기술 리포트 분석 + Tavily 웹 검색 결과를 결합하여
#       배터리, 충전, 소재 기술 트렌드를 자동 요약하는 RAG 노드
# ==========================================================

from langchain_community.vectorstores import FAISS
from langchain_openai import OpenAIEmbeddings
from tools.web_search import search_web


# ==========================================================
# 1. 기술 발전 현황 노드 실행 함수
# ==========================================================
def run_tech_node(query: str) -> str:
    """
    기술 발전 현황 섹션을 생성한다.

    1) FAISS 벡터스토어 로드
    2) 기술 관련 문서 기반 RAG 검색
    3) Tavily 웹 검색 수행
    4) Markdown 형태의 보고서 구성

    Parameters
    ----------
    query : str
        분석 주제 또는 검색 키워드
        (예: "전기차 배터리 기술 트렌드 2025")

    Returns
    -------
    str
        기술 발전 현황 섹션 (Markdown 형식)
    """

    # ------------------------------
    # (1) 벡터스토어 로드
    # ------------------------------
    embeddings = OpenAIEmbeddings(model="text-embedding-3-small")
    db = FAISS.load_local(
        "retriever/faiss_index_tech",
        embeddings,
        allow_dangerous_deserialization=True
    )

    # ------------------------------
    # (2) RAG 기반 유사 문서 검색
    # ------------------------------
    rag_docs = db.similarity_search(query, k=3)
    rag_text = "\n".join([doc.page_content for doc in rag_docs])

    # ------------------------------
    # (3) 웹 검색 (Tavily API)
    # ------------------------------
    web_result = search_web(query + " EV battery charging material tech 2025")

    # ------------------------------
    # (4) Markdown 보고서 구성
    # ------------------------------
    report_text = f"""
### 기술 발전 현황
{rag_text}

#### 최신 기술 트렌드 및 배터리 소재 동향
{web_result}
    """

    # ------------------------------
    # (5) 결과 반환
    # ------------------------------
    return report_text.strip()
