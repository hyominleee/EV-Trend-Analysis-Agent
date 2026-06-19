# ==========================================================
# 파일명: retriever/build_vectorstore_tech.py
# 목적: EV 기술 트렌드 관련 PDF 및 Excel 데이터를 벡터스토어(FAISS)로 구축
# 설명: LangChain 문서 로더와 OpenAI Embeddings를 이용해 
#       텍스트를 임베딩하고 로컬 FAISS 인덱스로 저장한다.
# ==========================================================

import os
from tqdm import tqdm
from dotenv import load_dotenv
from langchain_community.document_loaders import UnstructuredPDFLoader, UnstructuredExcelLoader
from langchain_text_splitters import RecursiveCharacterTextSplitter
from langchain_openai import OpenAIEmbeddings
from langchain_community.vectorstores import FAISS

# ==========================================================
# 1. 환경 설정
# ==========================================================
load_dotenv()
OPENAI_API_KEY = os.getenv("OPENAI_API_KEY")

DATA_PATH = "./data/tech_trends"
SAVE_PATH = "./retriever/faiss_index_tech"


# ==========================================================
# 2. 데이터 로드 함수
# - PDF 및 Excel 파일을 불러와 문서 리스트로 반환
# - Excel 데이터는 청크 단위로 분할하여 처리
# ==========================================================
def load_documents(data_path):
    docs = []
    total_docs = 0

    # ------------------------------
    # (1) PDF 문서 로드
    # ------------------------------
    pdf_files = [f for f in os.listdir(data_path) if f.endswith(".pdf")]
    for file in pdf_files:
        path = os.path.join(data_path, file)
        try:
            loader = UnstructuredPDFLoader(path)
            data = loader.load()
            docs.extend(data)
            total_docs += len(data)
        except Exception as e:
            print(f"[Error] PDF 로드 실패 - {file}: {e}")

    print(f"PDF 문서 로드 완료: {total_docs}개")

    # ------------------------------
    # (2) Excel 파일 로드 및 분할
    # ------------------------------
    xlsx_files = [f for f in os.listdir(data_path) if f.endswith(".xlsx")]
    for file in xlsx_files:
        excel_path = os.path.join(data_path, file)
        try:
            excel_loader = UnstructuredExcelLoader(excel_path)
            excel_docs = excel_loader.load()
            print(f"Excel 파일 로드 완료: {file} (시트 {len(excel_docs)}개)")

            # 텍스트 청크 분할 (길이 제한 방지)
            splitter = RecursiveCharacterTextSplitter(chunk_size=2000, chunk_overlap=200)
            split_docs = splitter.split_documents(excel_docs)
            print(f"→ 분할 완료: {len(split_docs)}개 청크 생성")

            docs.extend(split_docs)

        except Exception as e:
            print(f"[Error] Excel 로드 실패 - {file}: {e}")

    print(f"총 문서 수: {len(docs)}개")
    return docs


# ==========================================================
# 3. 벡터스토어 생성 함수
# - 로드한 문서를 임베딩 후 FAISS 벡터스토어로 저장
# - 대용량 처리를 위해 배치 단위로 수행
# ==========================================================
def build_vectorstore_tech():
    print("==================================================")
    print("EV 기술 트렌드 벡터스토어 생성 시작")
    print("==================================================")

    # 문서 로드
    docs = load_documents(DATA_PATH)

    # 임베딩 모델 설정
    embeddings = OpenAIEmbeddings(model="text-embedding-3-small")

    # ------------------------------
    # (1) 배치 단위 임베딩 생성
    # ------------------------------
    batch_size = 100
    print(f"총 {len(docs)}개 문서 → 배치 단위({batch_size}) 임베딩 생성 중...")
    vectors = []

    for i in tqdm(range(0, len(docs), batch_size)):
        batch = docs[i:i + batch_size]
        vs = FAISS.from_documents(batch, embeddings)
        vectors.append(vs)

    # ------------------------------
    # (2) 벡터 병합
    # ------------------------------
    if len(vectors) > 1:
        vectorstore = vectors[0]
        for v in vectors[1:]:
            vectorstore.merge_from(v)
    else:
        vectorstore = vectors[0]

    # ------------------------------
    # (3) 저장
    # ------------------------------
    vectorstore.save_local(SAVE_PATH)
    print(f"FAISS 인덱스 저장 완료 → {SAVE_PATH}")
    print("EV 기술 트렌드 벡터스토어 생성이 완료되었습니다.")


# ==========================================================
# 4. 실행 엔트리포인트
# ==========================================================
if __name__ == "__main__":
    build_vectorstore_tech()
