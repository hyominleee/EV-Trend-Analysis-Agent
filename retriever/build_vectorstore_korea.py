# ==========================================================
# 파일명: retriever/build_vectorstore_korea.py
# 목적: 한국 전기차 시장 관련 PDF 데이터를 기반으로 
#       로컬 FAISS 벡터스토어를 구축한다.
# 설명: 한국어/영문 혼합 PDF 문서를 OCR 로드 → 텍스트 분할 → 임베딩 → 벡터 저장
# ==========================================================

import os
from tqdm import tqdm
from dotenv import load_dotenv

from langchain_community.document_loaders import UnstructuredPDFLoader, DirectoryLoader
from langchain_text_splitters import RecursiveCharacterTextSplitter
from langchain_openai import OpenAIEmbeddings
from langchain_community.vectorstores import FAISS

# ==========================================================
# 1. 환경 설정
# ==========================================================
load_dotenv()
OPENAI_API_KEY = os.getenv("OPENAI_API_KEY")

DATA_PATH = "./data/korea_market"
SAVE_PATH = "./retriever/faiss_index_korea"


# ==========================================================
# 2. 한국 시장 벡터스토어 생성 함수
# ==========================================================
def build_vectorstore_korea():
    print("==================================================")
    print("한국 전기차 시장 벡터스토어 생성 시작")
    print("==================================================")

    # ------------------------------
    # (1) PDF 문서 로드 (한글/영문 OCR 지원)
    # ------------------------------
    loader = DirectoryLoader(
        DATA_PATH,
        glob="**/*.pdf",
        loader_cls=UnstructuredPDFLoader,
        loader_kwargs={"ocr_languages": "kor+eng"}
    )

    docs = loader.load()
    print(f"PDF 문서 로드 완료: {len(docs)}개 (한국 EV 시장 보고서)")

    # ------------------------------
    # (2) 텍스트 청크 분할
    # ------------------------------
    text_splitter = RecursiveCharacterTextSplitter(
        chunk_size=800,
        chunk_overlap=150,
        length_function=len
    )
    split_docs = text_splitter.split_documents(docs)
    print(f"텍스트 분할 완료: {len(split_docs)}개 청크 생성")

    # ------------------------------
    # (3) OpenAI 임베딩 생성
    # ------------------------------
    embeddings = OpenAIEmbeddings(model="text-embedding-3-small")
    print(f"임베딩 생성 중... (총 {len(split_docs)}개 문서)")

    vectorstore = FAISS.from_documents(split_docs, embeddings)

    # ------------------------------
    # (4) 로컬 FAISS 인덱스 저장
    # ------------------------------
    vectorstore.save_local(SAVE_PATH)
    print(f"FAISS 인덱스 저장 완료 → {SAVE_PATH}")
    print("한국 EV 시장 벡터스토어 생성이 완료되었습니다.\n")


# ==========================================================
# 3. 실행 엔트리포인트
# ==========================================================
if __name__ == "__main__":
    build_vectorstore_korea()

