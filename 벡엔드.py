# 입력 : 기사 URL 2~3개
# 처리 :
#    기사 원문 크롤링, 텍스트 추출(ex: newspaper3k, BeautifulSoup)
#    AI에게 프롬프트 작성 후 요약/정리
#    각주와 reasoning 포함한 JSON 형태 변환
# 출력:
# {
#   "summaries": [
#     {"article": 1, "summary": "...", "footnotes": ["각주1", "각주2"]},
#     {"article": 2, "summary": "...", "footnotes": [...]}
#   ],
#   "comparison": {
#     "similarities": ["공통점1", "공통점2"],
#     "differences": ["차이점1", "차이점2"]
#   },
#   "overall_summary": "...",
#   "ai_reasoning": "AI가 왜 이렇게 정리했는지 설명"
# }

# 예시 코드

#=====================____코드 구조____=========================
# 1단계: 라이브러리 임포트하기 (사용할 기능 준비)
# 역할
# API 서버를 만드는 데 필요한 도구들을 가져오는 과정임.

from fastapi import FastAPI, HTTPException
#FastAPI:
#API 서버의 핵심 프레임워크, 빠르고 쉽게 API를 만들 수 있게 해줌.

#API(Application Programming Interface)
# 뜻
#애플리케이션 프로그래밍 인터페이스의 약어,
#소프트웨어 애플리케이션 간에 데이터와 기능을 교환하고 상호 작용할 수 있도록 하는 일련의 규칙,
# -프로토콜 및 정의를 의미함.

# 효과
#개발자가 복잡한 기능을 직접 구축하는 대신 기존 서비스를 활용할 수 있게 해주어, 개발을 간소화하고
# -시간과 비용을 절약하며, 다양한 서비스의 통합과 혁신을 촉진하는 다리 역할을 함.

#HTTPException:
# 사용 목적
# API 처리 중 특정 상황(예: 잘못된 입력)에서 클라이언트에게 표준 HTTP 오류 응답을 보내기 위해
# -사용함.

# 예시
#"400 Bad Request" 같은 오류를 생성할 때 필요함.

from pydantic import BaseModel
#BaseModel (from pydantic):
# 역할
#클라이언트가 API에 보낼 데이터의 형식을 미리 정의하고 검증하는 역할을 함.

# 효과
#정해진 형식과 다른 데이터가 들어오면 자동으로 오류를 발생시켜 코드의 안정성을 높임.

import requests
#requests:
# 역할
#지정된 URL로 HTTP 요청을 보내 웹 페이지의 HTML 내용을 가져오는 데 사용됨.
#즉 기사 본문을 크롤링(crawling)하는 역할을 함.

# 크롤링(Crawling)
# 뜻
#크롤링은 자동화된 프로그램, 즉 크롤러(Crawler)를 사용하여 웹사이트를 방문하고 웹 페이지의
# -정보를 자동으로 수집하여 데이터베이스에 저장하는 기술을 의미함.

# 이름 유래
#마치 인터넷을 '기어 다니면서' 정보를 수집하는 것과 같다고 해서 붙여진 이름임.

from bs4 import BeautifulSoup
#BeautifulSoup (from bs4):
# 역할
#requests로 가져온 복잡한 HTML 코드에서 우리가 원하는 정보(여기서는 기사 본문 텍스트)를
# -쉽게 추출할 수 있도록 도와주는 라이브러리임.

import os
#os:
# 역할
#운영체제와 상호작용하는 기능을 제공함.

# 사용 목적
#보안에 민감한 API 키를 코드에 직접 노출하지 않고, '환경 변수'에서 안전하게
# -불러오기 위해 사용됨.

#=====================================================================
# 2단계: FastAPI 앱 초기화 및 데이터 모델 정의하기
# 본격적으로 API 서버의 기본 틀을 설정하고, 어떤 데이터를 받을지 정의하는 단계입니다.

app = FastAPI()
#app = FastAPI():
# 역할
#FastAPI 애플리케이션의 인스턴스(실체)를 생성함.
#app이라는 변수를 통해 API의 모든 경로(endpoint)와 설정을 관리하게 됨.

## 입력 데이터 형식
class ArticleRequest(BaseModel):
    urls: list[str]
#class ArticleRequest(BaseModel):
#클라이언트가 /summarize 엔드포인트로 요청을 보낼 때, 요청 본문(body)이 어떤 구조여야
# -하는지를 정의함.

