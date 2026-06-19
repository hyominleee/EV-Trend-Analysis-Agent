# ==========================================================
# 파일명: retriever/build_vectorstore.py
# 목적: EV 트렌드 관련 PDF 문서를 대상으로
#       벡터스토어(FAISS)를 테스트용으로 구축한다.
# 설명: DirectoryLoader를 통해 PDF 문서를 불러와
#       임베딩 후 로컬에 저장 (테스트 빌드 전용)
# ==========================================================

import os
from langchain_community.document_loaders import DirectoryLoader, PyPDFLoader
from langchain_community.vectorstores import FAISS
from langchain_openai import OpenAIEmbeddings


# ==========================================================
# 1. 벡터스토어 생성 함수 (테스트용)
# ==========================================================
def build_vectorstore():
    print("==================================================")
    print("EV Trend Test Vectorstore Build Started")
    print("==================================================")

    # ------------------------------
    # (1) PDF 문서 로드
    # ------------------------------
    data_path = "./data/ev_trends"
    loader = DirectoryLoader(data_path, glob="**/*.pdf", loader_cls=PyPDFLoader)
    docs = loader.load()

    print(f"PDF 문서 로드 완료: {len(docs)}개 (ev_trends 디렉토리)")

    # ------------------------------
    # (2) OpenAI 임베딩 생성 및 벡터화
    # ------------------------------
    embeddings = OpenAIEmbeddings(model="text-embedding-3-small")
    print(f"임베딩 생성 중... (총 {len(docs)}개 문서)")

    vectorstore = FAISS.from_documents(docs, embeddings)

    # ------------------------------
    # (3) 로컬 저장
    # ------------------------------
    save_path = "./retriever/faiss_index"
    vectorstore.save_local(save_path)

    print(f"FAISS 인덱스 저장 완료 → {save_path}")
    print("EV Trend 테스트 벡터스토어 생성이 완료되었습니다.\n")


# ==========================================================
# 2. 실행 엔트리포인트
# ==========================================================
if __name__ == "__main__":
    build_vectorstore()
