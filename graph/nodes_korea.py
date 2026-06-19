# ==========================================================
# 파일명: graph/nodes_korea.py
# 목적: 한국 전기차 시장 분석 섹션 노드
# 설명: 한국어 PDF 리포트 기반 FAISS 벡터스토어(RAG) + Tavily 웹 검색 결과를 결합하여
#       정부 정책, 충전 인프라, 시장 성장 동향을 요약하는 노드
# ==========================================================

from langchain_community.vectorstores import FAISS
from langchain_openai import OpenAIEmbeddings
from tools.web_search import search_web


# ==========================================================
# 1. 한국 시장 분석 노드 실행 함수
# ==========================================================
def run_korea_node(query: str) -> str:
    """
    한국 EV 시장 분석 섹션을 생성한다.

    1) 한국어 PDF 기반 FAISS 벡터스토어 로드
    2) 쿼리 기반 유사 문서 검색 (RAG)
    3) Tavily 웹 검색 결과 결합
    4) Markdown 형식으로 결과 반환

    Parameters
    ----------
    query : str
        분석 주제 또는 검색 키워드
        (예: "한국 전기차 시장 정책 및 충전 인프라 2025")

    Returns
    -------
    str
        한국 시장 분석 섹션 (Markdown 형식)
    """

    # ------------------------------
    # (1) 벡터스토어 로드
    # ------------------------------
    embeddings = OpenAIEmbeddings(model="text-embedding-3-small")
    db = FAISS.load_local(
        "retriever/faiss_index_korea",
        embeddings,
        allow_dangerous_deserialization=True
    )

    # ------------------------------
    # (2) RAG 기반 문서 검색
    # ------------------------------
    rag_docs = db.similarity_search(query, k=3)
    rag_text = "\n".join([doc.page_content for doc in rag_docs])

    # ------------------------------
    # (3) 웹 검색 (Tavily)
    # ------------------------------
    web_result = search_web(query + " Korean EV policy charging infrastructure 2025")

    # ------------------------------
    # (4) Markdown 보고서 구성
    # ------------------------------
    report_text = f"""
### 한국 시장 분석
{rag_text}

#### 한국 전기차 정책 및 인프라 뉴스 요약
{web_result}
    """

    # ------------------------------
    # (5) 결과 반환
    # ------------------------------
    return report_text.strip()