#urls: list[str]:
#urls라는 이름의 필드가 있어야 하며, 이 필드의 값은 문자열(str)들로 이루어진 리스트(list)여야
# -한다고 명시함.
#예를 들면 {"urls": ["url1", "url2"]} 와 같은 JSON 형식이어야 함.
#만약 이 형식에 맞지 않는 데이터(예: 숫자가 포함되거나, urls 필드가 없거나)가 들어오면
# -FastAPI가 자동으로 "422 Unprocessable Entity" 오류를 반환해 줌.

#=====================================================================
# 3단계: 외부 API 키 설정하기
# 코드의 보안을 유지하기 위해 중요한 정보를 분리하는 과정임.
## OpenRouter API 키 (환경변수에 저장해두면 안전함)

OPENROUTER_API_KEY = os.getenv("OPENROUTER_API_KEY")

#os.getenv("OPENROUTER_API_KEY"):
# 역할
#시스템의 '환경 변수' 중에서 OPENROUTER_API_KEY라는 이름의 변수 값을 찾아
#OPENROUTER_API_KEY라는 파이썬 변수에 저장함.

# 사용 목적
#API 키와 같은 민감한 정보를 소스 코드에 직접 작성하면 코드가 외부에 노출될 경우(예: GitHub에 업로드)
# -보안 사고로 이어질 수 있음.
#환경 변수를 사용하면 코드는 그대로 둔 채로 서버를 실행하는 환경에서만 키 값을 설정할 수 있어 훨씬 안전함.

#=====================================================================
# 4단계: 핵심 기능 함수 정의하기
# API가 요청을 처리하기 위해 수행해야 할 주요 작업들을 함수로 구현한 부분임.
def fetch_article_text(url): ## 기사 본문 추출 함수
    """기사 URL에서 텍스트 추출"""
    try:
        html = requests.get(url, timeout=10).text
        soup = BeautifulSoup(html, "html.parser")
        paragraphs = [p.get_text() for p in soup.find_all("p")]
        return "\n".join(paragraphs)
    except Exception as e:
        raise HTTPException(status_code=400, detail=f"기사 크롤링 실패: {str(e)}")

# 로직 설명(기사 본문 추출 함수):
# try...except:
#웹 크롤링은 네트워크 문제와 웹사이트 구조 변경 등 예상치 못한 오류가 발생하기 쉽기 때문에
# -try...except 구문으로 감싸 안정성을 높임.

# requests.get(url, timeout=10).text:
#requests를 사용해 입력받은 url의 웹 페이지에 접속하고 10초 이상 응답이 없으면 시간 초과로 간주함.
#성공적으로 접속하면 페이지의 HTML 소스 코드를 텍스트 형태로 가져옴.

# BeautifulSoup(html, "html.parser"):
#가져온 HTML 텍스트를 BeautifulSoup가 분석하기 쉬운 객체 구조로 변환함.
#soup.find_all("p"): 변환된 HTML 구조 안에서 모든 <p> 태그(문단 태그)를 찾음.
#일반적으로 기사 본문은 <p> 태그 안에 들어있음.

# [p.get_text() for p in ... ]:
#찾아낸 모든 <p> 태그 각각에 대해 태그 안의 순수한 텍스트 내용만 추출하여 리스트로 만듬.

# "\n".join(paragraphs):
#추출된 각 문단 텍스트를 줄바꿈 문자(\n)로 연결하여 하나의 긴 텍스트 덩어리로 만듬.

# 오류 처리:
#크롤링 중 어떤 이유로든 실패하면(except), HTTPException을 발생시킴.
#status_code=400은 "Bad Request"를 의미하며 클라이언트에게 "당신이 보낸 URL에 문제가 있어 기사를
#가져올 수 없습니다"라는 명확한 오류 메시지를 전달함.

def ask_ai(prompt: str): ## AI 요청 함수
    """OpenRouter API로 프롬프트 전달"""
    headers = {
        "Authorization": f"Bearer {OPENROUTER_API_KEY}",
        "Content-Type": "application/json"
    }
    data = {
        "model": "openai/gpt-3.5-turbo",  ## 무료 모델 중 선택
        "messages": [{"role": "user", "content": prompt}]
    }
    response = requests.post("https://openrouter.ai/api/v1/chat/completions", headers=headers, json=data)
    return response.json()["choices"][0]["message"]["content"]

# 로직 설명(AI 요청 함수):

# 1. headers:
#OpenRouter API에 요청을 보낼 때 필요한 메타 정보임.

    # Authorization: "이 요청은 인증된 사용자가 보낸 것입니다"를 의미하며 Bearer 방식과 함께 환경 변수에서
    # -가져온 API 키를 전달함.
    #이 헤더가 없으면 API 서버는 요청을 거부함.

    # Content-Type: "요청 본문에 담긴 데이터는 JSON 형식입니다!"라고 알려주는 역할을 함.

