# 🔋 EV-Trend-Agent  
AI 기반 전기차 시장 트렌드 자동 분석 보고서 생성기  
*(LangGraph + RAG + Streamlit + NewsAPI + FAISS)*

---

## 🚀 프로젝트 개요

**EV-Trend-Agent**는 LangGraph와 LangChain을 활용해  
전기차 시장 데이터를 **자동 요약·분석·시각화**하는 에이전트형 리포트 생성 시스템입니다.

> 📈 글로벌 전기차 산업의 주요 트렌드를 LLM 기반으로 수집, 요약, 번역, 시각화하여  
> **Markdown 보고서(.md)** 형식으로 자동 생성합니다.

---

## 핵심 목적
 
- 다수의 PDF 보고서, 뉴스 API, 웹 검색 결과를 자동으로 수집
- GPT-4o-mini LLM으로 분석·요약·번역(영어→한국어)
- 6개 섹션(글로벌 시장 / 브랜드 / 기술 / 한국 시장 / 미래 전망 / 시각화)으로 구성된 통합 보고서 자동 생성
- Markdown(.md) 및 PDF 형식으로 `/reports` 폴더에 저장
- Streamlit 웹 UI를 통한 인터랙티브 보고서 생성 지원

## 분석 대상 도메인
| 도메인 | 내용 |
|--------|------|
| 글로벌 시장 | BloombergNEF, IEA 글로벌 EV 아웃룩 기반 시장 개요 |
| 브랜드 트렌드 | Tesla, BYD, 현대 등 주요 제조사 최신 뉴스 |
| 기술 동향 | 배터리, 충전 인프라 기술 로드맵 |
| 한국 시장 | 정책, 인프라, 보급률 현황 |
| 미래 전망 | Deloitte, McKinsey 리포트 기반 중장기 전망 |


## 🧩 주요 기능

| 기능명 | 설명 |
|--------|------|
| **RAG 기반 요약** | LangChain + FAISS를 이용한 문서 검색 및 요약 |
| **LangGraph 워크플로우 구성** | 글로벌→브랜드→기술→한국시장→전망 순의 자동 파이프라인 |
| **NewsAPI 연동** | 브랜드 관련 최신 뉴스 검색 및 캐싱 저장 (`brand_news_cache.json`) |
| **시각화 노드** | Matplotlib으로 EV 보급량 그래프 자동 생성 |
| **Streamlit UI** | 사용자 입력 기반 실시간 보고서 생성 및 다운로드 |
| **자동 Markdown 저장** | `/reports` 폴더에 날짜 기반 파일명으로 보고서 저장 |

---

## 🛠️ 기술 스택

| 분류 | 기술 |
|------|------|
| **Framework** | LangChain, LangGraph |
| **LLM** | OpenAI GPT-4o-mini |
| **Vector DB** | FAISS |
| **Frontend(UI)** | Streamlit |
| **Web Search** | Tavily Search, NewsAPI |
| **Data Processing** | Pandas, OpenPyXL |
| **Visualization** | Matplotlib |
| **Report Export** | Markdown2, FPDF |
| **Env Config** | Python-dotenv |

---

