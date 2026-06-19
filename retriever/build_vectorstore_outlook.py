# ==========================================================
# 파일명: retriever/build_vectorstore_outlook.py
# 목적: EV 산업의 향후 전망(Future Outlook) 관련 PDF 문서를 기반으로
#       로컬 FAISS 벡터스토어를 구축한다.
# 설명: DirectoryLoader를 이용해 PDF 파일을 로드하고, 텍스트 분할 후 
#       OpenAI Embeddings를 사용해 벡터화하여 저장한다.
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

DATA_PATH = "./data/future_outlook"
SAVE_PATH = "./retriever/faiss_index_outlook"


# ==========================================================
# 2. EV Future Outlook 벡터스토어 생성 함수
# ==========================================================
def build_vectorstore_outlook():
    print("==================================================")
    print("EV Future Outlook 벡터스토어 생성 시작")
    print("==================================================")

    # ------------------------------
    # (1) PDF 문서 로드
    # ------------------------------
    loader = DirectoryLoader(
        DATA_PATH,
        glob="**/*.pdf",
        loader_cls=UnstructuredPDFLoader,
        loader_kwargs={"languages": ["eng"]}
    )
    docs = loader.load()
    print(f"PDF 문서 로드 완료: {len(docs)}개 (Future Outlook Reports)")

    # ------------------------------
    # (2) 텍스트 분할
    # ------------------------------
    text_splitter = RecursiveCharacterTextSplitter(
        chunk_size=800,
        chunk_overlap=150,
        length_function=len
    )
    split_docs = text_splitter.split_documents(docs)
    print(f"텍스트 분할 완료: {len(split_docs)}개 청크 생성")

    # ------------------------------
    # (3) 임베딩 및 벡터스토어 생성
    # ------------------------------
    embeddings = OpenAIEmbeddings(model="text-embedding-3-small")
    print(f"임베딩 생성 중... (총 {len(split_docs)}개 문서)")

    vectorstore = FAISS.from_documents(split_docs, embeddings)

    # ------------------------------
    # (4) 로컬 인덱스 저장
    # ------------------------------
    vectorstore.save_local(SAVE_PATH)
    print(f"FAISS 인덱스 저장 완료 → {SAVE_PATH}")
    print("EV Future Outlook 벡터스토어 생성이 완료되었습니다.\n")


# ==========================================================
# 3. 실행 엔트리포인트
# ==========================================================
if __name__ == "__main__":
    build_vectorstore_outlook()