# 2. data:
#API에 전달할 실제 데이터임.
#OpenRouter API의 규격에 맞춰 작성함.
    # model:
    #사용할 AI 모델의 이름을 지정함.

    # messages:
    #AI에게 전달할 메시지 내용임.
    #role을 'user'로 설정하고 content에 우리가 만든 질문(prompt)을 담아 전달함.

# 3. requests.post(...):
#지정된 API 주소(https://openrouter.ai/...)로 POST 방식의 HTTP 요청을 보냄.
#이때 위에서 정의한 headers와 data를 함께 전달함.

# 4. response.json()["choices"][0]["message"]["content"]:
#API 서버로부터 받은 응답(JSON 형식)을 파싱하여 최종 결과 텍스트만 추출함.
#이는 OpenRouter API의 응답 데이터 구조에 따른 거임.

#=====================================================================
#5단계: API 엔드포인트 구현하기
# 실제로 클라이언트의 요청을 받고 위에서 정의한 함수들을 사용하여 응답을 생성하는 부분임.
@app.post("/summarize")
def summarize_articles(req: ArticleRequest):
    if not (2 <= len(req.urls) <= 3):
        raise HTTPException(status_code=400, detail="최소 2개, 최대 3개의 URL을 입력하세요.")

    ## 1. 기사 텍스트 추출하기
    articles = [fetch_article_text(url) for url in req.urls]

    ## 2. AI 요청 프롬프트 구성하기
    prompt = f"""
    다음은 {len(articles)}개의 기사입니다.
    각 기사를 요약하고, 공통점과 차이점을 정리하세요.
    마지막으로 전체 요약을 작성하고, 왜 이렇게 정리했는지 AI의 의견도 추가하세요.
    각 기사 요약에는 간단한 각주(근거/출처 느낌)를 붙이세요.

    기사들:
    {"\n\n---\n\n".join(articles)}
    """
    ai_response = ask_ai(prompt)

    return {"result": ai_response}

# 로직 설명:

# @app.post("/summarize"):
#이 데코레이터는 바로 아래의 summarize_articles 함수를 POST HTTP 메소드를 사용하는 /summarize 경로의
# -API 엔드포인트로 등록함.
#따라서 클라이언트가 서버 주소의 /summarize로 POST 요청을 보내면 이 함수가 실행됨.

# def summarize_articles(req: ArticleRequest):
#함수의 매개변수 req가 우리가 위에서 정의한 ArticleRequest 타입임을 명시함.
#FastAPI는 이를 보고 요청 본문을 자동으로 ArticleRequest 객체로 변환하고 유효성 검사를 수행함.

# 입력값 검증하기
# if not (2 <= len(req.urls) <= 3) :
# 로직:
# URL 리스트의 개수가 2개 미만이거나 3개를 초과하는지 검사함.

# 이유:
#무분별하게 많은 URL을 처리하면 서버에 과부하가 걸리고 AI API 비용이 증가할 수 있음.
#처리할 기사의 개수를 2~3개로 제한하여 서비스의 안정성과 비용 효율성을 관리하는 거임.
#조건에 맞지 않으면 "400 Bad Request" 오류를 발생시켜 사용자에게 올바른 사용법을 안내함.

# 핵심 실행 로직:

# articles = [fetch_article_text(url) for url in req.urls]:
#클라이언트가 보낸 URL 리스트(req.urls)를 순회하면서, 각 URL에 대해 fetch_article_text 함수를 호출하여
# -모든 기사의 본문을 추출하고 articles 리스트에 저장함.

# prompt = f"""...""":
#AI에게 원하는 결과물을 명확하게 지시하기 위해 상세한 프롬프트(지시문)를 만듬.
#단순히 "요약해줘"가 아니라 구체적인 요구사항(각 기사 요약, 공통점/차이점, 전체 요약, AI 의견, 각주)들을
# -체계적으로 전달하여 AI가 더 정확하고 일관된 결과물을 생성하도록 유도함.

# ai_response = ask_ai(prompt):
#잘 만들어진 프롬프트를 ask_ai 함수에 전달하여 AI로부터 최종 분석 결과를 받아옴.

# return {"result": ai_response}:
#AI가 생성한 응답 텍스트를 result라는 키를 가진 JSON 객체에 담아 클라이언트에게 최종적으로 반환함.



