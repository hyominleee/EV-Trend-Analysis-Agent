# ==========================================================
# 파일명: graph/nodes_outlook.py
# 목적: 전기차 시장 향후 전망 섹션 노드
# 설명: EV Future Outlook 관련 RAG 기반 분석 및 웹 검색 결과를 결합하여
#       시장 성장률, 투자 리스크, ESG 트렌드를 요약하는 노드
# ==========================================================

from langchain_community.vectorstores import FAISS
from langchain_openai import OpenAIEmbeddings
from tools.web_search import search_web


# ==========================================================
# 1. 향후 전망 노드 실행 함수
# ==========================================================
def run_outlook_node(query: str) -> str:
    """
    EV 시장의 미래 전망 섹션을 생성한다.

    1) FAISS 벡터스토어 로드
    2) 관련 문서 기반 RAG 검색
    3) Tavily 웹 검색 수행
    4) Markdown 보고서 형태로 구성

    Parameters
    ----------
    query : str
        분석 주제 또는 검색 키워드
        (예: "EV 시장 향후 전망 2030")

    Returns
    -------
    str
        향후 전망 섹션 텍스트 (Markdown 형식)
    """

    # ------------------------------
    # (1) 벡터스토어 로드
    # ------------------------------
    embeddings = OpenAIEmbeddings(model="text-embedding-3-small")
    db = FAISS.load_local(
        "retriever/faiss_index_outlook",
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
    web_result = search_web(query + " EV future market outlook forecast 2030")

    # ------------------------------
    # (4) Markdown 보고서 구성
    # ------------------------------
    report_text = f"""
### 향후 전망
{rag_text}

#### 글로벌 EV 시장 전망 및 예측
{web_result}
    """

    # ------------------------------
    # (5) 결과 반환
    # ------------------------------
    return report_text.strip()
