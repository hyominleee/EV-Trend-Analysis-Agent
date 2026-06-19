# ==========================================================
# 파일명: retriever/loaders.py
# 목적: 카테고리별 FAISS 벡터스토어를 로드하는 공용 유틸리티
# 설명: global / tech / korea / brand / outlook 데이터의 
#       로컬 인덱스를 불러오며, 인덱스가 없을 경우 더미 스토어를 반환
# ==========================================================

import os
from langchain_openai import OpenAIEmbeddings
from langchain_community.vectorstores import FAISS


# ==========================================================
# 1. 벡터스토어 로드 함수
# ==========================================================
def get_vectorstore(name: str):
    """
    지정된 카테고리 이름(name)에 따라 해당 벡터스토어를 로드한다.
    - 인덱스 구조는 retriever/faiss_index_{category} 형태로 관리된다.
    - 로드 실패 시 DummyStore를 반환하여 예외로 인한 중단을 방지한다.

    Parameters
    ----------
    name : str
        불러올 벡터스토어의 이름 (예: 'global', 'tech', 'korea', 'outlook')

    Returns
    -------
    FAISS | DummyStore
        성공 시 벡터스토어 객체, 실패 시 유사검색용 더미 객체 반환
    """

    # ------------------------------
    # (1) 임베딩 초기화
    # ------------------------------
    embeddings = OpenAIEmbeddings()

    # ------------------------------
    # (2) 카테고리별 인덱스 경로 매핑
    # ------------------------------
    path_map = {
        "global": "./retriever/faiss_index_global",     # data/global_trends
        "tech": "./retriever/faiss_index_tech",         # data/tech_trends
        "korea": "./retriever/faiss_index_korea",       # data/korea_market
        "brand": "./retriever/faiss_index",             # data/brand_trends
        "outlook": "./retriever/faiss_index_outlook",   # data/future_outlook
    }

    # 지정된 이름이 없을 경우 fallback 경로 사용
    path = path_map.get(name, f"./retriever/faiss_index_{name}")

    # ------------------------------
    # (3) 벡터스토어 로드
    # ------------------------------
    try:
        vectorstore = FAISS.load_local(
            path,
            embeddings,
            allow_dangerous_deserialization=True
        )
        print(f"✅ Vectorstore loaded successfully: {path}")
        return vectorstore

    except Exception as e:
        print(f"[Warning] Failed to load vectorstore at '{path}': {e}")

        # --------------------------
        # (4) 더미 스토어 반환
        # --------------------------
        class DummyStore:
            """실제 인덱스가 존재하지 않을 경우 대비용 더미 클래스"""
            def similarity_search(self, query, k=3):
                return []
        
        print("[Info] Using DummyStore as fallback.")
        return DummyStore()