## 📂 폴더 구조
```plaintext
EV-Trend-Agent/
├── main.py                    # CLI 진입점
├── app_streamlit.py           # Streamlit 웹 UI
├── report_export.py           # MD/PDF 보고서 저장
│
├── graph/                     # LangGraph 워크플로우
│   ├── workflow.py            # 전체 파이프라인 오케스트레이션
│   ├── nodes_global.py        # 글로벌 시장 분석 노드
│   ├── nodes_brand.py         # 브랜드 트렌드 노드
│   ├── nodes_tech.py          # 기술 동향 노드
│   ├── nodes_korea.py         # 한국 시장 분석 노드
│   ├── nodes_outlook.py       # 미래 전망 노드
│   └── nodes_visual.py        # 데이터 시각화 노드
│
├── retriever/                 # RAG & 벡터 데이터베이스
│   ├── loaders.py             # FAISS 인덱스 로더
│   ├── build_vectorstore_*.py # 각 카테고리별 인덱스 빌더
│   └── faiss_index_*/         # 사전 구축된 FAISS 인덱스
│
├── tools/                     # 외부 API 연동
│   ├── news_api.py            # NewsAPI 래퍼
│   └── web_search.py          # Tavily 웹 검색 래퍼
│
├── data/                      # 원본 문서 데이터
│   ├── global_trends/         # BloombergNEF, IEA 보고서 + xlsx
│   ├── tech_trends/           # BATTERY 2030+ 로드맵
│   ├── korea_market/          # 한국 EV 정책 논문 2편
│   ├── future_outlook/        # Deloitte, McKinsey 보고서
│   └── brand_trends/          # 뉴스 캐시(JSON)
│
├── reports/                   # 자동 생성된 보고서 출력
├── fonts/NanumGothic.ttf      # PDF 한글 폰트
└── requirements.txt / .env    # 의존성 & API 키
```

---
## 실행 흐름

```plaintext
사용자 쿼리 입력
   ↓
LangGraph 워크플로우 (workflow.py)
├─ nodes_global  : FAISS + Tavily → 글로벌 시장 요약
├─ nodes_brand   : NewsAPI + Tavily → 브랜드 뉴스 요약
├─ nodes_tech    : FAISS + Tavily → 기술 동향 요약
├─ nodes_korea   : FAISS + Tavily → 한국 시장 요약
├─ nodes_outlook : FAISS + Tavily → 미래 전망 요약
└─ nodes_visual  : Excel → Matplotlib 차트 → Base64 이미지
   ↓
통합 Markdown 보고서 생성
   ↓
report_export.py → reports/ 폴더에 .md / .pdf 저장
```

---
## 기술 스택

| 분류 | 기술 |
|------|------|
| LLM 프레임워크 | LangChain, LangGraph |
| 언어 모델 | OpenAI GPT-4o-mini |
| 벡터 DB | FAISS (로컬) |
| 임베딩 | text-embedding-3-small |
| 외부 데이터 | NewsAPI, Tavily Search |
| 시각화 | Matplotlib |
| 웹 UI | Streamlit |
| PDF 내보내기 | FPDF + NanumGothic |

---
## RAG 아키텍처 핵심 포인트

- 5개의 분리된 FAISS 인덱스 (global / tech / korea / outlook 등) — 도메인별로 벡터 공간을 분리해 검색 정밀도를 높임
- DummyStore 폴백 — 인덱스 파일이 없으면 에러 대신 빈 결과로 graceful degradation
- 브랜드 뉴스 캐싱 (brand_news_cache.json) — 중복 API 호출 방지

---
## Insight 

─────────────────────────────────────────────────

1. LangGraph 선택 이유: 단순 LangChain 체인은 선형 파이프라인만 표현 가능하지만, LangGraph는 노드-엣지 그래프로 병렬 실행, 조건 분기, 상태 공유를 명시적으로 설계할 수 있습니다. 이 프로젝트처럼
독립적인 5개 분석 노드를 가진 구조에 매우 적합합니다.
2. 도메인별 FAISS 인덱스 분리: 모든 문서를 하나의 인덱스에 넣지 않고 카테고리별로 분리한 것은 검색 노이즈를 줄이는 설계입니다. 예를 들어 한국 시장 쿼리가 글로벌 보고서 문서를 불러오는 오염을
방지합니다.
3. 이중 언어 처리 패턴: 영어로 요약(temperature=0.3) 후 한국어로 번역(temperature=0.5)하는 2단계 구조는 LLM의 영어 성능이 더 뛰어난 점을 활용하면서 한국어 출력을 보장하는 실용적인 패턴입니다.

─────────────────────────────────────────────────