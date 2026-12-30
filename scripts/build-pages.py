#!/usr/bin/env python3
"""품목 페이지 6개 + 시공사례 정적 페이지를 만든다. (외부 서비스 없음, 다시 돌려도 같은 결과)

사용법(저장소 맨 위 폴더에서):  python scripts/build-pages.py
입력: content.json, case-data/*.json, scripts/case-meta.json, index.html(회사 JSON-LD)
출력: /cases/, /cases/<id>/, /system-aircon/, /led-display/, /signage/, /signage-solution/,
      /appliances/, /mobile/ 의 index.html, sitemap.xml, llms.txt 의 자동 생성 구간
"""
import html
import json
import os
import re

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
os.chdir(ROOT)
SITE = "https://jb2b.co.kr"
LASTMOD = "2026-12-06"  # git 기록을 못 읽을 때만 쓰는 기본 날짜
ASSET_V = "20261221"
PHONE = "054-472-6678"
PHONE_TEL = "tel:0544726678"
HOURS = "영업시간 평일 10:00~19:00 · 토 11:00~16:00 · 일요일·공휴일 휴무"  # 구조화 데이터는 index.html 회사정보의 openingHoursSpecification
EMAIL = "samsungdk@daum.net"
esc = html.escape


def load(p):
    with open(p, encoding="utf-8") as f:
        return json.load(f)


def write(path, text):
    os.makedirs(os.path.dirname(path) or ".", exist_ok=True)
    with open(path, "w", encoding="utf-8", newline="\n") as f:
        f.write(text)


# ---------------------------------------------------------------- 데이터
content = load("content.json")
meta = load("scripts/case-meta.json")
cases = list(content["cases"])
index_html = open("index.html", encoding="utf-8").read()
m = re.search(r'<script type="application/ld\+json">(\{.*?"@id": "https://jb2b.co.kr/#business".*?\})</script>', index_html, re.S)
BUSINESS = json.loads(m.group(1))  # 메인 페이지의 회사 정보와 같은 @id

PRODUCT_LABEL = {
    "system-aircon": "시스템에어컨",
    "led-display": "LED 전광판",
    "signage": "스마트 LCD 사이니지",
    "signage-solution": "사이니지 솔루션(VXT)",
    "appliances": "기업용 가전·TV",
    "flip-pro": "Flip Pro 전자칠판",
    "mobile": "임직원 휴대폰 특판",
    "ehs": "EHS 히트펌프 보일러",
}
PRODUCT_URL = {
    "system-aircon": "/system-aircon/",
    "led-display": "/led-display/",
    "signage": "/smart-lcd-signage/",  # 메뉴·사례 링크는 전 제품 목록으로. 설계·시공 안내는 /signage/
    "signage-solution": "/signage-solution/",
    "appliances": "/appliances/",
    "flip-pro": "/flip-pro/",
    "mobile": "/mobile/",
    "ehs": "/ehs.html",
}
REGION_RANK = {"gumi": 0, "gyeongbuk": 1, "other": 2}
REGION_LABEL = {"gumi": "구미", "gyeongbuk": "경북"}

# ---------------------------------------------------------------- 품목 페이지 내용
# 취급 제품·모델은 현재 사이트(app.js 의 제품 안내, 메인 섹션, 사례 태그)에 있는 것만 쓴다.
COMMON_AREA = "전국 현장을 시공하며, 서울·부산·광주·인천·제주 등 전국 시공 실적이 있습니다."
COST_FAQ_NOTE = "<!-- 대표 확인 필요: 비용 -->"
WARRANTY_NOTE = "<!-- 대표 확인 필요: 무상 보증·점검 조건 -->"

CATS = {
    "system-aircon": {
        "title": "시스템에어컨 설계·시공 | 유승토탈솔루션",
        "h1": "시스템에어컨 설계·시공",
        "eyebrow": "SYSTEM AIR CONDITIONER",
        "service": "시스템에어컨 설계·시공",
        "serviceType": "시스템에어컨 설계 및 시공",
        "desc": "사무실·공장·학원·매장의 삼성 시스템에어컨(DVM S2, 4WAY 천장형 등) 설계·시공. 현장 답사부터 설계, 시공, 사후관리까지 (주)유승토탈솔루션이 직접 맡습니다.",
        "lead": [
            "삼성 시스템에어컨(DVM S2, 4WAY 천장형 등)의 냉난방·환기 구성을 설계하고 시공합니다.",
            "전국 어디든 현장으로 찾아갑니다.",
            "사무실·공장·학원·매장·금융기관 등 사업장을 운영하는 기업과 기관 담당자를 위한 서비스입니다.",
        ],
        "products_intro": "아래는 현재 홈페이지와 시공사례에 소개된 취급 제품·구성입니다. 현장 조건에 맞는 모델과 용량은 답사 후 확정합니다.",
        "products": [
            ("삼성 DVM S2 VRF 시스템에어컨", "여러 실내기를 한 대의 실외기에 연결하는 중대형 건물용 시스템. 공장·사무실·학원·매장 사례에 사용했습니다."),
            ("천장형 1WAY·4WAY 실내기", "싱글형 4WAY, 360CST 등 천장 구조에 맞춘 실내기 구성."),
            ("덕트형·벽걸이형 실내기", "개별 공조가 필요한 공간에 맞춘 실내기 구성."),
            ("중대형 스탠드에어컨", "대규모 매장 환경에 맞춘 맞춤형 제안."),
            ("환기시스템", "냉난방과 함께 시공한 구역별 환기 구성. 인동농협 동부지점 사례."),
            ("제어·관리", "DMS 2.5 · b.IoT · SmartThings 연동 상담."),
        ],
        "process": [
            ("현장 답사", "공간 면적과 용도, 천장 구조, 실외기 위치, 전원 조건을 직접 확인합니다."),
            ("설계·견적", "냉난방 부하를 고려해 실내기·실외기 구성을 설계하고 견적서를 드립니다."),
            ("시공", "현장 일정에 맞춰 배관·배선과 실내기·실외기를 설치하고 정상 작동을 확인합니다."),
            ("사후관리", "사용 안내와 유지관리 상담을 이어서 지원합니다."),
        ],
        "faq": [
            ("시스템에어컨 설치 비용은 얼마인가요?",
             "공간 면적과 용도, 실내기 개수, 천장 구조, 실외기 설치 위치에 따라 달라서 일률적인 가격을 안내하기 어렵습니다. 현장 답사 후 견적을 드립니다.", COST_FAQ_NOTE),
            ("시공 기간은 얼마나 걸리나요?",
             "공간 규모와 공정에 따라 달라집니다. 현장 답사 후 공정과 일정을 안내합니다.", "<!-- 대표 확인 필요: 평균 공사 기간 -->"),
            ("신규 설치만 가능한가요, 기존 설비 교체도 되나요?",
             "신규 설치부터 기존 설비 교체까지 상담합니다. 사무실, 공장, 학원, 매장, 금융기관 등 다양한 시설의 시공사례가 있습니다.", ""),
            ("시스템에어컨과 환기 시스템을 함께 시공할 수 있나요?",
             "가능합니다. 인동농협 동부지점처럼 영업장·사무 공간의 시스템에어컨과 환기 시스템을 동시에 시공한 사례가 있습니다.", ""),
            ("전국 어디든 시공하나요?", COMMON_AREA, ""),
            ("설치 후 사용 안내와 관리는 어떻게 되나요?",
             "설치 후 사용 안내와 유지관리 상담을 제공합니다. 보증 기간과 점검 조건은 제품과 계약에 따라 안내합니다.", WARRANTY_NOTE),
        ],
    },
    "led-display": {
        "title": "LED 전광판 설계·시공 | 유승토탈솔루션",
        "h1": "LED 전광판 설계·시공",
        "eyebrow": "LED SIGNAGE",
        "service": "LED 전광판 설계·시공",
        "serviceType": "LED 전광판 설계 및 설치",
        "desc": "회의실·상황실·강당·옥외용 삼성 LED 전광판(The Wall 등) 설계·시공. 설치 공간과 시야 거리에 맞춘 구성부터 사후관리까지 (주)유승토탈솔루션이 맡습니다.",
        "lead": [
            "회의실·로비·강당·옥외용 삼성 LED 전광판(The Wall 등)을 공간에 맞게 설계하고 설치합니다.",
            "전국 현장까지 시공합니다.",
            "기업 회의실, 공공기관, 상업시설, 옥외 안내판이 필요한 담당자를 위한 서비스입니다.",
        ],
        "products_intro": "아래는 현재 홈페이지에 소개된 취급 제품·구성입니다. 화면 크기와 픽셀 피치는 시야 거리와 설치 공간에 따라 정합니다.",
        "products": [
            ("삼성 The Wall IWC 시리즈", "실내용 LED 라인업. 회의실 전면과 로비 등 대형 화면 구성."),
            ("올인원 IAC / IEA", "실내용 올인원 LED 사이니지 라인업."),
            ("LED 모듈 구성", "모듈을 이어 붙여 벽면 크기에 맞춘 한 장짜리 화면을 만듭니다."),
            ("픽셀 피치 선정", "보는 거리에 맞춘 해상도를 선정합니다."),
            ("옥외 LED 전광판", "공공 정보와 행사 소식을 전달하는 옥외 설치 사례(구미시 옥외 전광판)."),
            ("콘텐츠 운영 상담", "설치 후 화면 분할 운용과 콘텐츠 운영을 함께 상담합니다."),
        ],
        "process": [
            ("현장 답사", "설치 벽면의 크기와 구조, 시야 거리, 전원·신호 경로를 실측합니다."),
            ("설계·견적", "화면 크기와 픽셀 피치, 모듈 구성을 설계하고 견적서를 드립니다."),
            ("시공", "구조물 설치와 배선, 화면 조정까지 마치고 정상 작동을 확인합니다."),
            ("사후관리", "운영 방법 안내와 유지관리 상담을 지원합니다."),
        ],
        "faq": [
            ("LED 전광판 설치 비용은 얼마인가요?",
             "화면 크기와 픽셀 피치, 실내·옥외 환경, 설치 구조에 따라 크게 달라서 일률적인 가격을 안내하기 어렵습니다. 현장 답사 후 견적을 드립니다.", COST_FAQ_NOTE),
            ("화면 크기와 픽셀 피치는 어떻게 정하나요?",
             "설치 벽면의 폭과 관람자가 보는 거리에 따라 달라집니다. 현장을 실측한 뒤 구성을 안내하며, 삼성 디스플레이 Configurator로 설치 전에 크기와 배치를 미리 확인해 보실 수도 있습니다.", ""),
            ("실내용과 옥외용 모두 시공하나요?",
             "회의실·로비·매장 같은 실내 공간과 구미시 옥외 전광판 같은 옥외 설치를 모두 진행한 사례가 있습니다.", ""),
            ("회의실 화면을 나눠서 쓸 수 있나요?",
             "포스코ICT 판교 사례처럼 회의실 전면 LED 전광판에 멀티 화면 분할 운용을 구성한 사례가 있습니다. 운영 방식은 상담 때 확인합니다.", ""),
            ("서비스 지역은 어디까지인가요?", COMMON_AREA, ""),
            ("설치 후 관리는 어떻게 되나요?",
             "설치 후 운영 방법 안내와 유지관리 상담을 제공합니다. 보증 기간은 제품과 계약에 따라 안내합니다.", WARRANTY_NOTE),
        ],
    },
    "signage": {
        "title": "스마트 LCD 사이니지 설계·시공 | 유승토탈솔루션",
        "h1": "스마트 LCD 사이니지 설계·시공",
        "eyebrow": "SMART LCD SIGNAGE",
        "service": "스마트 LCD 사이니지 설계·시공",
        "serviceType": "스마트 LCD 사이니지 및 비디오월 설계 설치",
        "desc": "구미시청·보건소·대학·병원 등 현장의 삼성 스마트 LCD 사이니지·비디오월·DID 설계·설치. 안내용 화면부터 상황실 비디오월까지 (주)유승토탈솔루션이 시공합니다.",
        "lead": [
            "안내·홍보용 LCD 사이니지(DID)와 여러 화면을 이은 비디오월을 설계하고 설치합니다.",
            "전국 현장까지 시공합니다.",
            "공공기관·학교·병원·교회·매장·상황실을 운영하는 기관과 기업 담당자를 위한 서비스입니다.",
        ],
        "products_intro": "아래는 현재 홈페이지에 소개된 취급 제품·구성입니다. 모델은 설치 환경과 운영 목적에 맞춰 상담 후 정합니다.",
        "products": [
            ("단독형 디지털 사이니지", "로비·매장·복도의 초대형 안내 화면."),
            ("멀티 디스플레이 비디오월", "관제실·상황실·전시 공간의 통합 모니터링과 대형 영상 연출."),
            ("전자칠판·실외형 디스플레이", "교육 공간과 옥외 환경에 맞춘 구성."),
            ("인도어 / 아웃도어 환경 상담", "설치 장소의 밝기와 환경에 맞는 제품을 상담합니다."),
            ("세로형·가로형 배치", "공간 성격에 맞춰 화면 방향과 설치 위치를 나눠 구성한 사례가 있습니다."),
            ("운영 솔루션 연계", "여러 화면의 콘텐츠를 한 곳에서 관리하는 구성은 사이니지 솔루션 페이지를 참고하세요."),
        ],
        "process": [
            ("현장 답사", "설치 위치의 벽면 마감, 조명, 전원·신호 경로와 보는 거리를 확인합니다."),
            ("설계·견적", "화면 크기와 개수, 배치와 운영 방식을 정해 견적서를 드립니다."),
            ("시공", "브래킷과 배선을 정리해 설치하고 화면 출력과 연결을 확인합니다."),
            ("사후관리", "사용 안내와 유지관리 상담을 지원합니다."),
        ],
        "faq": [
            ("디지털 사이니지 설치 비용은 얼마인가요?",
             "화면 크기와 개수, 설치 방식, 콘텐츠 운영 방식에 따라 달라서 일률적인 가격을 안내하기 어렵습니다. 현장 답사 후 견적을 드립니다.", COST_FAQ_NOTE),
            ("사이니지와 비디오월은 어떻게 다른가요?",
             "단독형 사이니지는 로비·매장의 초대형 화면이고, 비디오월은 관제실·상황실처럼 여러 화면을 이어 통합 모니터링에 쓰는 구성입니다. 전자칠판·실외형은 교육 공간과 옥외 광고에 쓰입니다.", ""),
            ("공공기관이나 학교 납품 경험이 있나요?",
             "구미시청 DID와 안전재난과 상황실, 구미시보건소 DID, 경운대학교 DID, 폴리텍대학 구미캠퍼스 사이니지 등 공공기관·교육 시설 시공사례가 있습니다.", ""),
            ("여러 대의 화면 콘텐츠를 한 곳에서 관리할 수 있나요?",
             "가능합니다. 폴리텍대학 구미캠퍼스는 사이니지 설치와 함께 MagicINFO 기반 운영 환경을 구축했습니다. 자세한 내용은 사이니지 솔루션 페이지를 참고하세요.", ""),
            ("서비스 지역은 어디까지인가요?", COMMON_AREA, ""),
            ("설치 후 관리는 어떻게 되나요?",
             "설치 후 사용 안내와 유지관리 상담을 제공합니다. 보증 기간은 제품과 계약에 따라 안내합니다.", WARRANTY_NOTE),
        ],
    },
    "signage-solution": {
        "title": "사이니지 솔루션(VXT) 설계·구축 | 유승토탈솔루션",
        "h1": "사이니지 솔루션(VXT) 설계·구축",
        "eyebrow": "SAMSUNG VXT · CLOUD CMS",
        "service": "디지털 사이니지 운영 솔루션 설계·구축",
        "serviceType": "디지털 사이니지 콘텐츠 제작·배포·원격 관리 솔루션",
        "desc": "사업장의 삼성 VXT 등 사이니지 콘텐츠 제작·예약 배포·원격 관리 솔루션 설계·구축. 여러 화면 운영을 한 곳에서 (주)유승토탈솔루션이 구성합니다.",
        "lead": [
            "삼성 VXT 등으로 사이니지 콘텐츠를 만들고, 화면별로 배포하고, 원격으로 관리하는 운영 환경을 구성합니다.",
            "전국 현장의 사이니지 운영을 지원합니다.",
            "여러 화면이나 여러 지점의 사이니지를 운영하는 학교·기업·매장·기관 담당자를 위한 서비스입니다.",
        ],
        "products_intro": "아래는 현재 홈페이지와 시공사례에 소개된 구성입니다. 지원 기능은 디스플레이 모델과 라이선스에 따라 다릅니다.",
        "products": [
            ("VXT Canvas 콘텐츠 제작", "템플릿과 이미지, 텍스트로 공간에 맞는 안내·홍보 콘텐츠를 만듭니다."),
            ("예약 배포", "콘텐츠를 화면별로 편성해 정해진 시간에 배포합니다."),
            ("원격 관리", "여러 지점의 사이니지 운영을 한 곳에서 관리합니다."),
            ("디바이스 통합 운영", "여러 디스플레이를 하나의 운영 환경으로 묶는 구성."),
            ("MagicINFO 기반 운영 환경", "폴리텍대학 구미캠퍼스에 구축한 사이니지 운영 솔루션."),
            ("기존 장비 확인 상담", "기존 장비와 운영 환경을 확인해 적합한 구성을 안내합니다."),
        ],
        "process": [
            ("현장·운영 파악", "화면 수와 위치, 기존 장비, 콘텐츠를 만들고 올리는 담당자와 방식을 확인합니다."),
            ("솔루션 설계·견적", "운영 목적에 맞는 솔루션과 라이선스, 구성을 정해 견적서를 드립니다."),
            ("구축", "화면 설치와 운영 환경 설정, 콘텐츠 편성 방법 안내까지 진행합니다."),
            ("사후관리", "운영 중 문의와 유지관리 상담을 지원합니다."),
        ],
        "faq": [
            ("사이니지 솔루션 구축 비용은 얼마인가요?",
             "화면 수, 필요한 기능, 라이선스 구성에 따라 달라서 일률적인 가격을 안내하기 어렵습니다. 현장 답사와 운영 환경 확인 후 견적을 드립니다.", COST_FAQ_NOTE + "<!-- 대표 확인 필요: 라이선스 비용 -->"),
            ("삼성 VXT로 무엇을 할 수 있나요?",
             "VXT Canvas로 콘텐츠를 만들고, 화면별로 예약 배포하고, 원격으로 관리할 수 있습니다. 여러 지점의 사이니지 운영을 한 곳에 모으는 용도입니다.", ""),
            ("기존에 설치한 화면에도 적용할 수 있나요?",
             "지원 기능은 디스플레이 모델과 라이선스에 따라 다릅니다. 기존 장비와 운영 환경을 확인한 뒤 적합한 구성을 안내합니다.", ""),
            ("구축 사례가 있나요?",
             "폴리텍대학 구미캠퍼스에 사이니지 납품·설치와 함께 MagicINFO 기반 콘텐츠 운영 환경을 구축했습니다. 담당자가 한 화면에서 편성과 배포를 관리합니다.", ""),
            ("서비스 지역은 어디까지인가요?", COMMON_AREA, ""),
            ("구축 후 운영 교육이나 관리도 해주나요?",
             "운영 방법 안내와 유지관리 상담을 제공합니다. 교육 범위와 보증 조건은 계약에 따라 안내합니다.", "<!-- 대표 확인 필요: 운영 교육·보증 범위 -->"),
        ],
    },
    "appliances": {
        "title": "기업용 가전·TV 공급·납품 | 유승토탈솔루션",
        "h1": "기업용 가전·TV 공급·납품",
        "eyebrow": "BUSINESS APPLIANCES & TV",
        "service": "기업용 가전·TV 공급·납품",
        "serviceType": "삼성 기업용 가전 및 TV 공급·납품",
        "desc": "요양원·병원·호텔·사무실·공장의 삼성 TV(Micro RGB TV 포함)와 주방·생활 가전 공급·납품 설치. 일괄 납품 상담부터 사후관리까지 (주)유승토탈솔루션이 맡습니다.",
        "lead": [
            "삼성 TV(Micro RGB TV 포함)와 주방·생활 가전을 사업장 규모에 맞춰 공급하고 설치합니다.",
            "전국 현장에 납품합니다.",
            "요양원·병원·호텔·연수원·사무실·공장 등 여러 공간에 가전을 한꺼번에 들이는 기업과 기관 담당자를 위한 서비스입니다.",
        ],
        "products_intro": "아래는 현재 홈페이지와 시공사례에 소개된 납품 품목입니다. 모델은 공간과 예산에 맞춰 상담 후 정합니다.",
        "products": [
            ("삼성 Micro RGB TV", "RGB 백라이트와 정밀한 컬러 표현을 갖춘 대화면 TV. 라운지·비즈니스 공간용 도입 상담."),
            ("호텔 TV·비즈니스 TV", "객실과 사업장에 어울리는 디스플레이. 객실 및 사업장 일괄 납품 상담."),
            ("대형 TV", "요양원·연수원 공용 생활 공간의 대화면 TV 납품·설치."),
            ("병상 TV", "구미강동병원 투석실처럼 병상별 시청 환경을 위한 TV."),
            ("주방·생활 가전", "요양 시설과 사업장의 주방·생활 가전 납품."),
            ("공용 공간 가전 구성", "공장 공용 공간의 디스플레이·가전 배치 구성."),
        ],
        "process": [
            ("현장 확인", "납품 공간과 수량, 설치 조건, 사용 목적을 확인합니다."),
            ("제안·견적", "공간과 예산에 맞는 제품을 정해 견적서를 드립니다."),
            ("납품·설치", "일정에 맞춰 납품하고 설치해 정상 작동을 확인합니다."),
            ("사후관리", "사용 안내와 문의 상담을 이어서 지원합니다."),
        ],
        "faq": [
            ("기업용 가전·TV 납품 가격은 어떻게 되나요?",
             "제품 종류와 수량, 설치 조건에 따라 달라서 일률적인 가격을 안내하기 어렵습니다. 현장 확인 후 견적을 드립니다.", COST_FAQ_NOTE + "<!-- 대표 확인 필요: 대량 납품 단가 -->"),
            ("어떤 제품을 납품하나요?",
             "TV(대형 TV, 병상 TV, 객실 TV, Micro RGB TV)와 주방·생활 가전을 납품한 사례가 있습니다. 원하는 품목은 상담 때 말씀해 주세요.", ""),
            ("객실이나 여러 공간에 한꺼번에 납품할 수 있나요?",
             "가능합니다. 객실 및 사업장 일괄 납품을 상담하며, 호텔제이스처럼 객실 TV와 냉난방, 공용 공간 가전을 함께 구성한 사례가 있습니다.", ""),
            ("설치까지 해주나요?",
             "납품 후 설치까지 진행합니다. 조아요양원, 구미강동병원 등에서 납품·설치한 사례가 있습니다.", ""),
            ("Micro RGB TV의 AI 기능은 모든 모델에서 쓸 수 있나요?",
             "지원 기능과 이용 조건은 모델·지역·언어·콘텐츠에 따라 다르고, 일부 AI 기능은 네트워크 연결과 계정이 필요할 수 있습니다. 도입 상담 때 해당 모델의 사양을 확인해 드립니다.", ""),
            ("서비스 지역은 어디까지인가요?", COMMON_AREA, ""),
        ],
    },
    # Flip Pro 전자칠판: 전용 상세 페이지(build_flip_pro). 기능 문구·사양·이미지는 scripts/flip-pro-data.json
    # (삼성전자 공식 제품 페이지 4개 모델에서 수집한 원문). 가격·지역 한정 표현 없음.
    "flip-pro": {
        "title": "삼성 Flip Pro 전자칠판(WMFX) 55·65·75·85형 전 모델 사양 | 유승토탈솔루션",
        "h1": "Flip Pro 전자칠판",
        "service": "삼성 Flip Pro 전자칠판 도입 상담·설치",
        "serviceType": "회의실·교육 공간용 삼성 전자칠판 공급·설치",
        "desc": "삼성 Flip Pro 전자칠판(WMFX) 55·65·75·85형(138.7~214.7cm) 전 모델의 기능과 사양. 26ms 펜 반응, 최대 9대 무선 화면 공유, 삼성 Knox 보안. 도입 상담 (주)유승토탈솔루션 054-472-6678.",
        "image": "assets/flip-pro/f75-01.webp",
        "process": [
            ("도입 상담", "사용할 공간과 인원, 회의·수업 방식,\n필요한 크기를 확인합니다."),
            ("현장 확인·견적", "설치 위치의 벽면·전원·네트워크를 확인하고\n견적을 드립니다."),
            ("납품·설치", "설치 방식에 맞춰 납품하고\n화면·터치·연결을 확인합니다."),
            ("사용 안내", "판서와 화면 공유 등\n기본 사용법을 안내합니다."),
        ],
        "faq": [
            ("Flip Pro 전자칠판 가격은 얼마인가요?",
             "크기와 수량, 설치 방식, 함께 쓰는 구성에 따라 달라서 이 페이지에는 가격을 적지 않습니다. 상담 후 견적을 드립니다.", COST_FAQ_NOTE),
            ("어떤 크기와 모델이 있나요?",
             "138.7cm(55형) LH55WMFWBGCXKR, 163.9cm(65형) LH65WMFWBGCXKR, 189.3cm(75형) LH75WMFWLGCXKR, 214.7cm(85형) LH85WMFWLGCXKR 네 가지입니다. 페이지 위쪽에서 사이즈나 모델을 고르면 이미지와 전체 사양이 해당 모델로 바뀝니다.", ""),
            ("화면을 세로로 돌려 쓸 수 있나요?",
             "회전형 디자인은 LH55WMFWBGCXKR, LH65WMFWBGCXKR 모델에 한해 적용됩니다. 필기·마인드맵은 세로 모드, 프레젠테이션·그룹 토론은 가로 모드로 전환해 쓸 수 있습니다.", ""),
            ("OPS 슬롯은 모든 모델에 있나요?",
             "OPS 슬롯은 LH75WMFWLGCXKR, LH85WMFWLGCXKR 모델에 한해 적용되며, OPS 모듈은 별도 구매가 필요합니다.", ""),
            ("노트북이나 스마트폰 화면을 띄울 수 있나요?",
             "스마트뷰+로 Windows·Android·iOS 기기 최대 9대의 화면을 무선으로 공유할 수 있고, 에어플레이 2로 iPhone·iPad·Mac 화면도 띄울 수 있습니다. 속도와 안정성은 네트워크 환경, 설정, 연결된 기기 수 등에 따라 달라질 수 있습니다.", ""),
            ("VXT나 SmartThings Pro가 기본으로 들어 있나요?",
             "아니요. 삼성 VXT와 SmartThings Pro는 별도로 판매되며, 기능 지원 여부는 지역에 따라 달라질 수 있습니다. VXT 운영은 사이니지 솔루션 페이지를 참고하세요.", ""),
            ("서비스 지역은 어디까지인가요?",
             "전국 어디서나 상담할 수 있습니다. 설치 일정은 현장 위치와 설치 조건을 확인한 뒤 상담 시 안내해 드립니다.", ""),
        ],
    },
    "mobile": {
        "title": "임직원 휴대폰 특판 안내(SKT 구미공단점) | 유승토탈솔루션",
        "h1": "임직원 휴대폰 특판 안내",
        "eyebrow": "MOBILE FOR BUSINESS",
        "service": "제휴기업 임직원 휴대폰 특판",
        "serviceType": "제휴기업 임직원 대상 SK텔레콤 휴대폰 특판",
        "desc": "제휴기업 임직원과 가족을 위한 SK텔레콤 휴대폰 특판 안내. 접속코드로 우리 회사 전용 추가지원금을 확인하세요. SKT 구미공단점 054-474-6679.",
        "lead": [
            "제휴기업 임직원과 가족에게 휴대폰 전용 추가지원금을 안내하는 SK텔레콤 특판입니다.",
            "기업을 방문해 상담합니다.",
            "제휴 기업의 임직원과 총무·복지 담당자를 위한 서비스입니다.",
        ],
        "products_intro": "임직원 혜택은 전용 사이트 skt.jb2b.co.kr 에서 확인합니다. 접속코드는 회사 게시판이나 담당자에게 안내받을 수 있습니다.",
        "products": [
            ("접속코드로 전용 금액 확인", "접속코드를 입력하면 우리 회사 전용 추가지원금과 월 납부금을 바로 확인할 수 있습니다."),
            ("휴대폰·요금제 선택", "사이트에서 원하는 휴대폰과 요금제를 고릅니다."),
            ("간편신청", "월 납부금을 확인한 뒤 간편하게 신청합니다."),
            ("기업 방문 특판 행사 상담", "도레이 임직원 SKT 행사처럼 기업 행사에 맞춰 상담 부스를 운영하는 방식을 상담합니다."),
        ],
        "process": [
            ("접속코드 입력", "회사 게시판이나 담당자에게 받은 접속코드를 입력합니다."),
            ("휴대폰·요금제 선택", "원하는 휴대폰과 요금제를 선택합니다."),
            ("월 납부금 확인·신청", "월 납부금을 확인하고 간편하게 신청합니다."),
            ("방문 행사 상담", "기업 방문 특판 행사가 필요하면 별도로 상담합니다."),
        ],
        "faq": [
            ("누가 이용할 수 있나요?",
             "제휴기업 임직원과 가족입니다. 접속코드를 입력하면 우리 회사가 제휴 대상인지와 전용 금액을 확인할 수 있습니다.", ""),
            ("접속코드는 어디서 받나요?",
             "회사 게시판이나 담당자에게 안내받을 수 있습니다. 모르시면 SKT 구미공단점으로 전화해 문의해 주세요.", ""),
            ("추가지원금은 얼마인가요?",
             "회사와 휴대폰, 요금제에 따라 달라서 이 페이지에는 금액을 적지 않습니다. 접속코드로 skt.jb2b.co.kr 에서 확인하실 수 있습니다.", "<!-- 대표 확인 필요: 지원금 안내 문구 -->"),
            ("우리 회사에 방문해서 상담해 줄 수 있나요?",
             "기업 방문 특판 행사를 상담합니다. 행사 장소와 일정, 부스 구성은 담당자와 협의해 정합니다.", ""),
            ("어디로 문의하나요?",
             "SKT 구미공단점 054-474-6679 또는 054-472-6677 로 전화해 주세요.", ""),
        ],
    },
}
CAT_ORDER = ["system-aircon", "led-display", "signage", "signage-solution", "appliances", "flip-pro", "mobile"]
SKT_PHONES = [("054-474-6679", "tel:0544746679"), ("054-472-6677", "tel:0544726677")]

# ---------------------------------------------------------------- 공용 조각
CSS_LINKS = (
    '<link rel="stylesheet" href="https://cdn.jsdelivr.net/gh/orioncactus/pretendard@v1.3.9/dist/web/variable/pretendardvariable-dynamic-subset.min.css">'
    f'<link rel="stylesheet" href="/styles.css?v={ASSET_V}"><link rel="stylesheet" href="/pages.css?v={ASSET_V}">'
)
HEAD_ICONS = (
    '<link rel="icon" href="/favicon.ico" sizes="48x48"><link rel="icon" href="/logo.svg" type="image/svg+xml">'
    '<link rel="apple-touch-icon" href="/assets/icons/apple-touch-icon.png"><link rel="manifest" href="/manifest.json">'
    '<meta name="application-name" content="유승토탈솔루션"><meta name="theme-color" content="#172b53">'
    '<link rel="preconnect" href="https://cdn.jsdelivr.net" crossorigin>'
)


def drop_links():
    return "".join(f'<a href="{PRODUCT_URL[k]}">{esc(PRODUCT_LABEL[k])}</a>' for k in CAT_ORDER + ["ehs"])


HEADER = (
    '<a class="skip" href="#main">본문 바로가기</a><header class="header" id="header"><div class="nav-wrap">'
    '<a class="brand" href="/" aria-label="(주)유승토탈솔루션 홈"><img src="/assets/company-logo.png" alt="" width="67" height="38"><span>(주)유승토탈솔루션</span><small>YUSEUNG TOTAL SOLUTION</small></a>'
    '<nav class="desktop-nav" aria-label="주 메뉴"><a href="/#about">회사소개</a><a href="/#biz">사업영역</a>'
    f'<div class="nav-drop"><a href="/#biz">제품</a><div class="nav-drop-menu">{drop_links()}</div></div>'
    '<a href="/cases/">시공사례</a><a href="/#videos">미디어</a></nav>'
    '<a href="/#contact" class="nav-contact">도입 상담 <span>↗</span></a>'
    '<button class="menu-toggle" aria-label="메뉴 열기" aria-expanded="false" aria-controls="mobile-nav"><span></span><span></span></button></div>'
    '<nav id="mobile-nav" class="mobile-nav" aria-label="모바일 메뉴" hidden><a href="/#about">회사소개</a><a href="/#biz">사업영역</a>'
    f'<details class="nav-products"><summary>제품</summary>{drop_links()}</details>'
    '<a href="/cases/">시공사례</a><a href="/#videos">미디어</a><a href="/#contact">도입 상담</a></nav></header>'
)
FOOTER = (
    '<footer class="footer"><div class="wrap"><div class="footer-top">'
    '<a class="brand" href="/"><img src="/assets/company-logo.png" alt="" width="67" height="38"><span>(주)유승토탈솔루션</span><small>YUSEUNG TOTAL SOLUTION</small></a>'
    '<div class="footer-nav"><a href="/#about">회사소개</a><a href="/#biz">사업영역</a><a href="/cases/">시공사례</a><a href="/#contact">상담문의</a></div>'
    '<a class="back-top" href="#main" aria-label="맨 위로">↑</a></div>'
    f'<nav class="footer-products" aria-label="품목별 안내">{drop_links()}</nav>'
    '<div class="footer-info"><p>(주)유승토탈솔루션 <span>대표이사 정규원</span><span>사업자등록번호 513-81-47397</span><span>통신판매업신고 2015-경북구미-0242</span></p>'
    f'<p>경북 구미시 1공단로 197-3 파라디아 상가 402호 <span>대표전화 <a href="{PHONE_TEL}">{PHONE}</a></span><span>이메일 <a href="mailto:{EMAIL}">{EMAIL}</a></span></p>'
    f'<p>{HOURS}</p></div>'
    '<div class="footer-bottom"><span>© 2026 YUSEUNG TOTAL SOLUTION. All rights reserved.</span><span>Yuseung Total Solution</span></div></div></footer>'
)


def ldjson(obj):
    return '<script type="application/ld+json">' + json.dumps(obj, ensure_ascii=False).replace("</", "<\\/") + "</script>"


def head(title, desc, url, image, og_type="website", ld=None):
    t, d = esc(title, quote=True), esc(desc, quote=True)
    img = image if image.startswith("http") else SITE + "/" + image.lstrip("/")
    return (
        '<!doctype html>\n<html lang="ko"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1">'
        f'<title>{esc(title)}</title><meta name="description" content="{d}"><link rel="canonical" href="{url}">'
        f'<meta property="og:site_name" content="(주)유승토탈솔루션"><meta property="og:title" content="{t}"><meta property="og:description" content="{d}">'
        f'<meta property="og:type" content="{og_type}"><meta property="og:locale" content="ko_KR"><meta property="og:url" content="{url}">'
        f'<meta property="og:image" content="{img}"><meta name="twitter:card" content="summary_large_image"><meta name="twitter:title" content="{t}">'
        f'<meta name="twitter:description" content="{d}"><meta name="twitter:image" content="{img}">'
        + HEAD_ICONS + "".join(ldjson(o) for o in (ld or [])) + CSS_LINKS
        + '<script src="/page.js" defer></script></head>'
    )


def breadcrumb_ld(items):
    return {
        "@context": "https://schema.org", "@type": "BreadcrumbList",
        "itemListElement": [
            {"@type": "ListItem", "position": i + 1, "name": n, "item": SITE + u} for i, (n, u) in enumerate(items)
        ],
    }


def breadcrumb_html(items):
    parts = []
    for i, (n, u) in enumerate(items):
        parts.append(esc(n) if i == len(items) - 1 else f'<a href="{u}">{esc(n)}</a>')
    return '<p class="breadcrumb">' + " / ".join(parts) + "</p>"


# ---------------------------------------------------------------- Flip Pro 전용 상세 페이지
# EHS 상세(ehs.html)와 같은 구성: 제품 갤러리 + 사이즈·모델 선택 + 기능 섹션 전체 + 모델별 전체 사양표.
# 기능 문구는 삼성 원문 그대로(<br>만 허용), 사양은 모델별 원문 값 그대로. 기본(스크립트 꺼짐) 상태는 75형.
FLIP_DIR = "assets/flip-pro"
FLIP_CSS = """
.flip-page{--fp-ink:#121820;--fp-muted:#59636f;--fp-blue:#143f78;--fp-line:#e0e5ea;--fp-soft:#f4f6f8}
.flip-page [hidden]{display:none!important}
html:has(.flip-page){scroll-padding-top:150px}
.fp-main{color:var(--fp-ink);letter-spacing:-.025em}
.fp-main h1,.fp-main h2,.fp-main h3,.fp-main p{margin:0}
.fp-main img{width:100%;height:auto}
.fp-main picture{display:block}
.fp-wrap{width:calc(100% - 112px);max-width:1320px;margin-inline:auto}
.fp-crumb{display:flex;gap:12px;max-width:1536px;margin:auto;padding:18px 24px;color:#6b737b;font-size:12px;line-height:1.3}
.fp-crumb span:last-child{color:#222}
.fp-pdp{max-width:1536px;width:calc(100% - 48px);margin:0 auto 40px;display:grid;grid-template-columns:1.35fr 1fr;min-height:640px;background:#f7f7f7;border-radius:24px;overflow:hidden}
.fp-gallery{position:relative;display:flex;align-items:center;min-width:0;min-height:640px;padding:38px 22px 90px 116px}
.fp-thumbs{position:absolute;left:22px;top:34px;display:flex;flex-direction:column;gap:8px;max-height:calc(100% - 60px);overflow:auto;padding:2px}
.fp-thumbs button{border:1px solid #dedfe2;background:#fff;width:78px;border-radius:12px;padding:5px;line-height:1.2;color:#636a73;flex-shrink:0}
.fp-thumbs button[aria-pressed=true]{border:2px solid #172b4d;color:#172b4d;padding:4px}
.fp-thumbs img{height:46px;object-fit:contain}
.fp-thumbs span{font-size:10px;display:block;margin-top:3px;word-break:keep-all}
.fp-gallery-main{border:0;background:transparent;padding:0;width:100%;min-width:0;cursor:zoom-in}
.fp-gallery-main img{height:490px;object-fit:contain}
.fp-zoom-open{position:absolute;left:calc(50% + 47px);bottom:35px;transform:translateX(-50%);display:flex;align-items:center;gap:10px;border:1px solid #d4d8dd;border-radius:100px;background:#fff;font-size:12px;font-weight:600;min-height:42px;padding:9px 20px;white-space:nowrap}
.fp-position{position:absolute;right:24px;bottom:44px;font-size:11px;color:#7c8791;letter-spacing:.08em}
.fp-summary{background:#fff;border:1px solid #f0f0f0;border-radius:24px;padding:48px 44px 36px;display:flex;flex-direction:column}
.fp-category{font-size:12px;color:#69737e;margin-bottom:14px}
.fp-pdp h1{font-size:35px;font-weight:750;letter-spacing:-.055em;line-height:1.25}
.fp-model{font-size:13px;color:#737d87;letter-spacing:.04em;margin-top:12px;min-height:22px}
.fp-options{background:#f6f7f8;border-radius:16px;margin-top:28px;padding:24px}
.fp-options fieldset{border:0;padding:0;margin:0 0 22px;min-width:0}
.fp-options fieldset:last-of-type{margin-bottom:0}
.fp-options legend{font-size:15px;font-weight:700;margin-bottom:12px;padding:0}
.fp-grid{display:grid;gap:8px;grid-template-columns:repeat(4,minmax(0,1fr))}
.fp-grid.models{grid-template-columns:repeat(2,minmax(0,1fr))}
.fp-grid button{min-width:0;min-height:54px;background:#fff;border:1px solid #d3d7dc;border-radius:7px;font-size:14px;color:#65717c;line-height:1.3;padding:6px 4px}
.fp-grid button b{display:block;font-size:14px}
.fp-grid button small{display:block;font-size:11px;margin-top:2px}
.fp-grid.models button{font-size:12px;letter-spacing:.02em;min-height:46px}
.fp-grid button[aria-pressed=true]{border:1.5px solid #143f78;color:#132c4e;font-weight:700;box-shadow:0 0 0 1px #143f7810}
.fp-facts{margin:18px 0 0;font-size:13px}
.fp-facts div{display:flex;justify-content:space-between;gap:16px;border-bottom:1px solid var(--fp-line);padding:10px 0}
.fp-facts dt{color:#69727d}
.fp-facts dd{margin:0;font-weight:600;text-align:right}
.fp-recap{display:flex;justify-content:space-between;gap:20px;font-size:12px;padding:16px 0 15px;color:#717d89}
.fp-recap b{font-size:13px;color:#253546}
.fp-quote{align-self:center;min-width:208px;min-height:51px;background:#121820;color:#fff;border-radius:100px;font-size:15px;font-weight:650;display:inline-flex;align-items:center;justify-content:center;padding:12px 28px}
.fp-quote:hover{background:#234771}
.fp-quote-caption{font-size:11px;text-align:center;color:#6d7882;line-height:1.8;margin-top:14px}
.fp-nav{position:sticky;top:80px;z-index:20;background:#fffffff5;backdrop-filter:blur(16px);border-block:1px solid var(--fp-line)}
.fp-nav-inner{display:flex;align-items:center;justify-content:space-between;gap:24px;width:calc(100% - 112px);max-width:1440px;margin:auto;min-height:66px}
.fp-nav-name{font-size:17px;font-weight:750;letter-spacing:-.04em}
.fp-nav nav{display:flex;align-self:stretch;gap:32px}
.fp-nav nav a{position:relative;display:flex;align-items:center;font-size:14px;font-weight:600;color:#59636c;white-space:nowrap}
.fp-nav nav a.active{color:var(--fp-ink)}
.fp-nav nav a.active:after{content:'';position:absolute;bottom:0;height:3px;background:var(--fp-ink);width:100%}
.fp-nav-consult{font-size:14px;font-weight:700}
.fp-feature{padding:96px 0 72px}
.fp-feature.soft{background:var(--fp-soft)}
.fp-heading{text-align:center;max-width:1000px;margin:0 auto 44px}
.fp-eyebrow{font-size:11px;letter-spacing:.14em;font-weight:700;color:#68747f;margin-bottom:18px}
.fp-main h2{font-size:clamp(34px,3.4vw,52px);font-weight:750;line-height:1.2;letter-spacing:-.055em}
.fp-sub{font-size:19px;font-weight:650;color:var(--fp-blue);margin-top:18px}
.fp-lead{color:#59636c;line-height:1.8;font-size:17px;margin-top:20px}
.fp-feature picture,.fp-feature video{border-radius:4px;overflow:hidden}
.fp-feature video{display:block;width:100%;height:auto;background:#fff}
.fp-footnote{font-size:12px;color:#69727c;line-height:1.8;margin-top:16px}
.fp-split{display:grid;grid-template-columns:1fr 1fr;gap:64px;align-items:center}
.fp-split .fp-heading{text-align:left;margin:0}
.fp-slides{display:grid;gap:56px}
.fp-slide{display:grid;grid-template-columns:1.1fr 1fr;gap:56px;align-items:center;border-top:1px solid var(--fp-line);padding-top:48px}
.fp-slide:first-child{border-top:0;padding-top:0}
.fp-slide h3{font-size:30px;font-weight:720;line-height:1.3;letter-spacing:-.05em}
.fp-slide .fp-sub{font-size:16px;margin-top:12px}
.fp-slide .fp-lead{font-size:15px;margin-top:16px}
.fp-model-note{display:inline-block;font-size:12px;font-weight:600;color:#143f78;background:#e8eef6;border-radius:100px;padding:4px 12px;margin-top:16px}
.fp-specs{background:#f5f6f8;padding:84px 0 88px}
.fp-spec-heading{display:flex;justify-content:space-between;align-items:end;gap:24px;margin-bottom:30px}
.fp-spec-select{display:flex;align-items:center;gap:10px;font-size:12px;flex-wrap:wrap}
.fp-spec-select select{width:auto;min-width:180px;font:inherit;font-size:14px;padding:10px 30px 10px 14px;border:1px solid #ccd4dc;background:#fff;border-radius:6px;min-height:44px}
.fp-spec-bar{display:flex;justify-content:space-between;align-items:center;gap:20px;padding:22px 0;border-block:1px solid #b8c2cc;font-size:13px;margin-bottom:6px}
.fp-spec-bar strong{font-size:19px;font-weight:650;letter-spacing:.01em}
.fp-spec-bar span{color:#6b7680}
.fp-spec-group{display:grid;grid-template-columns:220px 1fr;padding-block:26px;border-bottom:1px solid #d8dfe5;gap:30px}
.fp-spec-group h3{font-size:18px;line-height:1.5}
.fp-spec-rows{margin:0;min-width:0}
.fp-spec-row{display:grid;grid-template-columns:minmax(180px,.9fr) 1fr;gap:25px;padding:10px 0;font-size:14px;line-height:1.7}
.fp-spec-row:first-child{padding-top:0}
.fp-spec-row:last-child{padding-bottom:0}
.fp-spec-row dt{color:#6b7782}
.fp-spec-row dd{margin:0;color:#253341;font-weight:550;overflow-wrap:anywhere}
.fp-spec-source{margin-top:24px}
.fp-spec-source a,.fp-source a{text-decoration:underline}
.fp-guide{padding:96px 0}
.fp-guide .fp-heading,.fp-faq .fp-heading{text-align:left;max-width:none}
.fp-steps{display:grid;grid-template-columns:repeat(4,1fr);gap:40px;margin-top:8px}
.fp-steps article{border-top:1px solid #a9b4c0;padding-top:20px}
.fp-steps article>span{font-size:12px;font-weight:700;letter-spacing:.1em;color:#617082}
.fp-steps h3{font-size:22px;margin-top:24px;font-weight:700}
.fp-steps p{font-size:15px;line-height:1.85;color:#5b6773;margin-top:14px}
.fp-faq{padding:0 0 96px}
.fp-faq-list{border-top:1px solid #1a2632}
.fp-faq details{border-bottom:1px solid var(--fp-line)}
.fp-faq summary{cursor:pointer;list-style:none;display:flex;align-items:center;justify-content:space-between;gap:24px;padding:24px 0;font-weight:600;font-size:18px;line-height:1.6}
.fp-faq summary::-webkit-details-marker{display:none}
.fp-faq summary>span{font-size:25px;font-weight:400;line-height:1;width:25px;text-align:center;flex-shrink:0;transition:transform .2s}
.fp-faq details[open]>summary>span{transform:rotate(45deg)}
.fp-faq details p{font-size:15px;color:#59636c;line-height:1.9;max-width:1050px;padding:0 40px 26px 0}
.fp-consult{background:#122d4b;color:#fff;padding-block:84px}
.fp-consult-inner{display:flex;justify-content:space-between;gap:64px;align-items:center}
.fp-consult .fp-eyebrow{color:#aabed4}
.fp-consult p.fp-consult-text{margin-top:24px;color:#c3cfdc;font-size:16px;line-height:1.9}
.fp-consult-actions{display:flex;flex-direction:column;align-items:center;min-width:270px}
.fp-consult-actions .fp-light{background:#fff;color:#122d4b;min-width:260px;min-height:52px;border-radius:100px;display:inline-flex;align-items:center;justify-content:center;font-weight:650;font-size:15px}
.fp-phone{font-size:29px;font-weight:650;margin-top:24px;line-height:1.4}
.fp-consult-actions>span{color:#afbed0;font-size:12px;margin-top:6px}
.fp-source{padding-block:28px;color:#7a838d;font-size:11px;line-height:1.9}
.fp-source p+p{margin-top:6px}
#fp-dialog{width:calc(100% - 48px);max-width:1280px;max-height:93vh;padding:0;border:0;border-radius:16px;background:#f7f7f7;box-shadow:0 25px 80px #0005}
#fp-dialog::backdrop{background:#101820a8}
.fp-zoom-top{padding:16px 24px;display:flex;justify-content:space-between;align-items:center;background:#fff;gap:20px}
.fp-zoom-top p{font-size:14px;font-weight:600}
.fp-zoom-top button,.fp-zoom-bottom button{border:1px solid #ccd3da;background:#fff;border-radius:100px;font-size:12px;padding:10px 18px;min-height:44px}
.fp-zoom-canvas{height:min(68vh,760px);padding:12px 30px}
.fp-zoom-canvas img{width:100%;height:100%;object-fit:contain}
.fp-zoom-bottom{display:flex;align-items:center;justify-content:center;gap:40px;padding:12px 20px 22px;font-size:12px}
@media(max-width:1100px){.fp-wrap,.fp-nav-inner{width:calc(100% - 64px)}.fp-pdp{grid-template-columns:1.2fr 1fr;width:calc(100% - 32px);min-height:590px}.fp-gallery{padding-left:91px;min-height:590px}.fp-thumbs{left:12px}.fp-thumbs button{width:66px}.fp-thumbs img{height:40px}.fp-gallery-main img{height:400px}.fp-summary{padding:36px 26px 28px}.fp-pdp h1{font-size:29px}.fp-options{padding:18px}.fp-nav nav{gap:22px}.fp-spec-group{grid-template-columns:160px 1fr;gap:20px}.fp-split,.fp-slide{gap:36px}.fp-steps{grid-template-columns:repeat(2,1fr)}}
@media(max-width:900px){.fp-pdp{grid-template-columns:1fr}.fp-gallery{padding:24px 16px 150px;min-height:520px}.fp-gallery-main img{height:340px}.fp-thumbs{left:16px;right:16px;top:auto;bottom:62px;flex-direction:row;justify-content:flex-start;max-height:none;overflow-x:auto}.fp-thumbs button{width:62px}.fp-zoom-open{bottom:12px;left:50%;min-height:38px;font-size:11px}.fp-position{display:none}}
@media(max-width:800px){.fp-nav{top:72px}.fp-nav-name{display:none}.fp-spec-group{grid-template-columns:1fr;gap:16px}.fp-spec-row{grid-template-columns:1fr 1.1fr}.fp-split,.fp-slide{grid-template-columns:1fr}.fp-split .fp-heading{text-align:center}}
@media(max-width:700px){html:has(.flip-page){scroll-padding-top:130px}.fp-wrap,.fp-nav-inner{width:calc(100% - 40px)}.fp-crumb{padding:12px 20px;font-size:11px}.fp-pdp{width:100%;border-radius:0;margin-bottom:0}.fp-gallery{padding:16px 16px 140px;min-height:400px}.fp-gallery-main img{height:260px}.fp-summary{border-radius:0;padding:30px 20px 32px;border:0;border-top:1px solid #e7ebee}.fp-pdp h1{font-size:28px}.fp-grid{grid-template-columns:repeat(2,minmax(0,1fr))}.fp-quote{width:100%}.fp-nav-inner{min-height:56px;gap:12px}.fp-nav nav{gap:0;flex:1;justify-content:space-between}.fp-nav nav a{font-size:12px;padding:14px 0}.fp-nav-consult{display:none}.fp-feature{padding:60px 0 40px}.fp-heading{margin-bottom:26px}.fp-main h2{font-size:clamp(26px,7.4vw,36px)}.fp-sub{font-size:16px;margin-top:14px}.fp-lead{font-size:14px;line-height:1.85;margin-top:14px}.fp-lead br{display:none}.fp-footnote{font-size:10px}.fp-slides{gap:40px}.fp-slide{gap:22px;padding-top:36px}.fp-slide h3{font-size:23px}.fp-specs{padding:56px 0}.fp-spec-heading{display:block}.fp-spec-select{margin-top:20px;display:grid;grid-template-columns:auto 1fr;align-items:center}.fp-spec-select select{width:100%;min-width:0}.fp-spec-bar{align-items:flex-start;padding:18px 0}.fp-spec-bar strong{font-size:15px}.fp-spec-bar span{font-size:11px;text-align:right}.fp-spec-group{padding-block:22px}.fp-spec-group h3{font-size:17px}.fp-spec-row{font-size:12px;gap:14px}.fp-guide{padding:60px 0}.fp-steps{grid-template-columns:1fr;gap:24px}.fp-steps h3{margin-top:12px;font-size:20px}.fp-steps p br{display:none}.fp-faq{padding-bottom:60px}.fp-faq summary{font-size:15px;padding:20px 0}.fp-faq details p{font-size:13px;padding-right:8px}.fp-consult{padding-block:56px}.fp-consult-inner{flex-direction:column;align-items:flex-start;gap:32px}.fp-consult-actions{align-items:flex-start;width:100%}.fp-consult-actions .fp-light{width:100%;min-width:0}.fp-source{font-size:10px}#fp-dialog{width:calc(100% - 20px)}.fp-zoom-canvas{height:53vh;padding:0 5px}.fp-zoom-bottom{gap:16px}}
@media(max-width:560px){.fp-nav{top:66px}}
@media(prefers-reduced-motion:reduce){.fp-faq summary>span{transition:none}}
"""

FLIP_JS = r"""
(function(){'use strict';
var D=JSON.parse(document.getElementById('fp-data').textContent),M=D.models,base='/assets/flip-pro/';
var cur=null,view=0;
var $=function(s){return document.querySelector(s)},$$=function(s){return Array.prototype.slice.call(document.querySelectorAll(s))};
var esc=function(v){return String(v).replace(/[&<>"']/g,function(c){return{'&':'&amp;','<':'&lt;','>':'&gt;','"':'&quot;',"'":'&#39;'}[c]})};
function label(m,i){return m.gallery[i][1].replace(/^Flip Pro 전자칠판\s*\d+인치\s*/,'')||('이미지 '+(i+1))}
function pad(n){return String(n).padStart(2,'0')}
function drawGallery(){var g=cur.gallery,it=g[view],img=$('#fp-gallery-image');img.src=base+it[0];img.alt=it[1];img.width=it[2];img.height=it[3];
 $$('#fp-thumbs button').forEach(function(b,i){b.setAttribute('aria-pressed',String(i===view))});
 var pos=pad(view+1)+' / '+pad(g.length);$('#fp-position').textContent=pos;$('#fp-zoom-count').textContent=pos;
 var z=$('#fp-zoom-image');z.src=img.src;z.alt=it[1];$('#fp-zoom-title').textContent=cur.model+' · '+label(cur,view)}
function buildThumbs(){$('#fp-thumbs').innerHTML=cur.gallery.map(function(it,i){return '<button type="button" aria-pressed="false" aria-label="'+esc(label(cur,i))+' 보기"><img src="'+base+it[0]+'" alt="" width="'+it[2]+'" height="'+it[3]+'"><span>'+esc(label(cur,i))+'</span></button>'}).join('');
 $$('#fp-thumbs button').forEach(function(b,i){b.onclick=function(){view=i;drawGallery()};b.onkeydown=function(e){var n=cur.gallery.length;if(['ArrowLeft','ArrowRight','ArrowUp','ArrowDown'].indexOf(e.key)>-1){e.preventDefault();view=(view+(e.key==='ArrowRight'||e.key==='ArrowDown'?1:n-1))%n;drawGallery();$$('#fp-thumbs button')[view].focus()}}})}
function specHTML(m){return m.specs.map(function(g){return '<section class="fp-spec-group"><h3>'+esc(g[0])+'</h3><dl class="fp-spec-rows">'+g[1].map(function(r){return '<div class="fp-spec-row"><dt>'+esc(r[0])+'</dt><dd>'+esc(r[1]).replace(/\n/g,'<br>')+'</dd></div>'}).join('')+'</dl></section>'}).join('')}
function count(m){return m.specs.reduce(function(a,g){return a+g[1].length},0)}
function find(m,k){for(var i=0;i<m.specs.length;i++)for(var j=0;j<m.specs[i][1].length;j++)if(m.specs[i][1][j][0]===k)return m.specs[i][1][j][1];return '—'}
function swapGroup(g){
 $$('[data-groups]').forEach(function(el){var on=el.getAttribute('data-groups').split(' ').indexOf(g)>-1;el.hidden=!on;var v=el.querySelector('video');if(v){if(on){v.preload='auto';var p=v.play();if(p&&p.catch)p.catch(function(){})}else v.pause()}});
 $$('picture[data-a]').forEach(function(p){var d=p.getAttribute(g==='A'?'data-a':'data-b').split('|'),img=p.querySelector('img');p.querySelector('source').srcset=base+d[1];img.src=base+d[0];img.width=+d[2];img.height=+d[3];var alt=p.getAttribute(g==='A'?'data-alt-a':'data-alt-b');if(alt!==null)img.alt=alt})}
function select(code,push){var m=M.filter(function(x){return x.model===code})[0];if(!m)return;var changed=!cur||cur.model!==m.model;cur=m;if(changed){view=0;buildThumbs()}
 var size=m.cm+' ('+m.inch+'인치)';
 $('#fp-selected-model').textContent=m.model;$('#fp-recap').textContent=size+' · '+m.model;
 $$('[data-size]').forEach(function(b){b.setAttribute('aria-pressed',String(+b.getAttribute('data-size')===m.inch))});
 $$('[data-model]').forEach(function(b){b.setAttribute('aria-pressed',String(b.getAttribute('data-model')===m.model))});
 $('#fp-spec-size').value=String(m.inch);$('#fp-spec-model').value=m.model;
 $$('[data-fact]').forEach(function(dd){dd.textContent=find(m,dd.getAttribute('data-fact'))});
 $('#fp-spec-name').textContent=m.model;$('#fp-spec-label').textContent=size+' · 사양 '+count(m)+'개 항목';
 $('#fp-spec-content').innerHTML=specHTML(m);$('#fp-spec-link').href=m.url;$('#fp-nav-model').textContent='Flip Pro 전자칠판 · '+m.model;
 swapGroup(m.group);drawGallery();
 if(push){var u=new URL(location.href);u.searchParams.set('model',m.model);history.replaceState(null,'',u.pathname+u.search+u.hash)}}
function bySize(s){var m=M.filter(function(x){return x.inch===+s})[0];if(m)select(m.model,true)}
$$('[data-size]').forEach(function(b){b.onclick=function(){bySize(b.getAttribute('data-size'))}});
$$('[data-model]').forEach(function(b){b.onclick=function(){select(b.getAttribute('data-model'),true)}});
$('#fp-spec-size').onchange=function(e){bySize(e.target.value)};$('#fp-spec-model').onchange=function(e){select(e.target.value,true)};
var dlg=$('#fp-dialog'),trig=null;function openZoom(e){trig=e.currentTarget;drawGallery();if(dlg.showModal)dlg.showModal()}
$('#fp-gallery-main').onclick=openZoom;$('#fp-zoom-open').onclick=openZoom;$('#fp-zoom-close').onclick=function(){dlg.close()};
dlg.addEventListener('close',function(){if(trig)trig.focus({preventScroll:true})});
function step(d){var n=cur.gallery.length;view=(view+d+n)%n;drawGallery()}
$('#fp-zoom-prev').onclick=function(){step(-1)};$('#fp-zoom-next').onclick=function(){step(1)};
dlg.addEventListener('keydown',function(e){if(e.key==='ArrowLeft'||e.key==='ArrowRight'){e.preventDefault();step(e.key==='ArrowRight'?1:-1)}});
dlg.addEventListener('click',function(e){if(e.target===dlg)dlg.close()});
var q=new URLSearchParams(location.search).get('model')||(location.hash.match(/model=([A-Z0-9]+)/)||[])[1];
var start=M.filter(function(x){return x.model===q})[0]?q:D.default;cur=null;select(start,false);
var links=$$('.fp-nav nav a'),secs=links.map(function(a){return document.querySelector(a.getAttribute('href'))}),tick=false;
function nav(){var act=0;secs.forEach(function(s,i){if(s&&s.getBoundingClientRect().top<170)act=i});links.forEach(function(a,i){a.classList.toggle('active',i===act);if(i===act)a.setAttribute('aria-current','location');else a.removeAttribute('aria-current')});tick=false}
window.addEventListener('scroll',function(){if(!tick){requestAnimationFrame(nav);tick=true}},{passive:true});nav();
})();
"""


def br_html(s):
    """삼성 원문 문구: 줄바꿈 <br> 만 살리고 나머지는 모두 이스케이프"""
    out = esc(s).replace("&lt;br&gt;", "<br>").replace("&lt;br/&gt;", "<br>").replace("&lt;br /&gt;", "<br>")
    assert "&lt;" not in out, s
    return out.replace("  ", " ").strip()


def flip_spec_html(m):
    return "".join(
        f'<section class="fp-spec-group"><h3>{esc(g)}</h3><dl class="fp-spec-rows">'
        + "".join(f'<div class="fp-spec-row"><dt>{esc(k)}</dt><dd>{esc(v).replace(chr(10), "<br>")}</dd></div>' for k, v in rows)
        + "</dl></section>"
        for g, rows in m["specs"]
    )


def flip_picture(var_b, var_a, alt_b, alt_a):
    """기본은 75·85(B) 이미지. 55·65(A) 이미지가 다르면 data-a 로 바꿔 끼운다."""
    pc, mo = var_b["pc"], var_b["mo"]
    attrs = ""
    if var_a and (var_a["pc"][0] != pc[0] or var_a["mo"][0] != mo[0] or alt_a != alt_b):
        a_pc, a_mo = var_a["pc"], var_a["mo"]
        attrs = (f' data-a="{a_pc[0]}|{a_mo[0]}|{a_pc[1]}|{a_pc[2]}" data-b="{pc[0]}|{mo[0]}|{pc[1]}|{pc[2]}"')
        if alt_a != alt_b:
            attrs += f' data-alt-a="{esc(alt_a, quote=True)}" data-alt-b="{esc(alt_b, quote=True)}"'
    return (
        f'<picture{attrs}><source media="(max-width:700px)" srcset="/{FLIP_DIR}/{mo[0]}">'
        f'<img src="/{FLIP_DIR}/{pc[0]}" alt="{esc(alt_b, quote=True)}" width="{pc[1]}" height="{pc[2]}" loading="lazy" decoding="async"></picture>'
    )


def build_flip_pro():
    c = CATS["flip-pro"]
    data = load("scripts/flip-pro-data.json")
    models = data["models"]
    supp = [x for x in (supp_specs(m) for m in models) if x]
    by = {m["model"]: m for m in models}
    dm = by[data["default"]]
    url = f"{SITE}/flip-pro/"
    for m in models:
        for it in m["gallery"]:
            assert os.path.exists(f"{FLIP_DIR}/{it[0]}"), it[0]

    # ---- 구조화 데이터 (지역 한정 표현 없음: 회사 주소 블록 대신 이름·연락처만)
    org = {k: v for k, v in BUSINESS.items() if k not in ("address",)}
    ld = [
        org,
        {
            "@context": "https://schema.org", "@type": "ProductGroup", "@id": url + "#product", "name": "삼성 Flip Pro 전자칠판 (WMFX)",
            "brand": {"@type": "Brand", "name": "Samsung"}, "productGroupID": "WMFX", "variesBy": "https://schema.org/size",
            "description": c["desc"], "url": url, "image": SITE + "/" + c["image"],
            "hasVariant": [
                {"@type": "Product", "name": f'Flip Pro 전자칠판 {m["model"]}', "sku": m["model"], "model": m["model"], "size": m["cm"],
                 "image": f'{SITE}/{FLIP_DIR}/{m["gallery"][0][0]}', "url": f'{url}?model={m["model"]}'}
                for m in models
            ],
        },
        {
            "@context": "https://schema.org", "@type": "Service", "@id": url + "#service", "name": c["service"], "serviceType": c["serviceType"],
            "description": c["desc"], "url": url, "provider": {"@id": BUSINESS["@id"]},
            "areaServed": {"@type": "Country", "name": "대한민국"}, "image": SITE + "/" + c["image"],
        },
        {
            "@context": "https://schema.org", "@type": "FAQPage", "@id": url + "#faq", "mainEntity": [
                {"@type": "Question", "name": q, "acceptedAnswer": {"@type": "Answer", "text": a}} for q, a, _ in c["faq"]
            ],
        },
        breadcrumb_ld([("홈", "/"), (PRODUCT_LABEL["flip-pro"], "/flip-pro/")]),
    ]

    # ---- 제품 갤러리 + 선택 영역 (서버 렌더 = 75형)
    def glabel(it):
        return re.sub(r"^Flip Pro 전자칠판\s*\d+인치\s*", "", it[1]) or "이미지"
    g0 = dm["gallery"]
    thumbs = "".join(
        f'<button type="button" aria-pressed="{"true" if i == 0 else "false"}" aria-label="{esc(glabel(it), quote=True)} 보기">'
        f'<img src="/{FLIP_DIR}/{it[0]}" alt="" width="{it[2]}" height="{it[3]}"><span>{esc(glabel(it))}</span></button>'
        for i, it in enumerate(g0)
    )
    size_btns = "".join(
        f'<button type="button" data-size="{m["inch"]}" aria-pressed="{"true" if m is dm else "false"}"><b>{esc(m["cm"])}</b><small>{m["inch"]}인치</small></button>'
        for m in models
    )
    model_btns = "".join(
        f'<button type="button" data-model="{m["model"]}" aria-pressed="{"true" if m is dm else "false"}">{m["model"]}</button>' for m in models
    )

    def fact(m, k):
        for _, rows in m["specs"]:
            for kk, v in rows:
                if kk == k:
                    return v
        return "—"
    FACTS = [("화면 크기", "대각선 사이즈 (cm)"), ("제품 크기 (가로x높이x깊이)", "제품(가로x높이x깊이)"), ("제품 무게", "제품 무게"), ("소비전력 (On Mode)", "소비전력 (On Mode)")]
    for _, k in FACTS:
        assert all(fact(m, k) != "—" for m in models), k
    facts = "".join(f'<div><dt>{esc(t)}</dt><dd data-fact="{esc(k, quote=True)}">{esc(fact(dm, k))}</dd></div>' for t, k in FACTS)
    size_label = f'{dm["cm"]} ({dm["inch"]}인치)'
    pdp = (
        '<section class="fp-pdp" aria-labelledby="fp-title"><div class="fp-gallery">'
        f'<div class="fp-thumbs" id="fp-thumbs" role="group" aria-label="제품 이미지 선택">{thumbs}</div>'
        f'<button class="fp-gallery-main" id="fp-gallery-main" type="button" aria-label="선택한 제품 이미지 크게 보기"><img id="fp-gallery-image" src="/{FLIP_DIR}/{g0[0][0]}" alt="{esc(g0[0][1], quote=True)}" width="{g0[0][2]}" height="{g0[0][3]}" fetchpriority="high"></button>'
        '<button class="fp-zoom-open" id="fp-zoom-open" type="button">크게 보기 ⤢</button>'
        f'<span class="fp-position" id="fp-position" aria-live="polite">01 / {len(g0):02d}</span></div>'
        '<div class="fp-summary"><p class="fp-category">삼성 스마트 사이니지 · Flip Pro (WMFX)</p>'
        f'<h1 id="fp-title">{esc(c["h1"])}</h1><p class="fp-model" id="fp-selected-model" aria-live="polite">{dm["model"]}</p>'
        '<div class="fp-options">'
        f'<fieldset><legend>사이즈</legend><div class="fp-grid sizes">{size_btns}</div></fieldset>'
        f'<fieldset><legend>모델</legend><div class="fp-grid models">{model_btns}</div></fieldset></div>'
        f'<dl class="fp-facts">{facts}</dl>'
        f'<div class="fp-recap" aria-live="polite"><span>선택 제품</span><b id="fp-recap">{esc(size_label)} · {dm["model"]}</b></div>'
        '<a class="fp-quote" href="/#contact">견적문의</a>'
        '<p class="fp-quote-caption">유승토탈솔루션의 기존 도입 상담 폼으로 연결됩니다.<br>설치 공간에 맞는 사이즈와 설치 방식을 안내해 드립니다.</p></div></section>'
    )
    pnav = (
        '<div class="fp-nav"><div class="fp-nav-inner"><a class="fp-nav-name" id="fp-nav-model" href="#main">Flip Pro 전자칠판 · ' + dm["model"] + '</a>'
        '<nav aria-label="제품 상세 메뉴"><a class="active" href="#features">특장점</a><a href="#specs">스펙</a><a href="#guide">설치 안내</a><a href="#faq">FAQ</a></nav>'
        '<a href="#consult" class="fp-nav-consult">견적문의</a></div></div>'
    )

    # ---- 기능 섹션: 삼성 원문 순서·문구 그대로
    feats = data["features"]
    total = len(feats)
    secs = []
    for n, f in enumerate(feats, 1):
        soft = " soft" if n % 2 == 0 else ""
        sid = ' id="features"' if n == 1 else ""
        eyebrow = f'<p class="fp-eyebrow">FEATURE {n:02d} / {total:02d}</p>'
        if f["kind"] == "fb":
            A, B = f["A"], f["B"]
            same = all(A[k] == B[k] for k in ("title", "below", "desc", "disc", "video"))

            def heading(v):
                return (
                    '<div class="fp-heading">' + eyebrow + f'<h2>{br_html(v["title"])}</h2>'
                    + (f'<p class="fp-sub">{br_html(v["below"])}</p>' if v["below"] else "")
                    + (f'<p class="fp-lead">{br_html(v["desc"])}</p>' if v["desc"] else "") + "</div>"
                )

            def foot(v):
                return f'<p class="fp-footnote">{br_html(v["disc"])}</p>' if v["disc"] else ""

            def body(v, media):
                if f["layout"] == "split":
                    return f'<div class="fp-split">{heading(v)}<div>{media}</div></div>{foot(v)}'
                return heading(v) + media + foot(v)
            if same:
                media = flip_picture(B, A, B["alt"], A["alt"])
                secs.append(f'<section class="fp-feature{soft}"{sid}><div class="fp-wrap">{body(B, media)}</div></section>')
            else:
                for v, g in ((B, "B"), (A, "A")):
                    if v.get("video_file"):
                        media = (
                            f'<video src="/{FLIP_DIR}/{v["video_file"]}" poster="/{FLIP_DIR}/{v["pc"][0]}" width="{v["pc"][1]}" height="{v["pc"][2]}" '
                            f'muted loop playsinline preload="none" aria-label="{esc(v["videoAlt"], quote=True)}"></video>'
                        )
                    else:
                        media = flip_picture(v, None, v["alt"], None)
                    groups = "B" if g == "B" else "A"
                    hid = " hidden" if g != dm["group"] else ""
                    secs.append(f'<section class="fp-feature{soft}" data-groups="{groups}"{hid}><div class="fp-wrap">{body(v, media)}</div></section>')
        else:
            slides = []
            for s in f["slides"]:
                groups = " ".join(s["groups"])
                hid = "" if dm["group"] in s["groups"] else " hidden"
                attr = f' data-groups="{groups}"{hid}' if s["groups"] != ["A", "B"] else ""
                note = ""
                if s["groups"] != ["A", "B"]:
                    note = '<span class="fp-model-note">' + ("75·85형 모델" if s["groups"] == ["B"] else "55·65형 모델") + "</span>"
                media = flip_picture(s["B"], s.get("A"), s["alt"], s["alt"])
                slides.append(
                    f'<article class="fp-slide"{attr}><div>{media}</div><div><h3>{br_html(s["title"])}</h3>'
                    + (f'<p class="fp-sub">{br_html(s["sub"])}</p>' if s["sub"] else "")
                    + (f'<p class="fp-lead">{br_html(s["desc"])}</p>' if s["desc"] else "")
                    + note + (f'<p class="fp-footnote">{br_html(s["disc"])}</p>' if s["disc"] else "") + "</div></article>"
                )
            secs.append(
                f'<section class="fp-feature{soft}"><div class="fp-wrap"><div class="fp-heading">{eyebrow}<h2>{esc(f["head"])}</h2></div>'
                f'<div class="fp-slides">{"".join(slides)}</div></div></section>'
            )

    # ---- 사양표 (서버 렌더 = 75형, 스크립트가 선택 모델로 교체)
    size_opts = "".join(f'<option value="{m["inch"]}"{" selected" if m is dm else ""}>{esc(m["cm"])} ({m["inch"]}인치)</option>' for m in models)
    model_opts = "".join(f'<option value="{m["model"]}"{" selected" if m is dm else ""}>{m["model"]}</option>' for m in models)
    nspec = sum(len(r) for _, r in dm["specs"])
    specs = (
        '<section class="fp-specs" id="specs"><div class="fp-wrap"><div class="fp-spec-heading"><div><p class="fp-eyebrow">SPECIFICATIONS</p><h2>스펙</h2></div>'
        f'<div class="fp-spec-select"><label for="fp-spec-size">사이즈</label><select id="fp-spec-size">{size_opts}</select>'
        f'<label for="fp-spec-model">모델</label><select id="fp-spec-model">{model_opts}</select></div></div>'
        f'<div class="fp-spec-bar"><strong id="fp-spec-name">{dm["model"]}</strong><span id="fp-spec-label" aria-live="polite">{esc(size_label)} · 사양 {nspec}개 항목</span></div>'
        f'<div id="fp-spec-content" aria-live="polite">{flip_spec_html(dm)}</div>'
        '<p class="fp-footnote fp-spec-source">* 삼성전자 공식 제품 페이지에 공개된 선택 모델의 사양을 그대로 옮겼습니다. 모델마다 공개된 항목 수가 다릅니다. '
        f'제품 사양은 변경될 수 있습니다. <a id="fp-spec-link" href="{dm["url"]}" target="_blank" rel="noopener">선택 모델 공식 정보 확인 ↗</a></p></div></section>'
    )
    steps = "".join(
        f'<article><span>{i + 1:02d}</span><h3>{esc(n)}</h3><p>{esc(d).replace(chr(10), "<br>")}</p></article>' for i, (n, d) in enumerate(c["process"])
    )
    guide = (
        '<section class="fp-guide" id="guide"><div class="fp-wrap"><div class="fp-heading"><p class="fp-eyebrow">INSTALLATION WITH YUSEUNG</p>'
        '<h2>공간에 맞는 사이즈부터,<br>설치와 사용 안내까지.</h2><p class="fp-lead">회의실·강의실 크기와 사용 방식을 확인하고<br>알맞은 모델과 설치 방식을 함께 정합니다.</p></div>'
        f'<div class="fp-steps">{steps}</div></div></section>'
    )
    faq = (
        '<section class="fp-faq" id="faq"><div class="fp-wrap"><div class="fp-heading"><p class="fp-eyebrow">QUESTIONS &amp; ANSWERS</p><h2>자주 묻는 질문</h2></div><div class="fp-faq-list">'
        + "".join(f'<details><summary>{esc(q)}<span aria-hidden="true">+</span></summary>{note}<p>{esc(a)}</p></details>' for q, a, note in c["faq"])
        + "</div></div></section>"
    )
    consult = (
        '<section class="fp-consult" id="consult"><div class="fp-wrap fp-consult-inner"><div><p class="fp-eyebrow">YUSEUNG TOTAL SOLUTION</p>'
        '<h2>협업 공간의 변화,<br>Flip Pro로 시작하세요.</h2><p class="fp-consult-text">설치할 공간과 사용 인원, 필요한 사이즈를 알려주세요.<br>공간에 맞는 Flip Pro 도입을 함께 검토하겠습니다.</p></div>'
        f'<div class="fp-consult-actions"><a href="/#contact" class="fp-light">도입 상담 신청 ↗</a><a class="fp-phone" href="{PHONE_TEL}">{PHONE}</a><span>유승토탈솔루션 대표전화</span></div></div></section>'
    )
    src_links = " · ".join(f'<a href="{m["url"]}" target="_blank" rel="noopener">{m["model"]} ↗</a>' for m in models)
    source = (
        f'<div class="fp-source fp-wrap"><p>제품 설명·사양·제품 이미지·영상 출처: 삼성전자 공식 Flip Pro 전자칠판(WMFX) 제품 페이지 4개 모델. 확인일: {data["checked"]}.</p>'
        + "".join(supp_note(*x) for x in supp) +
        '<p>이미지는 이해를 돕기 위해 연출된 장면으로 실사용 시 차이가 있을 수 있습니다. 공식 이미지는 제품 이해를 위한 자료로 자사 시공실적이 아닙니다. 제품 외관·사양과 지원 기능은 변경될 수 있습니다. 매뉴얼은 각 모델의 삼성전자 제품 페이지에서 확인할 수 있습니다.</p>'
        f'<p>{src_links}</p></div>'
    )
    dialog = (
        '<dialog id="fp-dialog" aria-label="제품 이미지 크게 보기"><div class="fp-zoom-top"><p id="fp-zoom-title"></p><button id="fp-zoom-close" type="button" aria-label="크게 보기 닫기">닫기 ×</button></div>'
        f'<div class="fp-zoom-canvas"><img id="fp-zoom-image" src="/{FLIP_DIR}/{g0[0][0]}" alt="{esc(g0[0][1], quote=True)}"></div>'
        f'<div class="fp-zoom-bottom"><button type="button" id="fp-zoom-prev">이전 이미지</button><span id="fp-zoom-count" aria-live="polite">01 / {len(g0):02d}</span><button type="button" id="fp-zoom-next">다음 이미지</button></div></dialog>'
    )
    jdata = {"default": data["default"], "models": [
        {"model": m["model"], "inch": m["inch"], "cm": m["cm"], "group": m["group"], "url": m["url"],
         "gallery": [it[:4] for it in m["gallery"]], "specs": m["specs"]} for m in models]}
    jtxt = json.dumps(jdata, ensure_ascii=False, separators=(",", ":")).replace("</", "<\\/")
    body = (
        f'<body class="cat-page flip-page">{HEADER}<main id="main" class="fp-main">'
        '<div class="fp-crumb"><a href="/">홈</a><span>/</span><a href="/#biz">제품</a><span>/</span><span>Flip Pro 전자칠판</span></div>'
        + pdp + pnav + "".join(secs) + specs + guide + faq + consult + source + "</main>" + FOOTER
        + '<a class="floating-contact" href="#consult"><span>↗</span><b>상담문의</b></a>' + dialog
        + f'<script type="application/json" id="fp-data">{jtxt}</script><script>{FLIP_JS.strip()}</script></body></html>'
    )
    page = head(c["title"], c["desc"], url, c["image"], "website", ld).replace("</head>", f"<style>{FLIP_CSS.strip()}</style></head>", 1) + body
    write("flip-pro/index.html", page)


# ---------------------------------------------------------------- VXT 솔루션(삼성 VXT CMS) 전용 상세 페이지
# Flip Pro 상세와 같은 구성·디자인(FLIP_CSS 재사용). 문구·이미지·영상·FAQ 는 scripts/vxt-data.json
# (삼성전자 VXT CMS ETC30-VXTCMS 공식 제품 페이지 원문). 원문에 모델·옵션 선택과 가격이 없어 선택 UI 는 없고,
# 원문의 탭 영역(간편한 배포/무료 체험/비용 절감/신속한 복구, 원격 관리/태깅 구조)은 탭 그대로 옮긴다.
VXT_DIR = "assets/vxt-solution"
VXT_PAGE = {
    "title": "삼성 VXT CMS(ETC30-VXTCMS) 클라우드 사이니지 솔루션 | 유승토탈솔루션",
    "desc": "삼성 VXT CMS(ETC30-VXTCMS) 클라우드 기반 사이니지 콘텐츠 제작·배포·원격 관리 솔루션. VXT Canvas 콘텐츠 제작, 원격 제어, 태그 시스템, 무료 체험. 도입 상담 (주)유승토탈솔루션 054-472-6678.",
    "service": "삼성 VXT CMS 도입 상담·구축",
    "serviceType": "디지털 사이니지 콘텐츠 제작·배포·원격 관리 솔루션 구축",
    "process": [
        ("운영 환경 확인", "화면 수와 위치, 사용 중인 디스플레이,\n콘텐츠 담당자와 운영 방식을 확인합니다."),
        ("구성·견적", "지원 기기와 필요한 라이선스 수,\n설치 구성을 정해 견적을 드립니다."),
        ("설치·연동", "디스플레이 설치와 VXT Player 설정,\n화면 등록과 연결을 확인합니다."),
        ("운영 안내", "콘텐츠 제작·편성·배포와\n원격 관리 방법을 안내합니다."),
    ],
    "faq_ours": [
        ("VXT CMS 라이선스 가격은 얼마인가요?",
         "요금 플랜과 화면 수, 함께 설치하는 구성에 따라 달라서 이 페이지에는 가격을 적지 않습니다. 상담 후 견적을 드립니다.", COST_FAQ_NOTE),
        ("지금 쓰는 사이니지에도 VXT CMS를 쓸 수 있나요?",
         "앱에 VXT Player가 있는 삼성 사이니지(Tizen 6.5 이상, Flip용 Tizen 7.0)에서 쓸 수 있습니다. 사용 중인 모델과 펌웨어를 알려주시면 지원 여부를 확인해 드립니다.", ""),
        ("화면 설치와 VXT 설정까지 함께 맡길 수 있나요?",
         "디스플레이 납품·설치와 VXT Player 설정, 화면 등록, 콘텐츠 편성 방법 안내까지 함께 상담합니다.", ""),
        ("서비스 지역은 어디까지인가요?",
         "전국 어디서나 상담할 수 있습니다. 설치 일정은 현장 위치와 설치 조건을 확인한 뒤 상담 시 안내해 드립니다.", ""),
    ],
}
VXT_CSS = """
.vx-hero{position:relative;display:flex;align-items:center;color:#fff;background:#111;overflow:hidden;aspect-ratio:var(--ar);min-height:300px}
.vx-hero picture,.vx-banner picture{position:absolute;inset:0;border-radius:0}
.vx-hero img,.vx-banner img{width:100%;height:100%!important;object-fit:cover;object-position:right center}
.vx-hero .vx-text,.vx-banner .vx-text{position:relative;z-index:1;padding:0 0 0 7%;max-width:52%}
.vx-hero h1{font-size:clamp(34px,3.6vw,56px);font-weight:750;letter-spacing:-.05em;line-height:1.2}
.vx-hero p{font-size:clamp(15px,1.3vw,20px);margin-top:18px;opacity:.92}
.vx-feature-media{max-width:1080px;margin:0 auto}
.vx-tabs{display:flex;justify-content:center;gap:8px;flex-wrap:wrap;margin:-12px auto 40px}
.vx-tabs button{min-height:44px;padding:10px 22px;border:1px solid #cfd6dd;border-radius:100px;background:#fff;color:#4f5a66;font:inherit;font-size:15px;font-weight:600;cursor:pointer}
.vx-tabs button[aria-selected=true]{background:#121820;border-color:#121820;color:#fff}
.vx-panel .fp-split{grid-template-columns:.85fr 1.15fr}
.vx-panel h3{font-size:clamp(26px,2.4vw,36px);font-weight:720;line-height:1.3;letter-spacing:-.05em}
.vx-panel .fp-sub{margin-top:0;margin-bottom:12px;font-size:15px}
.vx-media{position:relative;border-radius:6px;overflow:hidden;background:#eef1f4}
.vx-media video{display:block;width:100%;height:auto;background:#000}
.vx-play{position:absolute;inset:0;display:flex;align-items:center;justify-content:center;border:0;background:transparent;cursor:pointer;padding:0}
.vx-play span{display:inline-flex;align-items:center;gap:10px;min-height:48px;padding:12px 24px;border-radius:100px;background:#fffffff0;color:#121820;font-size:15px;font-weight:700;box-shadow:0 8px 30px #0003}
.vx-play:hover span,.vx-play:focus-visible span{background:#fff;transform:scale(1.03)}
.vx-use .fp-split{grid-template-columns:1fr 1.1fr}
.vx-use.flip .fp-split>div:first-child{order:2}
.vx-label{display:inline-block;font-size:14px;font-weight:700;color:var(--fp-blue);margin-top:16px}
.vx-resources{padding:96px 0}
.vx-brochure{display:grid;grid-template-columns:1fr 1fr;gap:64px;align-items:center;margin-bottom:56px}
.vx-brochure picture{border-radius:6px;overflow:hidden;max-width:570px;justify-self:end;width:100%}
.vx-brochure h3,.vx-banner h3{font-size:clamp(26px,2.6vw,38px);font-weight:720;letter-spacing:-.05em;line-height:1.3}
.vx-brochure .vx-kind{font-size:17px;color:#59636c;margin-top:10px}
.vx-brochure .fp-lead{margin-top:18px}
.vx-btn{display:inline-flex;align-items:center;justify-content:center;gap:6px;min-height:46px;padding:10px 24px;margin-top:24px;border-radius:100px;background:#121820;color:#fff;font-size:14px;font-weight:650}
.vx-btn:hover{background:#234771}
.vx-btn.light{background:#fff;color:#121820}
.vx-hero,.vx-banner{width:100%;min-width:0}
.vx-banner{position:relative;display:flex;align-items:center;min-height:300px;aspect-ratio:var(--ar);overflow:hidden;border-radius:8px;background:#f5f5f5;margin-top:32px}
.vx-banner .fp-lead{margin-top:14px;font-size:15px}
.vx-banner.dark{background:#222;color:#fff}
.vx-banner.dark .fp-lead{color:#e8ecf0}
.vx-warranty{display:flex;justify-content:space-between;align-items:center;gap:24px;flex-wrap:wrap;margin-top:32px;padding:26px 32px;border:1px solid var(--fp-line);border-radius:8px}
.vx-warranty b{font-size:17px}
.vx-warranty p{font-size:14px;color:#59636c;margin-top:6px}
.vx-warranty .vx-btn{margin-top:0;background:#fff;color:#121820;border:1px solid #c9d1d9}
.vx-faq-group{font-size:13px;font-weight:700;color:#68747f;letter-spacing:.04em;margin:40px 0 0;padding-bottom:12px}
.vx-faq-group:first-child{margin-top:0}
.fp-faq-list+.vx-faq-group{margin-top:56px}
.fp-faq details p.vx-faq-note{font-size:12px;color:#7a838d;margin-top:-14px}
#vx-video{width:calc(100% - 48px);max-width:1200px;padding:0;border:0;border-radius:12px;background:#000;box-shadow:0 25px 80px #0006}
#vx-video::backdrop{background:#101820c8}
#vx-video .fp-zoom-top{background:#121820;color:#fff}
#vx-video .fp-zoom-top button{background:#fff;color:#121820}
#vx-video video{display:block;width:100%;max-height:78vh;background:#000}
@media(max-width:800px){.vx-brochure{grid-template-columns:1fr;gap:28px}.vx-brochure picture{justify-self:stretch}.vx-use.flip .fp-split>div:first-child{order:0}.vx-panel .fp-split,.vx-use .fp-split{grid-template-columns:1fr;gap:28px}}
@media(max-width:700px){.vx-hero,.vx-banner{aspect-ratio:var(--arm);align-items:flex-start;min-height:0}.vx-hero .vx-text,.vx-banner .vx-text{max-width:none;padding:44px 22px 0}.vx-hero h1{font-size:30px}.vx-banner{border-radius:6px}.vx-banner .fp-lead br{display:inline}.vx-tabs{margin:-4px auto 26px;gap:6px}.vx-tabs button{font-size:13px;padding:8px 14px;min-height:40px}.vx-resources{padding:60px 0}.vx-warranty{padding:22px 20px}.vx-play span{font-size:13px;min-height:42px;padding:10px 18px}#vx-video{width:calc(100% - 20px)}}
"""

VXT_JS = r"""
(function(){'use strict';
var $=function(s,r){return (r||document).querySelector(s)},$$=function(s,r){return Array.prototype.slice.call((r||document).querySelectorAll(s))};
var mq=window.matchMedia('(max-width:700px)'),still=window.matchMedia('(prefers-reduced-motion: reduce)');
function srcOf(v){return mq.matches&&v.getAttribute('data-mo')?v.getAttribute('data-mo'):v.getAttribute('data-pc')}
function visible(el){while(el){if(el.hidden)return false;el=el.parentElement}return true}
var seen=new Set();
function sync(v){if(!visible(v)||!seen.has(v)||still.matches){v.pause();return}var s=srcOf(v);if(v.getAttribute('src')!==s){v.src=s}var p=v.play();if(p&&p.catch)p.catch(function(){})}
var auto=$$('video[data-pc]');
if('IntersectionObserver' in window){var io=new IntersectionObserver(function(es){es.forEach(function(e){if(e.isIntersecting)seen.add(e.target);else seen.delete(e.target);sync(e.target)})},{threshold:.35});auto.forEach(function(v){io.observe(v)})}
else auto.forEach(function(v){seen.add(v);sync(v)});
if(mq.addEventListener)mq.addEventListener('change',function(){auto.forEach(sync)});
$$('.vx-tabs').forEach(function(tl){var tabs=$$('[role=tab]',tl);
 function pick(i,focus){tabs.forEach(function(t,j){var on=i===j;t.setAttribute('aria-selected',String(on));t.tabIndex=on?0:-1;document.getElementById(t.getAttribute('aria-controls')).hidden=!on});if(focus)tabs[i].focus();auto.forEach(sync)}
 tabs.forEach(function(t,i){t.onclick=function(){pick(i)};t.onkeydown=function(e){var n=tabs.length,k=e.key;if(k==='ArrowRight'||k==='ArrowLeft'){e.preventDefault();pick((i+(k==='ArrowRight'?1:n-1))%n,true)}else if(k==='Home'){e.preventDefault();pick(0,true)}else if(k==='End'){e.preventDefault();pick(n-1,true)}}})});
var vd=$('#vx-video'),vv=$('#vx-video-el'),vt=null;
$$('.vx-play').forEach(function(b){b.onclick=function(){vt=b;$('#vx-video-title').textContent=b.getAttribute('data-title');vv.src=b.getAttribute('data-video');vv.setAttribute('aria-label',b.getAttribute('data-title'));if(vd.showModal)vd.showModal();var p=vv.play();if(p&&p.catch)p.catch(function(){})}});
$('#vx-video-close').onclick=function(){vd.close()};
vd.addEventListener('click',function(e){if(e.target===vd)vd.close()});
vd.addEventListener('close',function(){vv.pause();vv.removeAttribute('src');vv.load();if(vt)vt.focus({preventScroll:true})});
var dlg=$('#fp-dialog'),trig=null;function openZoom(e){trig=e.currentTarget;if(dlg.showModal)dlg.showModal()}
$('#fp-gallery-main').onclick=openZoom;$('#fp-zoom-open').onclick=openZoom;$('#fp-zoom-close').onclick=function(){dlg.close()};
dlg.addEventListener('close',function(){if(trig)trig.focus({preventScroll:true})});
dlg.addEventListener('click',function(e){if(e.target===dlg)dlg.close()});
var links=$$('.fp-nav nav a'),secs=links.map(function(a){return document.querySelector(a.getAttribute('href'))}),tick=false;
function nav(){var act=0;secs.forEach(function(s,i){if(s&&s.getBoundingClientRect().top<170)act=i});links.forEach(function(a,i){a.classList.toggle('active',i===act);if(i===act)a.setAttribute('aria-current','location');else a.removeAttribute('aria-current')});tick=false}
window.addEventListener('scroll',function(){if(!tick){requestAnimationFrame(nav);tick=true}},{passive:true});nav();
})();
"""


BR_HTML = br_html


def vxt_picture(pc, mo, alt, lazy=True, high=False):
    extra = ' fetchpriority="high"' if high else (' loading="lazy" decoding="async"' if lazy else "")
    return (
        f'<picture><source media="(max-width:700px)" srcset="/{VXT_DIR}/{mo[0]}" width="{mo[1]}" height="{mo[2]}">'
        f'<img src="/{VXT_DIR}/{pc[0]}" alt="{esc(alt, quote=True)}" width="{pc[1]}" height="{pc[2]}"{extra}></picture>'
    )


def build_vxt():
    def br_html(s):  # 모바일에서 <br> 을 숨길 때 문장이 붙지 않도록 줄바꿈 앞에 공백
        return BR_HTML(s).replace("<br>", " <br>")
    c = VXT_PAGE
    d = load("scripts/vxt-data.json")
    url = f"{SITE}/vxt-solution/"
    files = [g[0] for g in d["gallery"]]
    for blk in [d["hero"], d["intro"], d["canvas"], d["brochure"], d["manual"], d["trial"]] + d["uses"] + [it for t in d["tabs"] for it in t["items"]]:
        files += [blk["pc"][0], blk["mo"][0]]
        v = blk.get("video")
        files += v if isinstance(v, list) else ([v] if v else [])
    for f in files:
        assert os.path.exists(f"{VXT_DIR}/{f}"), f
    faq_all = [(q, re.sub(r"<br\s*/?>", " ", a), "") for q, a in d["faq"]] + c["faq_ours"]

    org = {k: v for k, v in BUSINESS.items() if k not in ("address",)}
    ld = [
        org,
        {
            "@context": "https://schema.org", "@type": "Product", "@id": url + "#product", "name": "삼성 VXT CMS",
            "brand": {"@type": "Brand", "name": "Samsung"}, "sku": d["model"], "model": d["model"], "category": "사이니지 솔루션",
            "description": c["desc"], "url": url, "image": f'{SITE}/{VXT_DIR}/{d["gallery"][0][0]}',
        },
        {
            "@context": "https://schema.org", "@type": "Service", "@id": url + "#service", "name": c["service"], "serviceType": c["serviceType"],
            "description": c["desc"], "url": url, "provider": {"@id": BUSINESS["@id"]},
            "areaServed": {"@type": "Country", "name": "대한민국"}, "image": f'{SITE}/{VXT_DIR}/{d["hero"]["pc"][0]}',
        },
        {
            "@context": "https://schema.org", "@type": "FAQPage", "@id": url + "#faq", "mainEntity": [
                {"@type": "Question", "name": q, "acceptedAnswer": {"@type": "Answer", "text": a}} for q, a, _ in faq_all
            ],
        },
        breadcrumb_ld([("홈", "/"), (PRODUCT_LABEL["signage-solution"], "/signage-solution/"), ("VXT CMS", "/vxt-solution/")]),
    ]

    g = d["gallery"][0]
    pdp = (
        '<section class="fp-pdp" aria-labelledby="fp-title"><div class="fp-gallery">'
        f'<div class="fp-thumbs" role="group" aria-label="제품 이미지"><button type="button" aria-pressed="true" aria-label="대표 이미지"><img src="/{VXT_DIR}/{g[0]}" alt="" width="{g[2]}" height="{g[3]}"><span>대표 이미지</span></button></div>'
        f'<button class="fp-gallery-main" id="fp-gallery-main" type="button" aria-label="제품 이미지 크게 보기"><img src="/{VXT_DIR}/{g[0]}" alt="{esc(g[1], quote=True)}" width="{g[2]}" height="{g[3]}" fetchpriority="high"></button>'
        '<button class="fp-zoom-open" id="fp-zoom-open" type="button">크게 보기 ⤢</button><span class="fp-position">01 / 01</span></div>'
        f'<div class="fp-summary"><p class="fp-category">삼성 {esc(" · ".join(d["crumb"]))}</p>'
        f'<h1 id="fp-title">{esc(d["name"])}</h1><p class="fp-model">{d["model"]}</p>'
        '<dl class="fp-facts">'
        '<div><dt>구분</dt><dd>클라우드 기반 사이니지 CMS</dd></div>'
        '<div><dt>지원 기기</dt><dd>VXT Player 탑재 삼성 사이니지</dd></div>'
        '<div><dt>관리 기기</dt><dd>웹브라우저(모바일/PC)</dd></div>'
        '<div><dt>무료 체험</dt><dd>최대 5개 라이선스</dd></div></dl>'
        '<div class="fp-recap"><span>선택 제품</span><b>VXT CMS · ' + d["model"] + '</b></div>'
        '<a class="fp-quote" href="/#contact">견적문의</a>'
        f'<p class="fp-quote-caption">{br_html(d["quote_caption"])}</p></div></section>'
    )
    pnav = (
        f'<div class="fp-nav"><div class="fp-nav-inner"><a class="fp-nav-name" href="#main">VXT CMS · {d["model"]}</a>'
        '<nav aria-label="제품 상세 메뉴"><a class="active" href="#features">특장점</a><a href="#specs">스펙</a><a href="#resources">자료</a><a href="#guide">설치 안내</a><a href="#faq">FAQ</a></nav>'
        '<a href="#consult" class="fp-nav-consult">견적문의</a></div></div>'
    )
    h = d["hero"]
    hero = (
        f'<section class="vx-hero" id="features" style="--ar:{h["pc"][1]}/{h["pc"][2]};--arm:{h["mo"][1]}/{h["mo"][2]}">'
        f'{vxt_picture(h["pc"], h["mo"], h["alt"], lazy=False)}<div class="vx-text"><h2>{br_html(h["title"])}</h2><p>{br_html(h["sub"])}</p></div></section>'
    )
    hero = hero.replace("<h2>", '<h2 style="font-size:clamp(30px,3.6vw,56px)">', 1)
    total = 6
    secs = [hero]

    def eyebrow(n):
        return f'<p class="fp-eyebrow">FEATURE {n:02d} / {total:02d}</p>'
    it = d["intro"]
    secs.append(
        f'<section class="fp-feature"><div class="fp-wrap"><div class="fp-heading">{eyebrow(1)}<h2>{br_html(it["title"])}</h2>'
        f'<p class="fp-lead">{br_html(it["desc"])}</p></div><div class="vx-feature-media">{vxt_picture(it["pc"], it["mo"], it["alt"])}</div></div></section>'
    )

    def tab_block(t, n, soft):
        tabs, panels = [], []
        for i, x in enumerate(t["items"]):
            tid, pid = f'vx-tab-{t["id"]}-{i}', f'vx-panel-{t["id"]}-{i}'
            on = i == 0
            tabs.append(f'<button type="button" role="tab" id="{tid}" aria-controls="{pid}" aria-selected="{"true" if on else "false"}" tabindex="{0 if on else -1}">{esc(x["tab"])}</button>')
            if x.get("video"):
                pc_v, mo_v = x["video"]
                media = (
                    f'<div class="vx-media"><video data-pc="/{VXT_DIR}/{pc_v}" data-mo="/{VXT_DIR}/{mo_v}" poster="/{VXT_DIR}/{x["pc"][0]}" '
                    f'width="{x["pc"][1]}" height="{x["pc"][2]}" muted loop playsinline controls preload="none" aria-label="{esc(x["alt"], quote=True)}"></video></div>'
                )
            else:
                media = f'<div class="vx-media">{vxt_picture(x["pc"], x["mo"], x["alt"])}</div>'
            panels.append(
                f'<div class="vx-panel" role="tabpanel" id="{pid}" aria-labelledby="{tid}" tabindex="0"{"" if on else " hidden"}><div class="fp-split">'
                f'<div><p class="fp-sub">{esc(x["tab"])}</p><h3>{br_html(x["title"])}</h3><p class="fp-lead">{br_html(x["desc"])}</p>'
                + (f'<p class="fp-footnote">{br_html(x["disc"])}</p>' if x["disc"] else "") + f'</div><div>{media}</div></div></div>'
            )
        return (
            f'<section class="fp-feature{soft}" id="vx-{t["id"]}"><div class="fp-wrap"><div class="fp-heading">{eyebrow(n)}<h2>{br_html(t["head"])}</h2></div>'
            f'<div class="vx-tabs" role="tablist" aria-label="{esc(re.sub("<br>", " ", t["head"]), quote=True)}">{"".join(tabs)}</div>{"".join(panels)}</div></section>'
        )

    def play_media(x, title):
        return (
            f'<div class="vx-media">{vxt_picture(x["pc"], x["mo"], x["alt"])}'
            f'<button class="vx-play" type="button" data-video="/{VXT_DIR}/{x["video"]}" data-title="{esc(title, quote=True)}" aria-label="{esc(title, quote=True)} 영상보기">'
            '<span>▶ 영상보기</span></button></div>'
        )
    secs.append(tab_block(d["tabs"][0], 2, " soft"))
    cv = d["canvas"]
    secs.append(
        f'<section class="fp-feature" id="vx-canvas"><div class="fp-wrap"><div class="fp-heading">{eyebrow(3)}<h2>{br_html(cv["title"])}</h2>'
        f'<p class="fp-lead">{br_html(cv["desc"])}</p></div><div class="vx-feature-media">{play_media(cv, "VXT Canvas 콘텐츠 제작")}'
        f'<p class="fp-footnote">{br_html(cv["disc"])}</p></div></div></section>'
    )
    secs.append(tab_block(d["tabs"][1], 4, " soft"))
    for i, u in enumerate(d["uses"]):
        flip = " flip" if i % 2 else ""
        soft = " soft" if i % 2 else ""
        secs.append(
            f'<section class="fp-feature vx-use{flip}{soft}"{" id=\"uses\"" if i == 0 else ""}><div class="fp-wrap"><div class="fp-split">'
            f'<div class="fp-heading">{eyebrow(5 + i)}<h2>{br_html(u["title"])}</h2><span class="vx-label">{esc(u["label"])}</span><p class="fp-lead">{br_html(u["desc"])}</p></div>'
            f'<div>{play_media(u, u["label"] + " 활용 영상")}</div></div></div></section>'
        )

    SPEC = [
        ("제품 정보", [("제품명", d["name"]), ("모델명", d["model"]), ("분류", "사이니지 > 사이니지 솔루션")]),
        ("서비스 형태", [("구조", "스마트 사이니지를 위한 클라우드 기반 솔루션(클라우드 네이티브 구조)"),
                     ("소프트웨어 배포·업데이트", "클라우드 포털에서 직접 배포·업데이트"),
                     ("서버 관리", "클라우드 서비스 공급자가 관리(요금 플랜에 따른 라이선스 비용 납부)")]),
        ("지원 기기", [("지원 사이니지", "앱에 VXT Player가 있는 삼성 사이니지"),
                   ("VXT Player 설치 환경", "Tizen 6.5 이상(Flip용 Tizen 7.0)"),
                   ("최소 펌웨어", "Tizen 6.5 기준 버전 1090"),
                   ("관리 기기", "웹브라우저를 사용할 수 있는 모바일/PC")]),
        ("계정·체험", [("로그인", "삼성 계정 기반(본인의 삼성 계정 필요)"),
                   ("무료 체험판", "최대 5개 라이선스"),
                   ("VXT Player 앱", "추가 비용 없이 사이니지 앱 메뉴에서 다운로드")]),
    ]
    nspec = sum(len(r) for _, r in SPEC)
    specs = (
        '<section class="fp-specs" id="specs"><div class="fp-wrap"><div class="fp-spec-heading"><div><p class="fp-eyebrow">SPECIFICATIONS</p><h2>스펙</h2></div></div>'
        f'<div class="fp-spec-bar"><strong>{d["model"]}</strong><span>{esc(d["name"])} · {nspec}개 항목</span></div>'
        f'<div>{flip_spec_html({"specs": SPEC})}</div>'
        '<p class="fp-footnote fp-spec-source">* 삼성전자 공식 제품 페이지의 스펙 항목에는 제품명(VXT CMS)만 공개되어 있습니다. 위 표는 같은 페이지의 본문과 FAQ에 적힌 내용을 항목별로 모은 것입니다. '
        f'제품 사양은 변경될 수 있습니다. <a href="{d["source"]}" target="_blank" rel="noopener">삼성전자 공식 정보 확인 ↗</a></p></div></section>'
    )

    b, mn, tr, w = d["brochure"], d["manual"], d["trial"], d["warranty"]

    def banner(x, dark):
        return (
            f'<div class="vx-banner{" dark" if dark else ""}" style="--ar:{x["pc"][1]}/{x["pc"][2]};--arm:{x["mo"][1]}/{x["mo"][2]}">{vxt_picture(x["pc"], x["mo"], x["alt"])}'
            f'<div class="vx-text"><h3>{br_html(x["title"])}</h3><p class="fp-lead">{br_html(x["desc"])}</p>'
            f'<a class="vx-btn{" light" if dark else ""}" href="{x["href"]}" target="_blank" rel="noopener">{esc(x["btn"])} ↗</a></div></div>'
        )
    resources = (
        '<section class="vx-resources" id="resources"><div class="fp-wrap"><div class="fp-heading"><p class="fp-eyebrow">BROCHURE · MANUAL · FREE TRIAL</p><h2>브로슈어와 매뉴얼</h2></div>'
        f'<div class="vx-brochure">{vxt_picture(b["pc"], b["mo"], b["alt"])}<div><h3>{esc(b["title"])}</h3><p class="vx-kind">{esc(b["label"])}</p>'
        f'<p class="fp-lead">{br_html(b["desc"])}</p><a class="vx-btn" href="{b["href"]}" target="_blank" rel="noopener">{esc(b["btn"])} ↗</a></div></div>'
        + banner(mn, False) + banner(tr, True)
        + f'<div class="vx-warranty"><div><b>{esc(w["title"])}</b><p>{esc(w["desc"])}</p></div><a class="vx-btn" href="{w["href"]}" target="_blank" rel="noopener">{esc(w["btn"])} ↗</a></div>'
        + '<p class="fp-footnote">* 브로슈어·웹 매뉴얼·무료 체험·워런티 정보는 삼성전자 사이트로 연결됩니다.</p></div></section>'
    )
    steps = "".join(
        f'<article><span>{i + 1:02d}</span><h3>{esc(n)}</h3><p>{esc(x).replace(chr(10), "<br>")}</p></article>' for i, (n, x) in enumerate(c["process"])
    )
    guide = (
        '<section class="fp-guide" id="guide"><div class="fp-wrap"><div class="fp-heading"><p class="fp-eyebrow">INSTALLATION WITH YUSEUNG</p>'
        '<h2>화면 설치부터,<br>콘텐츠 운영 안내까지.</h2><p class="fp-lead">운영할 화면과 콘텐츠 방식을 확인하고<br>VXT CMS에 맞는 구성과 설치를 함께 정합니다.</p></div>'
        f'<div class="fp-steps">{steps}</div></div></section>'
    )
    faq = (
        '<section class="fp-faq" id="faq"><div class="fp-wrap"><div class="fp-heading"><p class="fp-eyebrow">QUESTIONS &amp; ANSWERS</p><h2>자주 묻는 질문</h2></div>'
        '<p class="vx-faq-group">삼성전자 VXT CMS FAQ</p><div class="fp-faq-list">'
        + "".join(f'<details><summary>{esc(q)}<span aria-hidden="true">+</span></summary><p>{br_html(a)}</p></details>' for q, a in d["faq"])
        + '</div><p class="vx-faq-group">도입 상담 FAQ</p><div class="fp-faq-list">'
        + "".join(f'<details><summary>{esc(q)}<span aria-hidden="true">+</span></summary>{note}<p>{esc(a)}</p></details>' for q, a, note in c["faq_ours"])
        + '</div><p class="fp-footnote">* 삼성전자 FAQ는 원문 그대로 옮겼습니다. 비삼성 기기 지원 일정 등 시점이 적힌 내용은 원문 작성 당시 기준이며, 현재 지원 여부는 상담 때 확인해 드립니다.</p></div></section>'
    )
    consult = (
        '<section class="fp-consult" id="consult"><div class="fp-wrap fp-consult-inner"><div><p class="fp-eyebrow">YUSEUNG TOTAL SOLUTION</p>'
        '<h2>여러 화면의 콘텐츠 운영,<br>VXT CMS로 시작하세요.</h2><p class="fp-consult-text">운영할 화면 수와 설치 공간, 사용 중인 디스플레이를 알려주세요.<br>VXT CMS 도입과 사이니지 설치를 함께 검토하겠습니다.</p></div>'
        f'<div class="fp-consult-actions"><a href="/#contact" class="fp-light">도입 상담 신청 ↗</a><a class="fp-phone" href="{PHONE_TEL}">{PHONE}</a><span>유승토탈솔루션 대표전화</span></div></div></section>'
    )
    source = (
        f'<div class="fp-source fp-wrap"><p>제품 설명·이미지·영상·FAQ 출처: 삼성전자 공식 VXT CMS(ETC30-VXTCMS) 제품 페이지 '
        f'<a href="{d["source"]}" target="_blank" rel="noopener">samsung.com ↗</a>. 확인일: {d["checked"]}. 원문 문구는 줄바꿈만 맞추고 그대로 옮겼습니다.</p>'
        '<p>이미지와 영상은 이해를 돕기 위해 연출된 장면으로 실사용 시 차이가 있을 수 있습니다. 공식 이미지는 제품 이해를 위한 자료로 자사 시공실적이 아닙니다. '
        '지원 기능과 서비스 조건은 삼성전자 정책에 따라 변경될 수 있습니다.</p>'
        '<p>사이니지 운영 솔루션 구축 안내는 <a href="/signage-solution/">사이니지 솔루션(VXT) 페이지</a>에서 볼 수 있습니다.</p></div>'
    )
    dialogs = (
        '<dialog id="fp-dialog" aria-label="제품 이미지 크게 보기"><div class="fp-zoom-top"><p>VXT CMS · 대표 이미지</p><button id="fp-zoom-close" type="button" aria-label="크게 보기 닫기">닫기 ×</button></div>'
        f'<div class="fp-zoom-canvas"><img src="/{VXT_DIR}/{g[0]}" alt="{esc(g[1], quote=True)}" loading="lazy"></div></dialog>'
        '<dialog id="vx-video" aria-labelledby="vx-video-title"><div class="fp-zoom-top"><p id="vx-video-title"></p><button id="vx-video-close" type="button" aria-label="영상 닫기">닫기 ×</button></div>'
        '<video id="vx-video-el" controls playsinline preload="none"></video></dialog>'
    )
    body = (
        f'<body class="cat-page flip-page vxt-page">{HEADER}<main id="main" class="fp-main">'
        '<div class="fp-crumb"><a href="/">홈</a><span>/</span><a href="/#biz">제품</a><span>/</span><a href="/signage-solution/">사이니지 솔루션(VXT)</a><span>/</span><span>VXT CMS</span></div>'
        + pdp + pnav + "".join(secs) + specs + resources + guide + faq + consult + source + "</main>" + FOOTER
        + '<a class="floating-contact" href="#consult"><span>↗</span><b>상담문의</b></a>' + dialogs
        + f'<script>{VXT_JS.strip()}</script></body></html>'
    )
    css = FLIP_CSS.strip() + VXT_CSS.strip()
    page = head(c["title"], c["desc"], url, f'{VXT_DIR}/{d["hero"]["pc"][0]}', "website", ld).replace("</head>", f"<style>{css}</style></head>", 1) + body
    write("vxt-solution/index.html", page)


# ---------------------------------------------------------------- 제품 전체 목록(스마트 LCD 사이니지·LED 사이니지·시스템에어컨 공통)
# 삼성 스마트 사이니지 전체 목록(all-smart-signage)의 제품·모델을 하나도 빼지 않고 싣는다.
# 필터 항목 이름은 삼성 화면 그대로, cm 옆에는 항상 삼성 모델명의 인치를 함께 적는다. 가격 없음.
SMART = load("scripts/smart-lcd-data.json")
# 삼성 한국 페이지 사양표에 빠진 값을 같은 제품의 삼성 다른 나라 공식 페이지·사양서 값으로 보완(출처는 목록·상세 페이지에 적는다)
SUPP = load("scripts/spec-supplement.json") if os.path.exists("scripts/spec-supplement.json") else {"items": []}
SUPP_BY = {it["model"]: it for it in SUPP["items"]}
for _p in SMART["products"]:
    for _m in _p["models"]:
        for _k, _v in SUPP_BY.get(_m["model"], {}).get("list", {}).items():
            if not _m.get(_k):
                _m[_k] = _v


def supp_specs(m):
    """보완 행을 모델 사양표에 끼워 넣고 (모델, 넣은 항목, 보완 항목)을 돌려준다. 넣은 것이 없으면 None."""
    s = SUPP_BY.get(m["model"])
    if not s:
        return None
    have = {k for _, rows in m["specs"] for k, _ in rows}
    add = [r for r in s["rows"] if r[0] not in have]
    if not add:
        return None
    g = next((g for g in m["specs"] if g[0] == s["group"]), None)
    if g is None:
        m["specs"].insert(0, [s["group"], [list(r) for r in add]])
    else:
        i = next((i + 1 for i, r in enumerate(g[1]) if r[0] == s.get("after")), len(g[1]))
        g[1][i:i] = [list(r) for r in add]
    return (m["model"], [r[0] for r in add], s)


def supp_note(mm, ks, s):
    return (f'<p>{esc(mm)} 모델의 {esc("·".join(ks))} 항목은 삼성전자 한국 제품 페이지 사양표에 없어, '
            f'<a href="{esc(s["src"], quote=True)}" target="_blank" rel="noopener">{esc(s["srcName"])} ↗</a>의 사양을 옮겼습니다. 확인일: {esc(SUPP["checked"])}.</p>')


SMART_COUNT = len(SMART["products"])
SMART_DIR = "assets/smart-lcd"
SMART_CSS = """
.sl-page [hidden]{display:none!important}
.sl-main{color:#121820;letter-spacing:-.025em;background:#fff}
.sl-main h1,.sl-main h2,.sl-main h3,.sl-main p{margin:0}
.sl-wrap{width:calc(100% - 112px);max-width:1440px;margin-inline:auto}
.sl-crumb{display:flex;gap:10px;font-size:12px;color:#c9d4e3;margin-bottom:26px}
.sl-crumb a{color:#fff;display:inline-block;min-width:50px;text-align:center;padding:15px 8px;margin:-15px -8px}
.sl-hero{position:relative;overflow:hidden;background:#13284b;color:#fff}
.sl-hero:before{content:'';position:absolute;inset:0;background:linear-gradient(90deg,#13284b 0,#13284bf2 38%,#13284b66 70%,#13284b33),var(--sl-hero) center/cover no-repeat;z-index:0}
.sl-hero .sl-wrap{position:relative;z-index:1;padding:40px 0 56px;min-height:300px;display:flex;flex-direction:column;justify-content:center}
.sl-eyebrow{font-size:12px;letter-spacing:.16em;font-weight:700;color:#a9bfdc}
.sl-hero h1{font-size:clamp(30px,3.4vw,46px);font-weight:760;letter-spacing:-.05em;line-height:1.2;margin-top:12px}
.sl-hero p.sl-lead{max-width:620px;margin-top:16px;font-size:16px;line-height:1.75;color:#dbe4f0}
.sl-hero-links{display:flex;flex-wrap:wrap;gap:10px;margin-top:24px}
.sl-hero-links a{display:inline-flex;align-items:center;min-height:48px;padding:0 22px;border:1px solid #ffffff73;border-radius:100px;font-size:14px;font-weight:650;color:#fff}
.sl-hero-links a:first-child{background:#fff;color:#13284b;border-color:#fff}
.sl-body{display:grid;grid-template-columns:264px minmax(0,1fr);gap:40px;padding:40px 0 72px}
.sl-filter{align-self:start;min-width:0}
.sl-filter-head{display:flex;justify-content:space-between;align-items:center;padding-bottom:14px;border-bottom:2px solid #121820}
.sl-filter-head h2{font-size:18px;font-weight:750}
.sl-reset{border:0;background:none;font:inherit;font-size:13px;color:#4d5864;text-decoration:underline;min-height:48px;min-width:48px;padding:0 4px;cursor:pointer}
.sl-group{border:0;margin:0;padding:16px 0 12px;border-bottom:1px solid #e3e7ec;min-width:0}
.sl-group legend{font-size:15px;font-weight:720;padding:0;margin-bottom:6px;float:left;width:100%}
.sl-group legend+*{clear:both}
.sl-opt{display:flex;align-items:center;gap:10px;min-height:48px;font-size:14px;line-height:1.35;color:#2c3640;cursor:pointer}
.sl-opt input{appearance:none;-webkit-appearance:none;display:grid;place-items:center;box-sizing:border-box;width:20px;height:20px;min-width:0;min-height:0;padding:0;margin:0 0 0 1px;flex-shrink:0;border:1.5px solid #8b96a2;border-radius:4px;background:#fff;cursor:pointer}
.sl-opt input:checked{background:#143f78;border-color:#143f78}
.sl-opt input:checked:after{content:'';width:5px;height:10px;margin-top:-2px;border:solid #fff;border-width:0 2px 2px 0;transform:rotate(45deg)}
.sl-opt input:focus-visible{outline:2px solid #143f78;outline-offset:2px}
.sl-opt input:disabled{border-color:#d3d9df;background:#f4f6f8}
.sl-opt span{flex:1}
.sl-opt small{color:#8a939c;font-size:12px}
.sl-opt.is-off{color:#a7afb7;cursor:default}
.sl-opt.is-off input{cursor:default}
.sl-filter-foot{display:none}
.sl-bar{display:flex;align-items:center;justify-content:space-between;gap:16px;padding-bottom:14px;border-bottom:1px solid #d9dfe5;min-height:50px}
.sl-count{font-size:15px;color:#4b5560}
.sl-count b{color:#121820;font-size:17px}
.sl-open{display:none;align-items:center;gap:8px;min-height:48px;padding:0 20px;border:1px solid #c8d0d8;border-radius:100px;background:#fff;font:inherit;font-size:14px;font-weight:650;color:#121820;cursor:pointer}
.sl-open b{display:inline-grid;place-items:center;min-width:22px;height:22px;border-radius:11px;background:#143f78;color:#fff;font-size:12px}
.sl-active{display:flex;flex-wrap:wrap;gap:8px;margin-top:14px}
.sl-active button{display:inline-flex;align-items:center;gap:6px;min-height:48px;padding:0 16px;border:1px solid #cdd6e0;border-radius:100px;background:#f3f6fa;font:inherit;font-size:13px;color:#1d2d44;cursor:pointer}
.sl-grid{display:grid;grid-template-columns:repeat(auto-fill,minmax(min(100%,290px),1fr));column-gap:20px;row-gap:0;margin-top:22px}
.sl-card{display:grid;grid-template-rows:subgrid;grid-row:span 8;row-gap:0;align-content:start;border-radius:20px;padding:20px 20px 22px;margin-bottom:20px;background:#f4f6f8;min-width:0}
.sl-card>*{min-width:0}
.sl-photo{position:relative;aspect-ratio:4/3;background:#fff;border-radius:14px;overflow:hidden}
.sl-photo img{position:absolute;inset:8%;width:84%;height:84%;object-fit:contain;object-position:center}
.sl-type{margin-top:16px!important;font-size:12px;font-weight:650;color:#53708f;align-self:end}
.sl-card h3{font-size:18px;font-weight:720;line-height:1.4;margin-top:4px;letter-spacing:-.04em}
.sl-model{font-size:13px;color:#6b7580;letter-spacing:.03em;margin-top:4px!important;overflow-wrap:anywhere}
.sl-chips{display:flex;flex-wrap:wrap;align-content:flex-start;align-items:flex-start;gap:6px;margin-top:14px}
.sl-chips button{min-width:76px;min-height:48px;padding:5px 8px;border:1px solid #d3d9df;border-radius:8px;background:#fff;font:inherit;color:#4f5a65;line-height:1.25;cursor:pointer}
.sl-chips button b{display:block;font-size:13px;font-weight:650}
.sl-chips button small{display:block;font-size:11px}
.sl-chips button[aria-pressed=true]{border:1.5px solid #143f78;color:#132c4e;box-shadow:0 0 0 1px #143f7814}
.sl-chips button[aria-pressed=true] b{font-weight:760}
.sl-chips button.is-out{border-style:dashed;color:#a3abb3}
.sl-facts{margin:14px 0 0;font-size:13px}
.sl-facts div{display:flex;justify-content:space-between;gap:14px;padding:8px 0;border-top:1px solid #dfe4e9}
.sl-facts dd.is-none{color:#9aa3ac;font-weight:500}
.sl-facts dt{color:#6c7681;flex-shrink:0}
.sl-facts dd{margin:0;text-align:right;font-weight:600;color:#25313d;overflow-wrap:anywhere}
.sl-usp{margin:10px 0 0;padding:0;list-style:none;font-size:13px;color:#4f5a65;line-height:1.6}
.sl-usp li{position:relative;padding-left:12px}
.sl-usp li:before{content:'';position:absolute;left:0;top:.7em;width:4px;height:4px;border-radius:2px;background:#8fa3ba}
.sl-actions{display:flex;gap:8px;align-self:end;padding-top:18px}
.sl-btn{flex:1;display:inline-flex;align-items:center;justify-content:center;min-height:48px;padding:0 14px;border-radius:100px;border:1px solid #121820;font-size:14px;font-weight:680;color:#121820;background:#fff;white-space:nowrap}
.sl-btn.dark{background:#121820;color:#fff}
.sl-btn:hover{background:#234771;border-color:#234771;color:#fff}
.sl-empty{padding:60px 20px;text-align:center;color:#55606b;border:1px dashed #cfd6dd;border-radius:16px;margin-top:22px}
.sl-empty button{margin-top:14px;min-height:48px;padding:0 22px;border-radius:100px;border:1px solid #121820;background:#fff;font:inherit;font-weight:650;cursor:pointer}
.sl-note{margin-top:30px;font-size:13px;line-height:1.85;color:#5c6670}
.sl-guide{background:#f4f6f8;padding:56px 0}
.sl-guide-inner{display:flex;justify-content:space-between;align-items:center;gap:40px}
.sl-guide h2{font-size:clamp(24px,2.4vw,32px);font-weight:750;letter-spacing:-.05em;line-height:1.3}
.sl-guide p{margin-top:12px!important;color:#56616c;line-height:1.8}
.sl-guide-actions{display:flex;flex-wrap:wrap;gap:10px;flex-shrink:0}
.sl-guide-actions a{display:inline-flex;align-items:center;justify-content:center;min-height:52px;padding:0 26px;border-radius:100px;font-weight:680;font-size:15px;border:1px solid #121820}
.sl-guide-actions a.dark{background:#121820;color:#fff}
.sl-source{padding:26px 0 30px;font-size:11px;line-height:1.9;color:#7a838d}
.sl-source a{text-decoration:underline;display:inline-block;min-width:48px;text-align:center;padding:15px 0;margin:-15px 0}
.sl-backdrop{display:none}
@media(max-width:1100px){.sl-wrap{width:calc(100% - 64px)}.sl-body{grid-template-columns:230px minmax(0,1fr);gap:28px}}
@media(max-width:1024px){
.sl-body{display:block;padding-top:24px}
.sl-open{display:inline-flex}
.sl-filter{position:fixed;top:0;bottom:auto;left:0;height:100vh;height:100dvh;z-index:120;width:min(88vw,380px);max-height:none;background:#fff;padding:0;display:flex;flex-direction:column;transform:translateX(-102%);transition:transform .25s ease;box-shadow:0 0 40px #0003;visibility:hidden}
.sl-filter.is-open{transform:none;visibility:visible}
.sl-filter-head{padding:8px 8px 8px 20px;border-bottom:1px solid #e1e6eb}
.sl-close{display:inline-flex;align-items:center;justify-content:center;width:48px;height:48px;border:0;background:none;font-size:26px;line-height:1;cursor:pointer;color:#121820}
.sl-groups{flex:1;overflow:auto;padding:0 20px}
.sl-filter-foot{display:flex;gap:8px;padding:12px 20px calc(12px + env(safe-area-inset-bottom));border-top:1px solid #e1e6eb}
.sl-filter-foot button{flex:1;min-height:50px;border-radius:100px;font:inherit;font-weight:680;font-size:15px;cursor:pointer;border:1px solid #121820;background:#fff}
.sl-filter-foot .sl-apply{background:#121820;color:#fff;flex:2}
.sl-backdrop{position:fixed;inset:0;z-index:110;background:#0d1622a6}
.sl-backdrop.is-open{display:block}
html.sl-lock{overflow:hidden}
}
@media(min-width:1025px){.sl-close{display:none}}
@media(max-width:700px){.sl-wrap{width:calc(100% - 32px)}.sl-hero .sl-wrap{padding:24px 0 34px;min-height:0}.sl-hero:before{background:linear-gradient(180deg,#13284bf5 0,#13284be6 60%,#13284bb3),var(--sl-hero) 70% center/cover no-repeat}.sl-crumb{margin-bottom:16px}.sl-hero p.sl-lead{font-size:14px}.sl-hero-links a{flex:1;justify-content:center;padding:0 14px}.sl-grid{column-gap:14px}.sl-card{padding:14px 14px 16px;margin-bottom:14px}.sl-guide{padding:44px 0}.sl-guide-inner{flex-direction:column;align-items:flex-start;gap:22px}.sl-guide-actions{width:100%}.sl-guide-actions a{flex:1}}
@media(prefers-reduced-motion:reduce){.sl-filter{transition:none}}
"""

LIST_CSS = SMART_CSS + """
.sl-opt input[type=radio]{border-radius:50%}
.sl-opt input[type=radio]:checked{background:#fff;border-color:#143f78}
.sl-opt input[type=radio]:checked:after{width:10px;height:10px;margin:0;border:0;border-radius:50%;background:#143f78;transform:none}
.sl-hint{margin:6px 0 4px!important;font-size:12px;line-height:1.65;color:#6b7580}
"""

LIST_JS = r"""
(function(){'use strict';
var D=JSON.parse(document.getElementById('sl-data').textContent),P=D.P,G=D.G,dir=D.dir;
var $=function(s,r){return (r||document).querySelector(s)},$$=function(s,r){return Array.prototype.slice.call((r||document).querySelectorAll(s))};
var state={pg:''},sel={};G.forEach(function(g){state[g]=[]});
function has(p,m,t){return p.tags.indexOf(t)>-1||m.tags.indexOf(t)>-1}
function okModel(p,m,st){st=st||state;if(st.pg&&p.pages.indexOf(st.pg)<0)return false;
 for(var i=0;i<G.length;i++){var g=G[i],a=st[g];if(a.length&&!a.some(function(v){return has(p,m,g+'|'+v)}))return false}return true}
function okProduct(p,st){return p.models.some(function(m){return okModel(p,m,st)})}
function setModel(card,p,i){var m=p.models[i];sel[p.id]=i;
 var img=$('.sl-photo img',card);img.src=dir+m.img[0];img.width=m.img[1];img.height=m.img[2];img.alt=m.img[3];
 $('.sl-model',card).textContent=m.model||'-';
 $$('[data-f]',card).forEach(function(dd){var v=m.f[dd.getAttribute('data-f')];dd.textContent=v||'-';dd.classList.toggle('is-none',!v)});
 $$('.sl-chips button',card).forEach(function(b,j){b.setAttribute('aria-pressed',String(j===i))});
 var a=$('.sl-detail',card);if(a)a.href=p.detail.replace('{model}',encodeURIComponent(m.model))}
function labelOf(g,v){var i=$('input[name="'+g+'"][value="'+CSS.escape(v)+'"]');return i?i.closest('label').querySelector('span').textContent:v}
function render(){var n=0,act=state.pg?1:0;
 $$('.sl-group[data-page]').forEach(function(fs){fs.hidden=fs.getAttribute('data-page')!==state.pg});
 P.forEach(function(p){var card=document.getElementById('p-'+p.id),on=okProduct(p);card.hidden=!on;if(!on)return;n++;
  var cur=sel[p.id];if(!okModel(p,p.models[cur])){for(var i=0;i<p.models.length;i++)if(okModel(p,p.models[i])){setModel(card,p,i);break}}
  $$('.sl-chips button',card).forEach(function(b,j){b.classList.toggle('is-out',!okModel(p,p.models[j]))})});
 $('#sl-count').textContent=n;$('#sl-apply-count').textContent=n;$('#sl-empty').hidden=n>0;
 G.forEach(function(g){act+=state[g].length;$$('input[name="'+g+'"]').forEach(function(inp){var st={pg:state.pg};G.forEach(function(k){st[k]=k===g?[inp.value]:state[k]});
  var c=P.filter(function(p){return okProduct(p,st)}).length,lab=inp.closest('label');$('small',lab).textContent='('+c+')';
  var off=c===0&&!inp.checked;inp.disabled=off;lab.classList.toggle('is-off',off)})});
 var badge=$('#sl-open-count');badge.textContent=act;badge.hidden=!act;
 var on=state.pg?[['pg',state.pg]]:[];G.forEach(function(g){state[g].forEach(function(v){on.push([g,v])})});
 $('#sl-active').innerHTML=on.map(function(x){var l=labelOf(x[0],x[1]);return '<button type="button" data-g="'+x[0]+'" data-v="'+x[1].replace(/"/g,'&quot;')+'" aria-label="'+l.replace(/"/g,'&quot;')+' 필터 해제">'+l.replace(/</g,'&lt;')+' <span aria-hidden="true">×</span></button>'}).join('')}
function clearGroups(){G.forEach(function(g){state[g]=[]});$$('.sl-groups input[type=checkbox]').forEach(function(i){i.checked=false})}
$$('.sl-groups input[type=checkbox]').forEach(function(inp){inp.addEventListener('change',function(){var a=state[inp.name],i=a.indexOf(inp.value);if(inp.checked&&i<0)a.push(inp.value);if(!inp.checked&&i>-1)a.splice(i,1);render()})});
$$('input[name="pg"]').forEach(function(inp){inp.addEventListener('change',function(){if(!inp.checked)return;state.pg=inp.value;clearGroups();render()})});
function setPage(v){var r=$('input[name="pg"][value="'+CSS.escape(v)+'"]');if(r){r.checked=true;state.pg=v}}
function reset(){clearGroups();setPage('');render()}
$$('[data-reset]').forEach(function(b){b.addEventListener('click',reset)});
$('#sl-active').addEventListener('click',function(e){var b=e.target.closest('button');if(!b)return;var g=b.getAttribute('data-g');
 if(g==='pg'){reset();return}
 var inp=$('input[name="'+g+'"][value="'+CSS.escape(b.getAttribute('data-v'))+'"]');inp.checked=false;inp.dispatchEvent(new Event('change'))});
P.forEach(function(p){var card=document.getElementById('p-'+p.id);sel[p.id]=p.d;$$('.sl-chips button',card).forEach(function(b,j){b.addEventListener('click',function(){setModel(card,p,j)})})});
var q=new URLSearchParams(location.search).get('cat');if(q)setPage(q);
var panel=$('#sl-filter'),bd=$('#sl-backdrop'),opener=$('#sl-open'),mq=window.matchMedia('(max-width:1024px)');
function openF(){panel.classList.add('is-open');bd.classList.add('is-open');document.documentElement.classList.add('sl-lock');panel.setAttribute('role','dialog');panel.setAttribute('aria-modal','true');opener.setAttribute('aria-expanded','true');setTimeout(function(){$('.sl-close',panel).focus()},50)}
function closeF(){if(!panel.classList.contains('is-open'))return;panel.classList.remove('is-open');bd.classList.remove('is-open');document.documentElement.classList.remove('sl-lock');panel.removeAttribute('role');panel.removeAttribute('aria-modal');opener.setAttribute('aria-expanded','false');opener.focus({preventScroll:true})}
opener.addEventListener('click',openF);bd.addEventListener('click',closeF);$$('[data-close]').forEach(function(b){b.addEventListener('click',closeF)});
document.addEventListener('keydown',function(e){if(e.key==='Escape')closeF();if(e.key==='Tab'&&panel.classList.contains('is-open')){var f=$$('button,input:not([disabled])',panel).filter(function(x){return x.offsetParent!==null});if(!f.length)return;var a=f[0],z=f[f.length-1];if(e.shiftKey&&document.activeElement===a){e.preventDefault();z.focus()}else if(!e.shiftKey&&document.activeElement===z){e.preventDefault();a.focus()}}});
(mq.addEventListener?mq.addEventListener('change',function(){if(!mq.matches)closeF()}):0);
render();
})();
"""


def build_list(c):
    """제품 전체 목록 페이지 한 장(스마트 LCD·LED 사이니지·시스템에어컨 공통).
    c: slug, dir, label, eyebrow, lead, hero_img, links[(이름, 주소)], groups[{id, name, page, items[(값, 이름)]}],
       scope[(분류 값, 이름)] 또는 None, products, facts[(키, 이름)], chip_label, note, guide(제목, 글, [(이름, 주소, 진하게)]),
       source(HTML), title, desc, varies((schema.org 속성, 사양 키) 또는 None)
    products: [{id, name, type, pages, tags, usp, detail(주소, {model} 자리 가능) 또는 None, default,
                models: [{model, chip(굵게, 작게) 또는 None, img[파일, 가로, 세로, 대체문구], f{키: 값}, tags}]}]
    필터 값은 "그룹|값" 태그로 제품 또는 모델에 붙인다. 그룹 안은 OR, 그룹끼리는 AND."""
    prods, slug, idir = c["products"], c["slug"], c["dir"]
    url = f"{SITE}/{slug}/"
    nmodel = sum(len(p["models"]) for p in prods)
    for p in prods:
        for m in p["models"]:
            assert os.path.exists(f'{idir}/{m["img"][0]}'), m["img"][0]

    def count(gid, v):
        t = f"{gid}|{v}"
        return sum(1 for p in prods if t in p["tags"] or any(t in m["tags"] for m in p["models"]))

    def opt(name, typ, v, lab, n, checked=False):
        off = n == 0 and not checked
        return (f'<label class="sl-opt{" is-off" if off else ""}"><input type="{typ}" name="{name}" value="{esc(v, quote=True)}"'
                f'{" checked" if checked else ""}{" disabled" if off else ""}><span>{esc(lab)}</span><small>({n})</small></label>')

    scope = ""
    if c.get("scope"):
        scope = (
            '<fieldset class="sl-group"><legend>제품 분류</legend>' + opt("pg", "radio", "", "전체", len(prods), True)
            + "".join(opt("pg", "radio", v, lab, sum(1 for p in prods if v in p["pages"])) for v, lab in c["scope"])
            + '<p class="sl-hint">분류를 고르면 삼성전자 해당 목록과 같은 세부 필터가 나타납니다.</p></fieldset>'
        )
    groups = scope + "".join(
        f'<fieldset class="sl-group"' + (f' data-page="{g["page"]}" hidden' if g.get("page") else "") + f'><legend>{esc(g["name"])}</legend>'
        + "".join(opt(g["id"], "checkbox", v, lab, count(g["id"], v)) for v, lab in g["items"]) + "</fieldset>"
        for g in c["groups"]
    )
    filt = (
        '<aside class="sl-filter" id="sl-filter" aria-label="제품 필터"><div class="sl-filter-head"><h2>필터</h2>'
        '<button type="button" class="sl-reset" data-reset>초기화</button><button type="button" class="sl-close" data-close aria-label="필터 닫기">×</button></div>'
        f'<div class="sl-groups">{groups}</div>'
        '<div class="sl-filter-foot"><button type="button" data-reset>초기화</button><button type="button" class="sl-apply" data-close><span id="sl-apply-count">'
        f'{len(prods)}</span>개 제품 보기</button></div></aside>'
    )
    none = ' class="is-none"'

    def card(p):
        m = p["models"][p["default"]]
        chips = ""
        if any(x["chip"] for x in p["models"]):
            for i, x in enumerate(p["models"]):
                b, s = x["chip"] or (x["model"] or "-", "")
                chips += (f'<button type="button" aria-pressed="{"true" if i == p["default"] else "false"}" aria-label="{esc((b + " " + s).strip(), quote=True)} · {esc(x["model"], quote=True)}">'
                          f'<b>{esc(b)}</b>' + (f'<small>{esc(s)}</small>' if s else "") + "</button>")
        # 삼성 사양에 없는 값은 지어내지 않고 "-"로 두어 카드끼리 사양 줄을 맞춘다
        fl = "".join(f'<div><dt>{esc(t)}</dt><dd data-f="{k}"{"" if m["f"].get(k) else none}>{esc(m["f"].get(k) or "-")}</dd></div>' for k, t in c["facts"])
        usp = "".join(f"<li>{esc(u)}</li>" for u in p["usp"])
        acts = ""
        if p["detail"]:
            acts = f'<a class="sl-btn dark sl-detail" href="{esc(p["detail"].replace("{model}", m["model"]), quote=True)}">자세히 보기</a>'
        acts += '<a class="sl-btn" href="/#contact">상담하기</a>'
        return (
            f'<article class="sl-card" id="p-{p["id"]}"><div class="sl-photo"><img src="/{idir}/{m["img"][0]}" alt="{esc(m["img"][3], quote=True)}" width="{m["img"][1]}" height="{m["img"][2]}" loading="lazy" decoding="async"></div>'
            f'<p class="sl-type">{esc(p["type"])}</p><h3>{esc(p["name"])}</h3><p class="sl-model">{esc(m["model"] or "-")}</p>'
            f'<div class="sl-chips" role="group" aria-label="{esc(p["name"], quote=True)} {esc(c["chip_label"])}">{chips}</div>'
            f'<dl class="sl-facts">{fl}</dl><ul class="sl-usp">{usp}</ul>'  # 카드 안 8칸(subgrid) 수를 맞추려 빈 칸도 둔다
            + f'<div class="sl-actions">{acts}</div></article>'
        )

    cards = "".join(card(p) for p in prods)
    links = "".join(f'<a href="{h}">{esc(t)}</a>' for t, h in c["links"])
    hero = (
        f'<section class="sl-hero" style="--sl-hero:url({c["hero_img"]})"><div class="sl-wrap">'
        f'<p class="sl-crumb"><a href="/">홈</a><span>/</span><a href="/#biz">제품</a><span>/</span><span>{esc(c["label"])}</span></p>'
        f'<p class="sl-eyebrow">{esc(c["eyebrow"])}</p><h1>{esc(c["label"])}</h1>'
        f'<p class="sl-lead">{esc(c["lead"])}</p><div class="sl-hero-links"><a href="#sl-list">전체 제품 보기</a>{links}</div></div></section>'
    )
    listing = (
        f'<div class="sl-wrap sl-body" id="sl-list">{filt}<div class="sl-backdrop" id="sl-backdrop"></div><div class="sl-results">'
        f'<div class="sl-bar"><p class="sl-count" aria-live="polite">총 <b id="sl-count">{len(prods)}</b>개 제품</p>'
        '<button type="button" class="sl-open" id="sl-open" aria-controls="sl-filter" aria-expanded="false">필터 <b id="sl-open-count" hidden>0</b></button></div>'
        '<div class="sl-active" id="sl-active"></div>'
        f'<div class="sl-grid">{cards}</div>'
        '<div class="sl-empty" id="sl-empty" hidden><p>선택한 조건에 맞는 제품이 없습니다.</p><button type="button" data-reset>필터 초기화</button></div>'
        f'<p class="sl-note">{esc(c["note"])}</p></div></div>'
    )
    gh, gp, gacts = c["guide"]
    guide = (
        '<section class="sl-guide"><div class="sl-wrap sl-guide-inner"><div><p class="sl-eyebrow" style="color:#5f7897">INSTALLATION</p>'
        f'<h2>{esc(gh)}</h2><p>{esc(gp)}</p></div><div class="sl-guide-actions">'
        + "".join(f'<a{" class=" + chr(34) + "dark" + chr(34) if dark else ""} href="{h}">{esc(t)}</a>' for t, h, dark in gacts) + "</div></div></section>"
    )
    source = f'<div class="sl-wrap sl-source"><p>{c["source"]}</p></div>'
    jdata = {"dir": f"/{idir}/", "G": [g["id"] for g in c["groups"]], "P": [
        {"id": p["id"], "pages": p["pages"], "tags": p["tags"], "d": p["default"], "detail": p["detail"], "models": [
            {"model": m["model"], "img": m["img"], "f": m["f"], "tags": m["tags"]} for m in p["models"]]}
        for p in prods]}
    jtxt = json.dumps(jdata, ensure_ascii=False, separators=(",", ":")).replace("</", "<\\/")
    org = {k: v for k, v in BUSINESS.items() if k not in ("address",)}
    varies = c.get("varies")

    def group_ld(p):
        g = {"@type": "ProductGroup", "name": p["name"], "brand": {"@type": "Brand", "name": "Samsung"}}
        if varies:
            g["variesBy"] = varies[0]
        g["image"] = f'{SITE}/{idir}/{p["models"][p["default"]]["img"][0]}'
        g["hasVariant"] = [{"@type": "Product", "name": f'{p["name"]} {m["model"]}', "sku": m["model"], "model": m["model"],
                            **({"size": m["f"][varies[1]]} if varies and m["f"].get(varies[1]) else {})}
                           for m in p["models"] if m["model"]]
        return g

    ld = [
        org,
        {"@context": "https://schema.org", "@type": "CollectionPage", "@id": url + "#page", "url": url, "name": c["title"], "description": c["desc"],
         "publisher": {"@id": BUSINESS["@id"]},
         "mainEntity": {"@type": "ItemList", "numberOfItems": len(prods), "itemListElement": [
             {"@type": "ListItem", "position": i + 1, "item": group_ld(p)} for i, p in enumerate(prods)]}},
        breadcrumb_ld([("홈", "/"), (c["label"], f"/{slug}/")]),
    ]
    body = (
        f'<body class="cat-page sl-page">{HEADER}<main id="main" class="sl-main">' + hero + listing + guide + source + "</main>" + FOOTER
        + '<a class="floating-contact" href="/#contact"><span>↗</span><b>상담문의</b></a>'
        + f'<script type="application/json" id="sl-data">{jtxt}</script><script>{LIST_JS.strip()}</script></body></html>'
    )
    first = prods[0]["models"][prods[0]["default"]]["img"][0]
    page = head(c["title"], c["desc"], url, f"{idir}/{first}", "website", ld).replace(
        "</head>", f"<style>{LIST_CSS.strip()}</style></head>", 1) + body
    write(f"{slug}/index.html", page)


def smart_cm(m):
    return f'{m["cm"]}cm ({m["inch"]}인치)'


def smart_supp_source(prods):
    """목록 카드에 보완한 값의 출처 문구. 해당 사양이 없는 제품(전자종이 밝기 등)은 '해당 없음' 근거를 따로 적는다."""
    lab = {"res": "해상도", "bri": "밝기", "hours": "사용 시간"}
    groups = {}  # (해당 없음 여부, 항목, 출처 이름) 이 같은 모델은 한 줄로 묶고 모델별 출처 링크만 나열
    for p in prods:
        for m in p["models"]:
            s = SUPP_BY.get(m["model"])
            if not s:
                continue
            ks = "·".join(lab[k] for k in ("res", "bri", "hours") if k in s["list"])
            groups.setdefault((bool(s.get("na")), ks, s["srcName"].split(" (")[0]), []).append((m, s))
    filled, na = [], []
    for (is_na, ks, src), ms in groups.items():
        if len(ms) == 1:
            m, s = ms[0]
            txt = f'{esc(m["model"])}{"" if is_na else " " + ks} (<a href="{esc(s["src"], quote=True)}" target="_blank" rel="noopener">{esc(src)} ↗</a>)'
        else:
            links = " · ".join(f'<a href="{esc(s["src"], quote=True)}" target="_blank" rel="noopener">{m["inch"]}인치 ↗</a>' for m, s in ms)
            txt = f'{", ".join(esc(m["model"]) for m, _ in ms)}{"" if is_na else " " + ks} ({esc(src)}: {links})'
        (na if is_na else filled).append(txt)
    out = ""
    if filled:
        out += (f'</p><p>삼성전자 한국 제품 페이지 사양표에 없는 카드 사양은 같은 제품의 삼성전자 다른 나라 공식 자료로 보완했습니다: '
                + ", ".join(filled) + f'. 확인일: {esc(SUPP["checked"])}.')
    if na:
        out += ('</p><p>전자종이는 스스로 빛을 내지 않는 반사형 화면이라 삼성전자 사양서에도 밝기 값이 없어(N/A) 카드에 "해당 없음"으로 표기했습니다: '
                + ", ".join(na) + ".")
    return out


def build_smart_lcd():
    d = SMART
    prods = d["products"]
    nmodel = sum(len(p["models"]) for p in prods)
    assert nmodel == d["samsungModels"] and len(prods) == d["samsungCount"]
    F = d["filters"]
    type_label = dict(F["type"])
    # 사이즈 필터: 삼성 구간 이름 + 그 구간에 든 삼성 모델의 인치(모델명 기준, 계산·반올림 없음)
    inches = {v: sorted({m["inch"] for p in prods for m in p["models"] if m["size"] == v}) for v, _ in F["size"]}

    def opt_label(g, v, lab):
        if g == "size" and inches.get(v):
            return f'{lab} ({"·".join(str(i) for i in inches[v])}인치)'
        return lab

    titles = {"type": "유형", "size": "사이즈", "resolution": "해상도", "brightness": "밝기"}
    groups = [{"id": g, "name": t, "page": None, "items": [(v, opt_label(g, v, lab)) for v, lab in F[g]]} for g, t in titles.items()]
    items = [{
        "id": p["id"], "name": p["name"], "type": type_label[p["type"]], "pages": [], "tags": ["type|" + p["type"]], "usp": p["usp"],
        "detail": "/flip-pro/?model={model}" if p["flip"] else detail_links("lcd").get(p["id"]), "default": p["default"],
        "models": [{
            "model": m["model"], "chip": (f'{m["cm"]}cm', f'({m["inch"]}인치)'),
            "img": [m["img"][0], m["img"][1], m["img"][2], (f'{p["name"]} {m["model"]} ' + m["img"][3].replace(p["name"], "").strip()).strip()],
            "f": {"size": smart_cm(m), "res": m["res"], "bri": m["bri"], "hours": m["hours"]},
            "tags": [f"{g}|{m[g]}" for g in ("size", "resolution") if m[g]] + ["brightness|" + b for b in m["brightness"]]}
            for m in p["models"]]}
        for p in prods]
    build_list({
        "slug": "smart-lcd-signage", "dir": SMART_DIR, "label": PRODUCT_LABEL["signage"], "eyebrow": "SMART LCD SIGNAGE",
        "lead": f"삼성 스마트 사이니지 전 제품 {len(prods)}종, 사이즈별 {nmodel}개 모델을 한곳에 모았습니다. 유형·사이즈·해상도·밝기로 골라 보고, 설치 공간에 맞는 모델은 상담으로 함께 정하세요.",
        "hero_img": "/assets/hero/lcd-case.webp", "links": [("설계·시공 안내", "/signage/"), ("시공사례", "/cases/#signage")],
        "groups": groups, "scope": None, "products": items,
        "facts": [("size", "화면 크기"), ("res", "해상도"), ("bri", "밝기"), ("hours", "사용 시간")], "chip_label": "사이즈 선택",
        "note": "사이즈 버튼을 누르면 카드의 모델명·이미지·사양이 그 사이즈로 바뀝니다. cm 옆의 인치는 삼성 모델명 기준입니다. "
                "상담하기를 누르면 도입 상담 폼으로 이동합니다. 문의 내용에 카드의 모델명을 적어 주시면 더 빠르게 안내해 드립니다.",
        "guide": ("제품 선택부터 설치까지 함께합니다", "설치 공간의 크기와 밝기, 보는 거리를 확인한 뒤 알맞은 유형과 사이즈를 안내합니다.",
                  [("도입 상담", "/#contact", True), ("설계·시공 안내 보기", "/signage/", False)]),
        "source": f'제품 목록·이름·모델명·사양·이미지 출처: <a href="{d["source"]}" target="_blank" rel="noopener">삼성전자 스마트 사이니지 전체 제품</a> 및 각 모델 제품 페이지. 확인일: {d["checked"]}. '
                  '삼성전자 목록에 있는 품절 제품도 모두 포함했습니다. 공식 이미지는 제품 이해를 위한 자료이며 자사 시공실적이 아닙니다. 제품 외관·사양은 변경될 수 있습니다.'
                  + smart_supp_source(prods),
        "title": f"삼성 스마트 LCD 사이니지 전 제품 {len(prods)}종 | 유승토탈솔루션",
        "desc": (f"삼성 스마트 LCD 사이니지 전 제품 {len(prods)}종·{nmodel}개 모델. 단독형, 비즈니스TV, 비디오월, 실외용(창문형), 전자칠판, E Paper, "
                 f"스페이셜 사이니지를 유형·사이즈(cm·인치)·해상도·밝기로 찾아보세요. 도입 상담 (주)유승토탈솔루션 {PHONE}."),
        "varies": ("https://schema.org/size", "size"),
    })


# ---------------------------------------------------------------- LED 사이니지·시스템에어컨 전 제품 목록
# scripts/led-signage-data.json, system-aircon-data.json: 삼성 비즈니스 목록 페이지를 그대로 모은 자료(제품·모델·필터·사양·이미지).
# 필터는 삼성 목록처럼 제품 단위로 걸리고, 선택지(픽셀 피치·용량·색상·유형) 이름과 사양 값은 삼성 표기 그대로 쓴다.
LED = load("scripts/led-signage-data.json")
LED_DIR = "assets/led-signage"
AIR = load("scripts/system-aircon-data.json")
AIR_DIR = "assets/system-aircon"

# 대표 지시(2026-12-22): 우리가 취급하지 않는 시스템에어컨 품목은 목록·상세·사이트맵에서 뺀다.
# 수집 자료(json)는 삼성 원본 그대로 두고(제품·모델 수 확인용), 화면에 내보낼 때만 거른다.
AIR_DROP_PAGES = {"central", "cold"}  # 중앙공조, 콜드체인 시스템 분류 전체
AIR_DROP_IDS = {"G500155490", "G500135091", "G500124803"}  # GHP, 바닥상치형, DVM S GEO/WATER
AIR_DROP_OPTS = {("dvms1", "dvm-s-geo-water"), ("dvms1", "ghp"), ("dvms2", "floor")}  # 위 제품에만 걸리던 필터 선택지


def air_dropped(p):
    return p["id"] in AIR_DROP_IDS or any(x in AIR_DROP_PAGES for x in p["pages"])


def air_kept(d):
    """AIR 자료에서 취급하지 않는 품목·분류·필터를 뺀 사본."""
    pages = [pg for pg in d["pages"] if pg["id"] not in AIR_DROP_PAGES]
    prods = [p for p in d["products"] if not air_dropped(p)]
    groups = [{**g, "items": [it for it in g["items"] if (g["id"], it["v"]) not in AIR_DROP_OPTS]}
              for g in d["groups"] if g["page"] not in AIR_DROP_PAGES]
    return {**d, "pages": pages, "products": prods, "groups": groups}


def samsung_items(d, fam, keep=None):
    """삼성 목록 자료 -> build_list 제품·필터. 분류(page)마다 삼성 목록과 제품·모델 수가 같은지 확인한다.
    keep: 확인을 마친 뒤 화면에 내보낼 자료로 바꾸는 함수(취급하지 않는 품목 빼기) 또는 None"""
    for pg in d["pages"]:
        mine = [p for p in d["products"] if pg["id"] in p["pages"]]
        assert len(mine) == pg["samsungCount"] == pg["listCount"], (pg["id"], len(mine), pg["samsungCount"])
        assert sum(len(p["models"]) for p in mine) == pg["samsungModels"], pg["id"]
    if keep:
        d = keep(d)
    label = {pg["id"]: pg["label"] for pg in d["pages"]}
    multi = len(d["pages"]) > 1
    out = []
    for p in d["products"]:
        kinds = list(dict.fromkeys(t for v in p["type"].values() for t in v))
        parts = ([" / ".join(label[x] for x in p["pages"])] if multi else []) + ([" / ".join(kinds)] if kinds else [])
        models = []
        for m in p["models"]:
            a, b = m["o"]
            chip = None
            if a or b:
                # 같은 선택지 이름이 두 모델에 붙은 경우(예: 8.3 kW 두 가지)는 모델명으로 구분
                chip = (a or b, m["model"] if m["dup"] else (b if a else ""))
            models.append({"model": m["model"], "chip": chip, "img": m["img"] + [f'{p["name"]} {m["model"]}'.strip()], "f": m["f"], "tags": []})
        out.append({"id": p["id"], "name": p["name"], "type": " · ".join(parts) or "-", "pages": p["pages"], "tags": p["tags"],
                    "usp": p["usp"], "detail": p["detail"] or detail_links(fam).get(p["id"]), "default": p["default"], "models": models})
    groups = [{"id": g["id"], "name": g["name"], "page": g["page"] if multi else None, "items": [(it["v"], it["label"]) for it in g["items"]]}
              for g in d["groups"]]
    return out, groups


def samsung_source(d, what, scope="삼성전자 목록에 있는 품절 제품도 모두 포함했습니다."):
    pages = ", ".join(f'<a href="{pg["url"]}" target="_blank" rel="noopener">{esc(pg["label"])}</a>' for pg in d["pages"] if not pg.get("gnbOnly"))
    return (f'제품 목록·이름·모델명·사양·이미지 출처: 삼성전자 {what} 목록({pages}) 및 각 모델 제품 페이지. 확인일: {d["checked"]}. '
            f'{scope} 공식 이미지는 제품 이해를 위한 자료이며 자사 시공실적이 아닙니다. 제품 외관·사양은 변경될 수 있습니다.')


LIST_NOTE_TAIL = ("사양 값은 삼성전자 제품 페이지 표기 그대로이며, 삼성 사양표에 없는 값은 -로 두었습니다. "
                  "상담하기를 누르면 도입 상담 폼으로 이동합니다. 문의 내용에 카드의 모델명을 적어 주시면 더 빠르게 안내해 드립니다.")


def build_led_signage():
    items, groups = samsung_items(LED, "led")
    nmodel = sum(len(p["models"]) for p in items)
    build_list({
        "slug": "led-signage", "dir": LED_DIR, "label": "LED 사이니지", "eyebrow": "LED SIGNAGE",
        "lead": f"삼성 LED 사이니지 전 제품 {len(items)}종, 픽셀 피치별 {nmodel}개 모델을 한곳에 모았습니다. 유형·밝기·픽셀 피치로 골라 보고, 화면 크기와 설치 구조는 상담으로 함께 정하세요.",
        "hero_img": "/assets/hero/led.webp", "links": [("설계·시공 안내", "/led-display/"), ("시공사례", "/cases/#led-display")],
        "groups": groups, "scope": None, "products": items,
        "facts": [tuple(x) for x in LED["facts"]], "chip_label": "픽셀 피치 선택",
        "note": "픽셀 피치 버튼을 누르면 카드의 모델명·이미지·사양이 그 모델로 바뀝니다. " + LIST_NOTE_TAIL,
        "guide": ("화면 설계부터 설치까지 함께합니다", "설치 벽의 크기와 보는 거리, 밝기를 확인한 뒤 알맞은 픽셀 피치와 화면 구성을 안내합니다.",
                  [("도입 상담", "/#contact", True), ("설계·시공 안내 보기", "/led-display/", False)]),
        "source": samsung_source(LED, "LED 사이니지"),
        "title": f"삼성 LED 사이니지 전 제품 {len(items)}종 | 유승토탈솔루션",
        "desc": (f"삼성 LED 사이니지 전 제품 {len(items)}종·{nmodel}개 모델을 유형·밝기·픽셀 피치로 찾아보세요. "
                 f"모델별 픽셀 피치·밝기·리프레시 속도 비교, 도입 상담 (주)유승토탈솔루션 {PHONE}."),
        "varies": None,
    })


def build_system_aircon():
    items, groups = samsung_items(AIR, "air", air_kept)
    air = air_kept(AIR)
    nmodel = sum(len(p["models"]) for p in items)
    names = ", ".join(pg["label"] for pg in air["pages"])
    build_list({
        "slug": "system-air-conditioner", "dir": AIR_DIR, "label": "시스템에어컨", "eyebrow": "SYSTEM AIR CONDITIONER",
        "lead": f"유승토탈솔루션이 취급하는 삼성 시스템에어컨 {len(items)}종, 용량·유형별 {nmodel}개 모델을 한곳에 모았습니다. 분류를 고르면 삼성전자 목록과 같은 필터로 좁혀 볼 수 있고, 건물에 맞는 구성은 상담으로 함께 정하세요.",
        "hero_img": "/assets/hero/hvac.webp", "links": [("설계·시공 안내", "/system-aircon/"), ("시공사례", "/cases/#system-aircon")],
        "groups": groups, "scope": [(pg["id"], pg["label"]) for pg in air["pages"]], "products": items,
        "facts": [tuple(x) for x in AIR["facts"]], "chip_label": "옵션 선택",
        "note": "용량·색상·유형 버튼을 누르면 카드의 모델명·이미지·사양이 그 모델로 바뀝니다. 용량은 삼성전자 표기 그대로입니다. "
                "삼성 목록 두 곳에 함께 실린 제품은 카드 하나로 보여 주고 두 분류에 모두 표시했습니다. " + LIST_NOTE_TAIL,
        "guide": ("냉난방 설계부터 시공까지 함께합니다", "건물 용도와 면적, 배관 경로를 확인한 뒤 알맞은 실내기·실외기 구성과 용량을 안내합니다.",
                  [("도입 상담", "/#contact", True), ("설계·시공 안내 보기", "/system-aircon/", False)]),
        "source": samsung_source(air, "시스템에어컨", "삼성전자 목록 가운데 당사가 취급하는 품목만 실었고, 그 안의 품절 제품도 포함했습니다.")
        + " 솔루션 제품은 삼성전자 시스템에어컨 메뉴의 솔루션 제품 페이지에서 확인했습니다.",
        "title": f"삼성 시스템에어컨 취급 제품 {len(items)}종 | 유승토탈솔루션",
        "desc": (f"유승토탈솔루션이 취급하는 삼성 시스템에어컨 {len(items)}종·{nmodel}개 모델. {names}을 삼성 목록과 같은 필터로 찾아보세요. "
                 f"도입 상담 (주)유승토탈솔루션 {PHONE}."),
        "varies": None,
    })


# ---------------------------------------------------------------- 전 제품 상세 페이지(스마트 LCD·LED 사이니지·시스템에어컨 공통)
# Flip Pro 상세와 같은 틀: 갤러리(썸네일·크게 보기) + 옵션·모델 선택(사양 즉시 교체) + 견적문의 + 고정 탭[특장점·스펙·설치 안내·FAQ].
# scripts/detail-<lcd|led|air>.json: 삼성 각 제품 페이지에서 그대로 모은 자료(_work 의 수집 스크립트가 만든다).
#   특장점 = 삼성 원문 구성요소 순서·문구 그대로(줄바꿈만 살림), 스펙 = 모델별 삼성 사양표 전체, 이미지 = assets/<목록>/<제품>/*.webp
# 설치 안내·FAQ 는 삼성 제품 페이지에 없으므로 제품군 공통 자사 안내(지역 한정 표현·가격 없음).
DETAIL_JS = r"""
(function(){'use strict';
var D=JSON.parse(document.getElementById('fp-data').textContent),M=D.models;
var cur=null,view=0;
var $=function(s){return document.querySelector(s)},$$=function(s){return Array.prototype.slice.call(document.querySelectorAll(s))};
var esc=function(v){return String(v).replace(/[&<>"']/g,function(c){return{'&':'&amp;','<':'&lt;','>':'&gt;','"':'&quot;',"'":'&#39;'}[c]})};
function label(i){var a=(cur.gallery[i][1]||'').split(D.name).join('').split(cur.model).join('').replace(/^[\s·\-]+|[\s·\-]+$/g,'');return a||('이미지 '+(i+1))}
function pad(n){return String(n).padStart(2,'0')}
function drawGallery(){var g=cur.gallery,it=g[view],img=$('#fp-gallery-image');img.src='/'+it[0];img.alt=it[1];img.width=it[2];img.height=it[3];
 $$('#fp-thumbs button').forEach(function(b,i){b.setAttribute('aria-pressed',String(i===view))});
 var pos=pad(view+1)+' / '+pad(g.length);$('#fp-position').textContent=pos;$('#fp-zoom-count').textContent=pos;
 var z=$('#fp-zoom-image');z.src=img.src;z.alt=it[1];$('#fp-zoom-title').textContent=cur.model+' · '+label(view)}
function buildThumbs(){$('#fp-thumbs').innerHTML=cur.gallery.map(function(it,i){return '<button type="button" aria-pressed="false" aria-label="'+esc(label(i))+' 보기"><img src="/'+it[0]+'" alt="" width="'+it[2]+'" height="'+it[3]+'"><span>'+esc(label(i))+'</span></button>'}).join('');
 $$('#fp-thumbs button').forEach(function(b,i){b.onclick=function(){view=i;drawGallery()};b.onkeydown=function(e){var n=cur.gallery.length;if(['ArrowLeft','ArrowRight','ArrowUp','ArrowDown'].indexOf(e.key)>-1){e.preventDefault();view=(view+(e.key==='ArrowRight'||e.key==='ArrowDown'?1:n-1))%n;drawGallery();$$('#fp-thumbs button')[view].focus()}}})}
function specHTML(m){if(!m.specs.length)return '<p class="dt-nospec">삼성전자 제품 페이지에 공개된 사양표가 없습니다.</p>';return m.specs.map(function(g){return '<section class="fp-spec-group"><h3>'+esc(g[0])+'</h3><dl class="fp-spec-rows">'+g[1].map(function(r){return '<div class="fp-spec-row"><dt>'+esc(r[0])+'</dt><dd>'+esc(r[1]).replace(/\n/g,'<br>')+'</dd></div>'}).join('')+'</dl></section>'}).join('')}
function count(m){return m.specs.reduce(function(a,g){return a+g[1].length},0)}
function find(m,keys){keys=keys.split('|');for(var k=0;k<keys.length;k++)for(var i=0;i<m.specs.length;i++)for(var j=0;j<m.specs[i][1].length;j++)if(m.specs[i][1][j][0]===keys[k])return m.specs[i][1][j][1];return '—'}
function optText(m){return m.opt.join(' · ')}
function select(code,push){var m=M.filter(function(x){return x.model===code})[0];if(!m)return;var changed=!cur||cur.model!==m.model;cur=m;if(changed){view=0;buildThumbs()}
 $('#fp-selected-model').textContent=m.model;$('#fp-recap').textContent=(optText(m)===m.model?'':optText(m)+' · ')+m.model;
 $$('[data-opt]').forEach(function(b){b.setAttribute('aria-pressed',String(b.getAttribute('data-opt')===m.opt[0]))});
 $$('[data-model]').forEach(function(b){b.setAttribute('aria-pressed',String(b.getAttribute('data-model')===m.model))});
 $('#fp-spec-model').value=m.model;
 $$('[data-fact]').forEach(function(dd){var v=find(m,dd.getAttribute('data-fact'));dd.textContent=v;dd.parentNode.hidden=(v==='—')});
 $('#fp-spec-name').textContent=m.model;$('#fp-spec-label').textContent=(optText(m)===m.model?'':optText(m)+' · ')+'사양 '+count(m)+'개 항목';
 $('#fp-spec-content').innerHTML=specHTML(m);$('#fp-spec-link').href=m.url;$('#fp-nav-model').textContent=D.name+' · '+m.model;
 drawGallery();
 if(push){var u=new URL(location.href);u.searchParams.set('model',m.model);history.replaceState(null,'',u.pathname+u.search+u.hash)}}
$$('[data-opt]').forEach(function(b){b.onclick=function(){var v=b.getAttribute('data-opt'),m=M.filter(function(x){return x.opt[0]===v})[0];if(m)select(m.model,true)}});
$$('[data-model]').forEach(function(b){b.onclick=function(){select(b.getAttribute('data-model'),true)}});
$('#fp-spec-model').onchange=function(e){select(e.target.value,true)};
var dlg=$('#fp-dialog'),trig=null;function openZoom(e){trig=e.currentTarget;drawGallery();if(dlg.showModal)dlg.showModal()}
$('#fp-gallery-main').onclick=openZoom;$('#fp-zoom-open').onclick=openZoom;$('#fp-zoom-close').onclick=function(){dlg.close()};
dlg.addEventListener('close',function(){if(trig)trig.focus({preventScroll:true})});
function step(d){var n=cur.gallery.length;view=(view+d+n)%n;drawGallery()}
$('#fp-zoom-prev').onclick=function(){step(-1)};$('#fp-zoom-next').onclick=function(){step(1)};
dlg.addEventListener('keydown',function(e){if(e.key==='ArrowLeft'||e.key==='ArrowRight'){e.preventDefault();step(e.key==='ArrowRight'?1:-1)}});
dlg.addEventListener('click',function(e){if(e.target===dlg)dlg.close()});
var q=new URLSearchParams(location.search).get('model');
var start=M.filter(function(x){return x.model===q})[0]?q:D.default;cur=null;select(start,false);
var links=$$('.fp-nav nav a'),secs=links.map(function(a){return document.querySelector(a.getAttribute('href'))}),tick=false;
function nav(){var act=0;secs.forEach(function(s,i){if(s&&s.getBoundingClientRect().top<170)act=i});links.forEach(function(a,i){a.classList.toggle('active',i===act);if(i===act)a.setAttribute('aria-current','location');else a.removeAttribute('aria-current')});tick=false}
window.addEventListener('scroll',function(){if(!tick){requestAnimationFrame(nav);tick=true}},{passive:true});nav();
var vids=$$('.dt-video'),still=matchMedia('(prefers-reduced-motion: reduce)').matches;
if(vids.length&&!still&&'IntersectionObserver' in window){var io=new IntersectionObserver(function(es){es.forEach(function(e){var v=e.target;if(e.isIntersecting){var p=v.play();if(p&&p.catch)p.catch(function(){})}else v.pause()})},{rootMargin:'200px'});vids.forEach(function(v){io.observe(v)})}
})();
"""

DETAIL_CSS = """
.dt-above{font-size:15px;font-weight:650;color:#59636c;margin-bottom:14px}
.dt-feature-img{display:block;margin-top:8px}
.dt-feature-img img,.dt-item picture img{width:100%;height:auto;display:block}
.dt-video{display:block;width:100%;height:auto;background:#f4f6f8}
.dt-bleed{padding:0}
.dt-bleed .fp-wrap{width:100%;max-width:1440px}
.dt-items{display:grid;grid-template-columns:repeat(auto-fit,minmax(min(100%,300px),1fr));gap:40px 32px;margin-top:8px}
.dt-items.n1{grid-template-columns:1fr}
.dt-item h3{font-size:22px;font-weight:700;line-height:1.4;letter-spacing:-.04em;margin-top:20px}
.dt-item .dt-label{font-size:13px;font-weight:700;color:var(--fp-blue);margin-top:18px}
.dt-item .fp-lead{font-size:15px;margin-top:10px}
.dt-item .fp-sub{font-size:15px;margin-top:10px}
.dt-text-only{padding:80px 0 24px}
.dt-nospec{padding:28px 0;color:#59636c;font-size:15px}
.fp-grid.opts{grid-template-columns:repeat(auto-fill,minmax(96px,1fr))}
.fp-grid.models.many{max-height:236px;overflow:auto;padding:2px}
.dt-page .fp-grid button{min-height:48px;height:auto}
.dt-page .fp-zoom-open{min-height:48px;min-width:104px}
.dt-page .fp-spec-select select{min-height:48px}
.dt-page .fp-crumb{display:flex;flex-wrap:wrap;align-items:center;column-gap:4px}
.dt-page .fp-crumb a{display:inline-flex;align-items:center;min-height:48px;min-width:48px;justify-content:center}
.dt-page .fp-nav nav a{min-width:48px;min-height:48px;display:inline-flex;align-items:center;justify-content:center}
.dt-page .fp-nav-name{display:inline-flex;align-items:center;min-height:48px}
.dt-page .fp-nav-consult{display:inline-flex;align-items:center;justify-content:center;min-height:48px;min-width:48px}
.dt-page .fp-phone{display:inline-flex;align-items:center;min-height:48px}
.dt-page .floating-contact{min-height:48px;min-width:48px}
@media(max-width:800px){.dt-page .fp-nav-name{display:none}}
@media(max-width:700px){.dt-page .fp-nav-consult{display:none}.dt-page .fp-nav nav a{padding:0 4px}}
.fp-pdp h1{word-break:keep-all}
.dt-page .fp-facts div[hidden]{display:none}
@media(max-width:700px){.dt-items{gap:32px}.dt-item h3{font-size:19px}.dt-text-only{padding:56px 0 16px}}
"""

DETAIL_FAMILY = {
    "lcd": {
        "list": "smart-lcd-signage", "list_label": "스마트 LCD 사이니지", "category": "삼성 스마트 LCD 사이니지",
        "facts": [("화면 크기", "대각선 사이즈 (cm)|화면 크기"), ("해상도", "화면 해상도|해상도"), ("밝기", "밝기 (Typ)|밝기 (Typ.)|밝기"),
                  ("제품 크기 (가로x높이x깊이)", "제품(가로x높이x깊이)"), ("제품 무게", "제품 무게"),
                  ("소비전력", "소비전력 (On Mode)|소비전력 (Typical)"), ("제품 사용 시간", "제품 사용 시간")],
        "guide_h": "공간에 맞는 사이즈부터,<br>설치와 운영 안내까지.",
        "guide_p": "설치할 곳의 크기와 보는 거리, 밝기와 운영 시간을 확인하고<br>알맞은 모델과 설치 방식을 함께 정합니다.",
        "process": [
            ("도입 상담", "사용할 공간과 목적, 보는 거리,\n필요한 크기와 운영 시간을 확인합니다."),
            ("현장 확인·견적", "설치 벽면과 전원·네트워크, 브래킷·스탠드\n설치 조건을 확인하고 견적을 드립니다."),
            ("납품·설치", "설치 방식에 맞춰 납품·설치하고\n화면 출력과 연결 상태를 확인합니다."),
            ("사용 안내", "전원·입력 전환, 콘텐츠 재생 등\n기본 사용법을 안내합니다."),
        ],
        "faq": [
            ("어떤 사이즈를 골라야 하나요?",
             "설치할 벽면의 폭과 보는 사람과의 거리, 화면에 띄울 내용에 따라 달라집니다. 페이지 위쪽에서 사이즈나 모델을 고르면 화면 크기와 제품 크기·무게가 바로 바뀌니 먼저 비교해 보시고, 설치 공간을 알려 주시면 알맞은 사이즈를 함께 정해 드립니다."),
            ("일반 TV 대신 사이니지를 쓰는 이유가 무엇인가요?",
             "사이니지는 매장·로비·사무실처럼 오래 켜 두는 업무 환경을 위해 만든 제품입니다. 모델마다 하루 사용 가능 시간, 밝기, 원격 관리 기능이 다르니 스펙 탭의 '제품 사용 시간'·'밝기' 항목을 확인해 주세요."),
            ("벽걸이 말고 스탠드나 천장형으로도 설치할 수 있나요?",
             "제품과 설치 장소에 따라 벽걸이, 스탠드, 천장 거치 등 여러 방식이 가능합니다. 스펙 탭의 VESA 규격·제품 무게를 바탕으로 벽면 구조와 하중을 확인한 뒤 설치 방식을 정합니다."),
            ("콘텐츠는 어떻게 바꾸나요?",
             "모델에 따라 USB·네트워크 재생, 삼성 콘텐츠 관리 솔루션, 휴대폰 앱 연결 등 지원 방식이 다릅니다. 선택한 모델의 지원 기능은 특장점과 스펙 탭에서 확인할 수 있고, 운영 방식에 맞는 구성은 상담 때 함께 정해 드립니다."),
            ("여러 대를 한꺼번에 설치할 수 있나요?",
             "네. 설치 장소와 대수, 동시 재생 여부를 알려 주시면 배치와 설치 일정을 함께 계획합니다."),
            ("페이지의 사양은 어디에서 가져왔나요?",
             "삼성전자 공식 제품 페이지에 공개된 선택 모델의 사양을 그대로 옮겼습니다. 제품 사양은 변경될 수 있으니 스펙 탭 아래의 공식 정보 링크에서 최신 내용을 확인해 주세요."),
        ],
        "consult_h": "공간에 맞는 사이니지,<br>상담으로 함께 정하세요.",
        "consult_p": "설치할 공간과 사용 목적, 필요한 사이즈를 알려주세요.<br>알맞은 모델과 설치 방식을 함께 검토하겠습니다.",
    },
    "led": {
        "list": "led-signage", "list_label": "LED 사이니지", "category": "삼성 LED 사이니지",
        "facts": [("픽셀 피치", "픽셀 피치|Pixel Pitch"), ("LED 구성", "LED 구성 (Pixel Configuration)|Pixel Configuration"),
                  ("밝기", "밝기|Brightness"), ("명암비", "명암비|Contrast Ratio"), ("리프레시 속도", "리프레시 속도|Refresh Rate"),
                  ("소비전력 (최대)", "소비전력 (Max)|Power Consumption (Max)"), ("제품 크기 (가로x높이x깊이)", "제품(가로x높이x깊이)"),
                  ("동작 온도", "동작온도|Working Temperature")],
        "guide_h": "보는 거리에 맞는 픽셀 피치부터,<br>구조물과 화면 조정까지.",
        "guide_p": "설치 벽면의 크기와 구조, 보는 거리를 실측하고<br>알맞은 픽셀 피치와 화면 구성을 함께 정합니다.",
        "process": [
            ("현장 확인", "설치 벽면의 크기와 구조, 보는 거리,\n전원·신호 경로를 확인합니다."),
            ("화면 설계·견적", "픽셀 피치와 캐비닛 수, 화면 비율과\n구조물을 설계하고 견적을 드립니다."),
            ("구조물·설치", "구조물과 캐비닛을 설치하고\n배선과 화면 보정을 마칩니다."),
            ("운영 안내", "화면 켜고 끄기, 입력 전환, 콘텐츠 재생 등\n운영 방법을 안내합니다."),
        ],
        "faq": [
            ("픽셀 피치는 어떻게 고르나요?",
             "픽셀 피치는 LED 소자 사이의 간격으로, 값이 작을수록 가까이에서 봐도 화면이 촘촘합니다. 보는 사람과 화면 사이의 거리, 화면 크기, 띄울 콘텐츠를 함께 고려해 정합니다. 페이지 위쪽에서 픽셀 피치를 바꾸면 해상도·밝기 등 사양이 바로 바뀝니다."),
            ("화면 크기는 어떻게 정해지나요?",
             "LED 사이니지는 캐비닛(모듈 묶음)을 가로·세로로 이어 붙여 화면을 만듭니다. 설치 벽면의 폭과 높이, 원하는 화면 비율에 맞춰 캐비닛 수를 정하며, 스펙 탭의 캐비닛 크기와 해상도로 완성 화면을 가늠할 수 있습니다."),
            ("설치 전에 무엇을 확인해야 하나요?",
             "벽면 구조와 하중, 전원 용량, 신호선 경로, 점검 공간을 확인합니다. 현장을 실측한 뒤 구조물과 배선 계획을 함께 안내해 드립니다."),
            ("밝은 로비나 창가에도 쓸 수 있나요?",
             "모델마다 밝기가 다릅니다. 스펙 탭의 밝기 항목을 확인하시고, 설치 장소의 조명과 외광 조건을 알려 주시면 알맞은 모델을 함께 고르겠습니다."),
            ("콘텐츠는 어떻게 재생하나요?",
             "모델에 따라 전용 컨트롤러나 플레이어, 외부 입력으로 재생합니다. 지원 방식은 특장점과 스펙 탭에서 확인할 수 있고, 운영 방식에 맞는 구성은 상담 때 함께 정해 드립니다."),
            ("페이지의 사양은 어디에서 가져왔나요?",
             "삼성전자 공식 제품 페이지에 공개된 선택 모델의 사양을 그대로 옮겼습니다. 제품 사양은 변경될 수 있으니 스펙 탭 아래의 공식 정보 링크에서 최신 내용을 확인해 주세요."),
        ],
        "consult_h": "벽면에 맞는 LED 화면,<br>설계부터 함께 하세요.",
        "consult_p": "설치할 벽면의 크기와 보는 거리를 알려주세요.<br>알맞은 픽셀 피치와 화면 구성을 함께 검토하겠습니다.",
    },
    "air": {
        "list": "system-air-conditioner", "list_label": "시스템에어컨", "category": "삼성 시스템에어컨",
        "facts": [("냉방 능력", "정격 냉방 [kW]|냉방 성능 (최소/정격/최대) [kW]|냉방"),
                  ("난방 능력", "정격 난방 [kW]|난방 성능 (최소/정격/최대) [kW]|정격 난방|난방"),
                  ("냉방 소비전력", "냉방 소비전력 (최소/정격/최대)|통합 냉방 소비전력"),
                  ("제품 치수 (WxHxD)", "제품 치수 (WxHxD)|제품 치수 (W×H×D)"), ("제품 중량", "제품 중량"),
                  ("냉매", "냉매 종류"), ("배관 지름 (액관/가스관)", "액관 지름 (Φ, mm)")],
        "guide_h": "건물에 맞는 구성부터,<br>시공과 사용 안내까지.",
        "guide_p": "공간의 용도와 면적, 천장 구조와 배관 경로를 확인하고<br>알맞은 실내기·실외기 구성과 용량을 함께 정합니다.",
        "process": [
            ("현장 확인", "공간 면적과 용도, 천장 구조,\n실외기 위치와 전원 조건을 확인합니다."),
            ("설계·견적", "냉난방 부하를 고려해 실내기·실외기\n구성과 용량을 정하고 견적을 드립니다."),
            ("시공", "배관·배선과 실내기·실외기를 설치하고\n시운전으로 정상 작동을 확인합니다."),
            ("사용 안내", "리모컨·제어기 사용법과\n필터 관리 등 기본 관리를 안내합니다."),
        ],
        "faq": [
            ("용량은 어떻게 정하나요?",
             "공간의 면적뿐 아니라 용도, 사람 수, 창의 크기와 방향, 천장 높이에 따라 필요한 냉난방 능력이 달라집니다. 페이지 위쪽에서 용량·옵션을 고르면 냉방·난방 능력 등 사양이 바로 바뀌니 비교해 보시고, 현장을 확인한 뒤 알맞은 용량을 함께 정해 드립니다."),
            ("실내기와 실외기는 어떻게 조합하나요?",
             "실내기 종류(천장형·벽걸이·스탠드·덕트형 등)와 대수, 건물 구조에 맞춰 실외기를 정합니다. 여러 실내기를 실외기 한 대에 연결하는 구성도 있으며, 배관 길이와 설치 위치를 함께 확인합니다."),
            ("기존 에어컨을 교체할 수 있나요?",
             "네. 기존 배관과 전원, 천장 개구부를 재사용할 수 있는지 현장에서 확인한 뒤 교체 방법을 안내합니다."),
            ("공사 중에도 영업이나 업무를 할 수 있나요?",
             "공간 규모와 공정에 따라 다릅니다. 현장을 확인한 뒤 구역을 나눠 진행하는 방법 등 일정을 함께 계획합니다."),
            ("설치 후 관리는 어떻게 하나요?",
             "필터 청소 등 기본 관리 방법을 사용 안내 때 알려 드리고, 사용 중 문의도 이어서 상담해 드립니다."),
            ("페이지의 사양은 어디에서 가져왔나요?",
             "삼성전자 공식 제품 페이지에 공개된 선택 모델의 사양을 그대로 옮겼습니다. 제품 사양은 변경될 수 있으니 스펙 탭 아래의 공식 정보 링크에서 최신 내용을 확인해 주세요."),
        ],
        "consult_h": "건물에 맞는 냉난방,<br>설계부터 함께 하세요.",
        "consult_p": "공간의 용도와 면적, 설치 조건을 알려주세요.<br>알맞은 실내기·실외기 구성을 함께 검토하겠습니다.",
    },
}
DETAIL = {f: (load(f"scripts/detail-{f}.json") if os.path.exists(f"scripts/detail-{f}.json") else None) for f in DETAIL_FAMILY}
for _d in DETAIL.values():
    for _p in (_d or {}).get("products", []):
        for _m in _p["models"]:
            _added = supp_specs(_m)
            if _added:
                _p.setdefault("supp", []).append(_added)
# 취급하지 않는 시스템에어컨 품목(위 AIR_DROP_*)은 상세 페이지를 만들지 않고, 예전 주소는 목록으로 보낸다.
AIR_PAGES_OF = {p["id"]: p["pages"] for p in AIR["products"]}
DETAIL_GONE = []  # [(가족, 예전 상세 주소)]
if DETAIL["air"]:
    _keep = []
    for p in DETAIL["air"]["products"]:
        if air_dropped({"id": p["id"], "pages": AIR_PAGES_OF[p["id"]]}):
            DETAIL_GONE.append(("air", f'/{DETAIL_FAMILY["air"]["list"]}/{p["slug"]}/'))
        else:
            _keep.append(p)
    DETAIL["air"] = {**DETAIL["air"], "products": _keep}
# 남겨 둔 제어기·솔루션 상세에서 취급하지 않는 설비(콜드체인·중앙공조·칠러·FCU)를 설명하는 문단과 구성도만 뺀다.
# {슬러그: {기능 순번: (구성도 이미지 삭제 여부, [desc 에서 지울 문단])}}
AIR_SCRUB = {
    "aim-b30n": {7: (True, [])},
    "aim-b30npp": {7: (True, [])},
    "sac-solution-ast-bl1a": {
        2: (True, ["중앙공조 관리효율화\n\n\n냉동기, 공조기의 최적 제어를 통해 중앙공조\n에너지 절감을 실현합니다.\n\n"
                   "실시간으로 부하 열량을 감지하여, 중앙공조\n시스템 전체의 효율을 개선합니다.\n\n"]),
        3: (False, ["통합 관제 화면\n\n\n개별/중앙공조 통합 관리가 단일 화면으로\n가능한 ONE VIEW 관제 화면으로 운영\n효율성이 뛰어납니다.\n\n"]),
    },
    "sac-solution-aim-d01an": {
        0: (False, ["DVM Chiller 제어 및 모니터링\n· DMS2.5에서는 DVM CHILLER와 FCU kit를 함께 제어 및 모니터링\n"
                    "· DMS2.5의 “복합공조 로직”을 이용하여 DVM Chiller와 FCU kit의 동작을 연동\n\n"]),
    },
}
if DETAIL["air"]:
    for p in DETAIL["air"]["products"]:
        for _i, (_noimg, _cuts) in AIR_SCRUB.get(p["slug"], {}).items():
            _f = p["features"][_i]
            if _noimg:
                _f["img"] = None
            for _c in _cuts:
                assert _c in _f["head"]["desc"], (p["slug"], _i, _c[:20])
                _f["head"]["desc"] = _f["head"]["desc"].replace(_c, "")


def detail_url(fam, p):
    return f'/{DETAIL_FAMILY[fam]["list"]}/{p["slug"]}/'


def detail_links(fam):
    """목록 카드의 자세히 보기 주소: {제품 id: '/목록/제품/?model={model}'}"""
    d = DETAIL.get(fam)
    return {p["id"]: detail_url(fam, p) + "?model={model}" for p in d["products"]} if d else {}


def detail_text(s):
    """삼성 원문 문구: 줄바꿈만 <br> 로 살리고 나머지는 이스케이프"""
    return esc(s).replace("\n", "<br>")


def detail_picture(i, cls="", fallback=""):
    """fallback: 원문 alt 가 빈 내용 이미지에 넣을 짧은 설명(장식 이미지는 빈 값 유지)"""
    if not i or not i.get("pc"):
        return ""
    if i.get("video"):
        return (f'<video class="dt-video {cls}" src="/{i["video"]}" poster="/{i["pc"]}" width="{i["w"]}" height="{i["h"]}" muted loop playsinline '
                f'preload="none" aria-label="{esc(i.get("alt") or "제품 기능 소개 영상", quote=True)}"></video>')
    src = f'<source media="(max-width:700px)" srcset="/{i["mo"]}">' if i.get("mo") else ""
    return (f'<picture class="{cls}">{src}<img src="/{i["pc"]}" alt="{esc(i.get("alt") or fallback, quote=True)}" width="{i["w"]}" height="{i["h"]}" '
            'loading="lazy" decoding="async"></picture>')


def detail_merge(feats):
    """빈 구성요소를 빼고, 문구만 있는 상자는 바로 뒤의 문구 없는 이미지 묶음의 제목으로 합친다."""
    comps = []
    for c in feats:
        h = c["head"]
        has_text = any(h[k] for k in ("above", "title", "below", "desc", "disc"))
        items = [it for it in c["items"] if it.get("img") or it.get("title") or it.get("desc") or it.get("label")]
        if not has_text and not c.get("img") and not items:
            continue
        comps.append({"head": dict(h), "img": c.get("img"), "items": items, "kind": c["kind"], "has_text": has_text})
    merged = []
    for c in comps:
        prev = merged[-1] if merged else None
        if prev and prev["has_text"] and not prev["img"] and not prev["items"] and not c["has_text"] and (c["img"] or c["items"]):
            prev["img"], prev["items"], prev["kind"] = c["img"], c["items"], c["kind"]
            continue
        merged.append(c)
    return merged


def detail_features(feats, pname=""):
    merged = detail_merge(feats)
    total = len(merged)
    secs = []
    for n, c in enumerate(merged, 1):
        h = c["head"]
        soft = " soft" if n % 2 == 0 else ""
        sid = ' id="features"' if n == 1 else ""
        heading = ""
        if c["has_text"]:
            heading = (
                f'<div class="fp-heading"><p class="fp-eyebrow">FEATURE {n:02d} / {total:02d}</p>'
                + (f'<p class="dt-above">{detail_text(h["above"])}</p>' if h["above"] else "")
                + (f'<h2>{detail_text(h["title"])}</h2>' if h["title"] else "")
                + (f'<p class="fp-sub">{detail_text(h["below"])}</p>' if h["below"] else "")
                + (f'<p class="fp-lead">{detail_text(h["desc"])}</p>' if h["desc"] else "") + "</div>"
            )
        title = re.sub(r"\s+", " ", h["title"] or "").strip()
        alt = f"{pname} {title}".strip() if title else f"{pname} 기능 소개 이미지".strip()
        media = detail_picture(c["img"], "dt-feature-img", alt) if c["img"] else ""
        items = ""
        if c["items"]:
            cards = []
            for it in c["items"]:
                cards.append(
                    '<article class="dt-item">' + detail_picture(it.get("img"))
                    + (f'<p class="dt-label">{detail_text(it["label"])}</p>' if it.get("label") and it["label"] != it.get("title") else "")
                    + (f'<p class="dt-above">{detail_text(it["above"])}</p>' if it.get("above") else "")
                    + (f'<h3>{detail_text(it["title"])}</h3>' if it.get("title") else "")
                    + (f'<p class="fp-sub">{detail_text(it["below"])}</p>' if it.get("below") else "")
                    + (f'<p class="fp-lead">{detail_text(it["desc"])}</p>' if it.get("desc") else "")
                    + (f'<p class="fp-footnote">{detail_text(it["disc"])}</p>' if it.get("disc") else "") + "</article>"
                )
            items = f'<div class="dt-items n{min(len(cards), 3)}">{"".join(cards)}</div>'
        foot = f'<p class="fp-footnote">{detail_text(h["disc"])}</p>' if h["disc"] else ""
        if not c["has_text"] and not items:
            secs.append(f'<section class="fp-feature dt-bleed"{sid}><div class="fp-wrap">{media}</div></section>')
        elif c["has_text"] and not media and not items:
            secs.append(f'<section class="fp-feature dt-text-only{soft}"{sid}><div class="fp-wrap">{heading}{foot}</div></section>')
        else:
            secs.append(f'<section class="fp-feature{soft}"{sid}><div class="fp-wrap">{heading}{media}{items}{foot}</div></section>')
    if not secs:
        secs.append('<section class="fp-feature" id="features"><div class="fp-wrap"><div class="fp-heading"><p class="fp-eyebrow">FEATURES</p>'
                    '<h2>특장점</h2><p class="fp-lead">삼성전자 제품 페이지에 공개된 특장점 소개가 없는 제품입니다. 사양은 아래 스펙에서 확인하세요.</p></div></div></section>')
    return secs


def build_detail(fam, p, checked):
    F = DETAIL_FAMILY[fam]
    models = p["models"]
    by = {m["model"]: m for m in models}
    dm = by.get(p["default"]) or models[0]
    path = detail_url(fam, p)
    url = SITE + path
    name = p["name"]
    for m in models:
        assert m["gallery"], (name, m["model"])
        for it in m["gallery"]:
            assert os.path.exists(it[0]), it[0]

    def fact(m, keys):
        for k in keys.split("|"):
            for _, rows in m["specs"]:
                for kk, v in rows:
                    if kk == k:
                        return v
        return "—"
    facts_def = [(t, k) for t, k in F["facts"] if any(fact(m, k) != "—" for m in models)]
    # 삼성 원본에 없는 값은 — 로 두지 않고 그 줄을 숨긴다(모델을 바꾸면 스크립트가 다시 판단)
    facts = "".join(f'<div{" hidden" if fact(dm, k) == "—" else ""}><dt>{esc(t)}</dt><dd data-fact="{esc(k, quote=True)}">{esc(fact(dm, k))}</dd></div>' for t, k in facts_def)

    def glabel(m, it):
        a = it[1].replace(name, "").replace(m["model"], "").strip(" ·-")
        return a or "이미지"
    g0 = dm["gallery"]
    thumbs = "".join(
        f'<button type="button" aria-pressed="{"true" if i == 0 else "false"}" aria-label="{esc(glabel(dm, it), quote=True)} 보기">'
        f'<img src="/{it[0]}" alt="" width="{it[2]}" height="{it[3]}"><span>{esc(glabel(dm, it))}</span></button>'
        for i, it in enumerate(g0)
    )
    optvals = list(dict.fromkeys(m["opt"][0] for m in models))
    opt_field = ""
    if not all(m["opt"][0] == m["model"] for m in models) and len(optvals) > 1:
        opt_field = (f'<fieldset><legend>{esc(p["optNames"][0])}</legend><div class="fp-grid opts">'
                     + "".join(f'<button type="button" data-opt="{esc(v, quote=True)}" aria-pressed="{"true" if v == dm["opt"][0] else "false"}">{esc(v)}</button>' for v in optvals)
                     + "</div></fieldset>")
    model_btns = "".join(
        f'<button type="button" data-model="{esc(m["model"], quote=True)}" aria-pressed="{"true" if m is dm else "false"}">{esc(m["model"])}</button>' for m in models
    )
    many = " many" if len(models) > 8 else ""

    def olabel(m):
        t = " · ".join(x for x in m["opt"] if x)
        return "" if (not t or t == m["model"]) else t + " · "
    recap = olabel(dm) + dm["model"]
    nspec = sum(len(r) for _, r in dm["specs"])
    pdp = (
        '<section class="fp-pdp" aria-labelledby="fp-title"><div class="fp-gallery">'
        f'<div class="fp-thumbs" id="fp-thumbs" role="group" aria-label="제품 이미지 선택">{thumbs}</div>'
        f'<button class="fp-gallery-main" id="fp-gallery-main" type="button" aria-label="선택한 제품 이미지 크게 보기"><img id="fp-gallery-image" src="/{g0[0][0]}" alt="{esc(g0[0][1], quote=True)}" width="{g0[0][2]}" height="{g0[0][3]}" fetchpriority="high"></button>'
        '<button class="fp-zoom-open" id="fp-zoom-open" type="button">크게 보기 ⤢</button>'
        f'<span class="fp-position" id="fp-position" aria-live="polite">01 / {len(g0):02d}</span></div>'
        f'<div class="fp-summary"><p class="fp-category">{esc(F["category"])}</p>'
        f'<h1 id="fp-title">{esc(name)}</h1><p class="fp-model" id="fp-selected-model" aria-live="polite">{esc(dm["model"])}</p>'
        '<div class="fp-options">' + opt_field
        + f'<fieldset><legend>모델 ({len(models)})</legend><div class="fp-grid models{many}">{model_btns}</div></fieldset></div>'
        f'<dl class="fp-facts">{facts}</dl>'
        f'<div class="fp-recap" aria-live="polite"><span>선택 제품</span><b id="fp-recap">{esc(recap)}</b></div>'
        '<a class="fp-quote" href="/#contact">견적문의</a>'
        '<p class="fp-quote-caption">유승토탈솔루션의 기존 도입 상담 폼으로 연결됩니다.<br>문의 내용에 선택한 모델명을 적어 주시면 더 빠르게 안내해 드립니다.</p></div></section>'
    )
    pnav = (
        f'<div class="fp-nav"><div class="fp-nav-inner"><a class="fp-nav-name" id="fp-nav-model" href="#main">{esc(name)} · {esc(dm["model"])}</a>'
        '<nav aria-label="제품 상세 메뉴"><a class="active" href="#features">특장점</a><a href="#specs">스펙</a><a href="#guide">설치 안내</a><a href="#faq">FAQ</a></nav>'
        '<a href="#consult" class="fp-nav-consult">견적문의</a></div></div>'
    )
    secs = detail_features(p["features"], name)
    model_opts = "".join(
        f'<option value="{esc(m["model"], quote=True)}"{" selected" if m is dm else ""}>{esc(olabel(m) + m["model"])}</option>' for m in models)
    spec_html = flip_spec_html(dm) if dm["specs"] else '<p class="dt-nospec">삼성전자 제품 페이지에 공개된 사양표가 없습니다.</p>'
    label = olabel(dm) + f"사양 {nspec}개 항목"
    specs = (
        '<section class="fp-specs" id="specs"><div class="fp-wrap"><div class="fp-spec-heading"><div><p class="fp-eyebrow">SPECIFICATIONS</p><h2>스펙</h2></div>'
        f'<div class="fp-spec-select"><label for="fp-spec-model">모델</label><select id="fp-spec-model">{model_opts}</select></div></div>'
        f'<div class="fp-spec-bar"><strong id="fp-spec-name">{esc(dm["model"])}</strong><span id="fp-spec-label" aria-live="polite">{esc(label)}</span></div>'
        f'<div id="fp-spec-content" aria-live="polite">{spec_html}</div>'
        '<p class="fp-footnote fp-spec-source">* 삼성전자 공식 제품 페이지에 공개된 선택 모델의 사양을 그대로 옮겼습니다. 모델마다 공개된 항목 수가 다릅니다. '
        f'제품 사양은 변경될 수 있습니다. <a id="fp-spec-link" href="{esc(dm["url"], quote=True)}" target="_blank" rel="noopener">선택 모델 공식 정보 확인 ↗</a></p></div></section>'
    )
    steps = "".join(
        f'<article><span>{i + 1:02d}</span><h3>{esc(n)}</h3><p>{esc(d).replace(chr(10), "<br>")}</p></article>' for i, (n, d) in enumerate(F["process"])
    )
    guide = (
        '<section class="fp-guide" id="guide"><div class="fp-wrap"><div class="fp-heading"><p class="fp-eyebrow">INSTALLATION WITH YUSEUNG</p>'
        f'<h2>{F["guide_h"]}</h2><p class="fp-lead">{F["guide_p"]}</p></div>'
        f'<div class="fp-steps">{steps}</div></div></section>'
    )
    faq = (
        '<section class="fp-faq" id="faq"><div class="fp-wrap"><div class="fp-heading"><p class="fp-eyebrow">QUESTIONS &amp; ANSWERS</p><h2>자주 묻는 질문</h2></div><div class="fp-faq-list">'
        + "".join(f'<details><summary>{esc(q)}<span aria-hidden="true">+</span></summary><p>{esc(a)}</p></details>' for q, a in F["faq"])
        + "</div></div></section>"
    )
    consult = (
        '<section class="fp-consult" id="consult"><div class="fp-wrap fp-consult-inner"><div><p class="fp-eyebrow">YUSEUNG TOTAL SOLUTION</p>'
        f'<h2>{F["consult_h"]}</h2><p class="fp-consult-text">{F["consult_p"]}</p></div>'
        f'<div class="fp-consult-actions"><a href="/#contact" class="fp-light">도입 상담 신청 ↗</a><a class="fp-phone" href="{PHONE_TEL}">{PHONE}</a><span>유승토탈솔루션 대표전화</span></div></div></section>'
    )
    source = (
        f'<div class="fp-source fp-wrap"><p>제품 설명·사양·제품 이미지 출처: <a href="{esc(p["src"], quote=True)}" target="_blank" rel="noopener">삼성전자 공식 {esc(name)} 제품 페이지 ↗</a> '
        f'({len(models)}개 모델). 확인일: {checked}.</p>'
        + (f'<p>삼성전자 이 제품 페이지가 확인일 현재 열리지 않아, 특장점과 제품 이미지는 같은 제품군인 '
           f'<a href="{esc(p["featuresFrom"]["src"], quote=True)}" target="_blank" rel="noopener">{esc(p["featuresFrom"]["name"])} ({esc(p["featuresFrom"]["model"])}) 제품 페이지 ↗</a>의 내용을 실었습니다. 사양표는 이 제품 모델별 삼성전자 공식 사양입니다.</p>'
           if p.get("featuresFrom") else '') +
        "".join(supp_note(*x) for x in p.get("supp", [])) +
        '<p>이미지는 이해를 돕기 위해 연출된 장면으로 실사용 시 차이가 있을 수 있습니다. 공식 이미지는 제품 이해를 위한 자료로 자사 시공실적이 아닙니다. '
        '제품 외관·사양과 지원 기능은 변경될 수 있습니다. 설치 안내와 자주 묻는 질문은 유승토탈솔루션이 작성한 제품군 공통 안내입니다.</p></div>'
    )
    dialog = (
        '<dialog id="fp-dialog" aria-label="제품 이미지 크게 보기"><div class="fp-zoom-top"><p id="fp-zoom-title"></p><button id="fp-zoom-close" type="button" aria-label="크게 보기 닫기">닫기 ×</button></div>'
        f'<div class="fp-zoom-canvas"><img id="fp-zoom-image" src="/{g0[0][0]}" alt="{esc(g0[0][1], quote=True)}"></div>'
        f'<div class="fp-zoom-bottom"><button type="button" id="fp-zoom-prev">이전 이미지</button><span id="fp-zoom-count" aria-live="polite">01 / {len(g0):02d}</span><button type="button" id="fp-zoom-next">다음 이미지</button></div></dialog>'
    )
    jdata = {"name": name, "default": dm["model"], "models": [
        {"model": m["model"], "opt": [x for x in m["opt"] if x], "url": m["url"], "gallery": [it[:4] for it in m["gallery"]], "specs": m["specs"]} for m in models]}
    jtxt = json.dumps(jdata, ensure_ascii=False, separators=(",", ":")).replace("</", "<\\/")
    org = {k: v for k, v in BUSINESS.items() if k not in ("address",)}
    desc = (f'삼성 {name} 상세 정보. 특장점, {len(models)}개 모델의 전체 사양(' + ", ".join(m["model"] for m in models[:4])
            + (" 외" if len(models) > 4 else "") + f'), 설치 안내와 자주 묻는 질문. 도입 상담 (주)유승토탈솔루션 {PHONE}.')
    title = f'삼성 {name} 상세 정보·사양 | 유승토탈솔루션'
    ld = [
        org,
        {"@context": "https://schema.org", "@type": "ProductGroup", "@id": url + "#product", "name": f"삼성 {name}", "brand": {"@type": "Brand", "name": "Samsung"},
         "productGroupID": p["id"], "description": desc, "url": url, "image": f'{SITE}/{g0[0][0]}',
         "isRelatedTo": {"@id": url + "#service"},
         "hasVariant": [{"@type": "Product", "name": f'{name} {m["model"]}', "sku": m["model"], "model": m["model"],
                         "image": f'{SITE}/{m["gallery"][0][0]}', "url": f'{url}?model={m["model"]}'} for m in models]},
        # 판매처 연결: 가격이 없어 offers 대신 판매·설치 서비스(provider = 회사)를 두고 제품과 isRelatedTo 로 잇는다.
        {"@context": "https://schema.org", "@type": "Service", "@id": url + "#service", "name": f"삼성 {name} 판매·설계·시공",
         "serviceType": f'{F["list_label"]} 판매·설계·시공', "url": url, "provider": {"@id": BUSINESS["@id"]},
         "areaServed": {"@type": "Country", "name": "대한민국"}, "isRelatedTo": {"@id": url + "#product"}},
        {"@context": "https://schema.org", "@type": "FAQPage", "@id": url + "#faq", "mainEntity": [
            {"@type": "Question", "name": q, "acceptedAnswer": {"@type": "Answer", "text": a}} for q, a in F["faq"]]},
        breadcrumb_ld([("홈", "/"), (F["list_label"], f'/{F["list"]}/'), (name, path)]),
    ]
    body = (
        f'<body class="cat-page flip-page dt-page">{HEADER}<main id="main" class="fp-main">'
        f'<div class="fp-crumb"><a href="/">홈</a><span>/</span><a href="/{F["list"]}/">{esc(F["list_label"])}</a><span>/</span><span>{esc(name)}</span></div>'
        + pdp + pnav + "".join(secs) + specs + guide + faq + consult + source + "</main>" + FOOTER
        + '<a class="floating-contact" href="#consult"><span>↗</span><b>상담문의</b></a>' + dialog
        + f'<script type="application/json" id="fp-data">{jtxt}</script><script>{DETAIL_JS.strip()}</script></body></html>'
    )
    page = head(title, desc, url, g0[0][0], "product", ld).replace(
        "</head>", f"<style>{FLIP_CSS.strip()}{DETAIL_CSS.strip()}</style></head>", 1) + body
    write(path.strip("/") + "/index.html", page)


def build_details():
    n = {}
    for fam, d in DETAIL.items():
        if not d:
            continue
        for p in d["products"]:
            build_detail(fam, p, d["checked"])
        n[fam] = len(d["products"])
    for fam, path in DETAIL_GONE:
        build_gone(fam, path)
    return n


def build_gone(fam, path):
    """없앤 상세 페이지 주소: 검색엔진에 남지 않게 noindex, 들어온 사람은 제품 목록으로 바로 보낸다(정적 호스팅이라 meta refresh)."""
    to = f'/{DETAIL_FAMILY[fam]["list"]}/'
    label = DETAIL_FAMILY[fam]["list_label"]
    page = (
        '<!doctype html>\n<html lang="ko"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1">'
        f'<title>{esc(label)} 제품 목록으로 이동 | 유승토탈솔루션</title><meta name="robots" content="noindex,follow">'
        f'<link rel="canonical" href="{SITE}{to}"><meta http-equiv="refresh" content="0; url={to}">'
        f'<script>location.replace("{to}")</script></head>'
        f'<body><p>이 제품은 더 이상 안내하지 않습니다. <a href="{to}">{esc(label)} 제품 목록</a>으로 이동합니다.</p></body></html>\n'
    )
    write(path.strip("/") + "/index.html", page)


# ---------------------------------------------------------------- 사례 데이터
img_dims = {}
try:
    from PIL import Image
except ImportError:
    Image = None


def dims(path):
    p = path.lstrip("/")
    if p in img_dims:
        return img_dims[p]
    r = ""
    if Image and os.path.exists(p):
        try:
            with Image.open(p) as im:
                r = f' width="{im.size[0]}" height="{im.size[1]}"'
        except Exception:
            r = ""
    img_dims[p] = r
    return r


def thumb(path):
    sm = re.sub(r"\.webp$", "-sm.webp", path)
    return sm if sm != path and os.path.exists(sm) else path


case_rows = []
for c in cases:
    cid = c["id"]
    d = load(f"case-data/{cid}.json")
    mt = meta[cid]
    cover = d.get("cover") or c.get("img")
    case_rows.append({
        "id": cid, "title": c["title"], "place": d.get("place") or c.get("place", ""), "year": d.get("year") or c.get("year", ""),
        "tags": d.get("tags") or c.get("tags", []), "summary": d.get("summary") or c.get("note", ""), "note": c.get("note", ""),
        "cover": cover, "gallery": list(d.get("gallery") or []), "sections": d.get("sections") or [],
        "products": mt["products"], "region": mt["region"], "facts": mt.get("facts") or {}, "order": len(case_rows),
    })
for r in case_rows:
    assert r["cover"] and os.path.exists(r["cover"]), r["id"]


def cases_for(prod):
    return sorted([r for r in case_rows if prod in r["products"]], key=lambda r: (REGION_RANK[r["region"]], r["order"]))


def product_links(r):
    return "、".join(f'<a href="{PRODUCT_URL[p]}">{esc(PRODUCT_LABEL[p])}</a>' for p in r["products"])


def card(r):
    reg = REGION_LABEL.get(r["region"])
    label = f'{r["year"]} · {reg}' if reg else f'{r["year"]}'
    place = r["place"] if not reg or reg in r["place"] else f'{reg} · {r["place"]}'
    t = thumb(r["cover"])
    return (
        f'<a class="case-card" href="/cases/{r["id"]}/"><div class="project-art"><img src="/{t}" alt="{esc(r["title"], quote=True)} 현장"{dims(t)} loading="lazy" decoding="async">'
        f'<span>{esc(label)}</span></div><div class="case-copy"><h3>{esc(r["title"])}</h3><p class="case-note">{esc(r["note"] or r["summary"])}</p>'
        f'<p class="case-note">{esc(place)}</p><span class="case-link">사례 자세히 보기</span></div></a>'
    )


# ---------------------------------------------------------------- 품목 페이지
def faq_html(faq):
    return '<div class="faq-list">' + "".join(
        f'<details><summary>{esc(q)}</summary>{note}<p>{esc(a)}</p></details>' for q, a, note in faq
    ) + "</div>"


def build_category(slug):
    c = CATS[slug]
    url = f"{SITE}/{slug}/"
    selected = cases_for(slug)[:6]
    total = len(cases_for(slug))
    is_mobile = slug == "mobile"
    image = selected[0]["cover"] if selected else c.get("image", "assets/og-image.jpg")
    ld = [
        BUSINESS,
        {
            "@context": "https://schema.org", "@type": "Service", "@id": url + "#service", "name": c["service"], "serviceType": c["serviceType"],
            "description": c["desc"], "url": url, "provider": {"@id": BUSINESS["@id"]},
            "areaServed": {"@type": "Country", "name": "대한민국"},
            "image": SITE + "/" + image,
        },
        {
            "@context": "https://schema.org", "@type": "FAQPage", "@id": url + "#faq", "mainEntity": [
                {"@type": "Question", "name": q, "acceptedAnswer": {"@type": "Answer", "text": a}} for q, a, _ in c["faq"]
            ],
        },
        breadcrumb_ld([("홈", "/"), (PRODUCT_LABEL[slug], f"/{slug}/")]),
    ]
    if is_mobile:
        ld[1]["availableChannel"] = {
            "@type": "ServiceChannel", "serviceUrl": "https://skt.jb2b.co.kr", "servicePhone": [
                {"@type": "ContactPoint", "telephone": "+82-54-474-6679"}, {"@type": "ContactPoint", "telephone": "+82-54-472-6677"}],
        }

    lead = "<br>".join(esc(s) for s in c["lead"])
    if is_mobile:
        actions = (
            '<a class="button blue" href="https://skt.jb2b.co.kr" target="_blank" rel="noopener">임직원 혜택 바로 확인 ↗</a>'
            + "".join(f'<a class="button line" href="{t}">전화 {p}</a>' for p, t in SKT_PHONES)
        )
        cta_phone = "".join(f'<a class="phone-link" href="{t}">{p}</a>' for p, t in SKT_PHONES)
        cta_text = "SKT 구미공단점으로 문의하세요. 접속코드를 모르셔도 전화로 안내해 드립니다."
        cta_buttons = '<a class="button blue" href="https://skt.jb2b.co.kr" target="_blank" rel="noopener">임직원 혜택 바로 확인 ↗</a>'
        cta_title = "임직원 휴대폰 상담"
    else:
        actions = f'<a class="button blue" href="{PHONE_TEL}">전화 상담 {PHONE}</a><a class="button line" href="/#contact">온라인 문의하기</a>'
        cta_phone = f'<a class="phone-link" href="{PHONE_TEL}">{PHONE}</a>'
        cta_text = "설치할 공간과 필요한 제품을 알려주세요. 현장 답사 후 견적을 안내하고, 영업일 기준 1일 안에 연락드립니다."
        cta_buttons = '<a class="button line" href="/#contact">온라인 문의하기</a>'
        cta_title = "현장 상담·견적 문의"

    cases_block = ""
    if selected:
        more = (f'<p class="cat-more"><a class="text-link" href="/cases/#{slug}">이 품목 사례 모두 보기 →</a></p>' if total > 6
                else '<p class="cat-more"><a class="text-link" href="/cases/">전체 시공사례 보기 →</a></p>')
        cases_block = (
            f'<section class="cat-section" id="cases"><h2>{esc(PRODUCT_LABEL[slug])} 시공사례</h2>'
            '<p class="cat-intro">사진을 눌러 사례 상세를 확인하세요.</p>'
            '<div class="cat-cases">' + "".join(card(r) for r in selected) + "</div>" + more + "</section>"
        )
    spec = "".join(f"<li><b>{esc(n)}</b><span>{esc(d)}</span></li>" for n, d in c["products"])
    cover = ""
    if c.get("cover"):
        src, alt = c["cover"]
        cover = f'<img class="detail-cover" src="/{src}" alt="{esc(alt, quote=True)}"{dims(src)} fetchpriority="high">'
    gallery = ""
    if c.get("gallery"):
        gallery = '<div class="detail-gallery is-wide">' + "".join(
            f'<img src="/{s}" alt="{esc(a, quote=True)}"{dims(s)} loading="lazy" decoding="async">' for s, a in c["gallery"]) + "</div>"
    spec_block = ""
    if c.get("spec"):
        rows = "".join(f"<dt>{esc(k)}</dt><dd>{esc(v)}</dd>" for k, v in c["spec"])
        src_note = ""
        if c.get("source"):
            u, note = c["source"]
            src_note = f'<p class="cat-intro cat-more">{esc(note)} <a class="text-link" href="{u}" target="_blank" rel="noopener">삼성전자 제품 페이지 ↗</a></p>'
        spec_block = f'<section class="cat-section" id="spec"><h2>{esc(c["spec_title"])}</h2><dl class="case-facts">{rows}</dl>{src_note}</section>'
    if slug == "signage":  # 전 제품 목록 페이지로 이어지는 링크
        gallery += f'<p class="cat-more"><a class="text-link" href="/smart-lcd-signage/">스마트 LCD 사이니지 전체 제품 {SMART_COUNT}종 보기 →</a></p>'
    if slug == "led-display":
        gallery += f'<p class="cat-more"><a class="text-link" href="/led-signage/">LED 사이니지 전체 제품 {len(LED["products"])}종 보기 →</a></p>'
    if slug == "signage-solution":
        gallery += '<p class="cat-more"><a class="text-link" href="/vxt-solution/">삼성 VXT CMS 제품 상세 보기 →</a></p>'
    if slug == "system-aircon":
        gallery += f'<p class="cat-more"><a class="text-link" href="/system-air-conditioner/">시스템에어컨 전체 제품 {len(AIR["products"])}종 보기 →</a></p>'
    steps = "".join(f"<article><span>{i + 1:02d}</span><h3>{esc(n)}</h3><p>{esc(d)}</p></article>" for i, (n, d) in enumerate(c["process"]))
    body = (
        f'<body class="cat-page">{HEADER}<main id="main" class="detail-main"><div class="wrap">'
        + breadcrumb_html([("홈", "/"), (PRODUCT_LABEL[slug], "")])
        + f'<div class="detail-heading"><p class="eyebrow">{esc(c["eyebrow"])}</p><h1>{esc(c["h1"])}</h1></div>'
        + f'<p class="lead-copy">{lead}</p><div class="cat-actions">{actions}</div>' + cover
        + f'<section class="cat-section" id="products"><h2>{esc(c.get("products_title", "취급 제품·구성"))}</h2><p class="cat-intro">{esc(c["products_intro"])}</p><ul class="spec-list">{spec}</ul>{gallery}</section>'
        + spec_block + cases_block
        + f'<section class="cat-section" id="process"><h2>진행 과정</h2><div class="process-grid">{steps}</div></section>'
        + f'<section class="cat-section" id="faq"><h2>자주 묻는 질문</h2>{faq_html(c["faq"])}</section>'
        + f'<section class="cat-cta" id="contact"><div><h2>{cta_title}</h2><p>{esc(cta_text)}</p>{cta_phone}</div><div class="cat-actions">{cta_buttons}</div></section>'
        + "</div></main>" + FOOTER
        + '<a class="floating-contact" href="#contact"><span>↗</span><b>상담문의</b></a></body></html>'
    )
    write(f"{slug}/index.html", head(c["title"], c["desc"], url, image, "website", ld) + body)


# ---------------------------------------------------------------- 시공사례 페이지
def build_case(r):
    url = f'{SITE}/cases/{r["id"]}/'
    title = f'{r["title"]} | (주)유승토탈솔루션'
    labels = ", ".join(PRODUCT_LABEL[p] for p in r["products"])
    desc = f'{r["title"]}({r["place"]}, {r["year"]}). {r["summary"]} (주)유승토탈솔루션 {labels} 시공사례.'
    ld = [
        BUSINESS,
        breadcrumb_ld([("홈", "/"), ("시공사례", "/cases/"), (r["title"], f'/cases/{r["id"]}/')]),
        {
            "@context": "https://schema.org", "@type": "WebPage", "@id": url + "#page", "url": url, "name": title, "description": desc,
            "primaryImageOfPage": SITE + "/" + r["cover"], "about": [PRODUCT_LABEL[p] for p in r["products"]],
            "publisher": {"@id": BUSINESS["@id"]},
        },
    ]
    sections = "".join(
        f'<section class="detail-section"><h2>{esc(s["heading"])}</h2><p>{esc(s["body"])}</p>'
        + (f'<img src="/{s["img"]}" alt="{esc(s["heading"], quote=True)}"{dims(s["img"])} loading="lazy">' if s.get("img") else "")
        + "</section>"
        for s in r["sections"]
    )
    sec_imgs = {s.get("img") for s in r["sections"]}
    gal = [u for u in r["gallery"] if u != r["cover"] and u not in sec_imgs]
    gallery = ""
    if gal:
        gallery = '<div class="detail-gallery">' + "".join(
            f'<a href="/{u}"><img src="/{u}" alt="{esc(r["title"], quote=True)} 현장 {i + 1}"{dims(u)} loading="lazy"></a>' for i, u in enumerate(gal)
        ) + "</div>"
    tags = "".join(f"<span>{esc(t)}</span>" for t in r["tags"])
    # 모든 사례가 같은 순서·이름으로 보이게 한다. 자료에 없는 값(빈 칸)은 줄째 숨긴다.
    fx = r["facts"]
    rows = [("현장", esc(r["title"])), ("설치 장소", esc(fx.get("place", ""))), ("건물 용도", esc(fx.get("use", ""))),
            ("설치 제품", esc(fx.get("products", ""))), ("시공 연도", esc(r["year"])), ("품목", product_links(r)), ("시공·납품", "(주)유승토탈솔루션")]
    facts = '<dl class="case-facts">' + "".join(f"<dt>{k}</dt><dd>{v}</dd>" for k, v in rows if v) + "</dl>"
    pool = [x for x in cases_for(r["products"][0]) if x["id"] != r["id"]][:3]
    related = ""
    if pool:
        related = '<section class="case-related"><h2>같은 품목의 다른 시공사례</h2><div class="cat-cases">' + "".join(card(x) for x in pool) + "</div></section>"
    body = (
        f'<body class="case-page">{HEADER}<main id="main" class="detail-main"><div class="wrap">'
        + breadcrumb_html([("홈", "/"), ("시공사례", "/cases/"), (r["title"], "")])
        + f'<div class="detail-heading"><p class="eyebrow">PROJECT REFERENCE</p><h1>{esc(r["title"])}</h1><p class="case-place">{esc(r["place"])}</p><div class="tags">{tags}</div></div>'
        + f'<img class="detail-cover" src="/{r["cover"]}" alt="{esc(r["title"], quote=True)} 현장"{dims(r["cover"])} fetchpriority="high">'
        + f'<p class="detail-summary">{esc(r["summary"])}</p>{facts}'
        + sections + gallery + related
        + '<div class="detail-bottom"><a class="text-link" href="/cases/">← 시공사례 목록으로</a><a class="button blue" href="/#contact">비슷한 현장 상담하기 ↗</a></div>'
        + "</div></main>" + FOOTER + '<a class="floating-contact" href="/#contact"><span>↗</span><b>상담문의</b></a></body></html>'
    )
    write(f'cases/{r["id"]}/index.html', head(title, desc, url, r["cover"], "article", ld) + body)


def build_case_index():
    url = f"{SITE}/cases/"
    title = "주요 시공사례 | (주)유승토탈솔루션"
    desc = f"(주)유승토탈솔루션이 시공·납품한 시스템에어컨, LED 전광판, 사이니지, 가전 주요 시공사례. 현장 사진과 내용을 품목별로 확인하세요."
    ld = [
        BUSINESS, breadcrumb_ld([("홈", "/"), ("시공사례", "/cases/")]),
        {"@context": "https://schema.org", "@type": "CollectionPage", "@id": url + "#page", "url": url, "name": title, "description": desc,
         "publisher": {"@id": BUSINESS["@id"]},
         "mainEntity": {"@type": "ItemList", "numberOfItems": len(case_rows), "itemListElement": [
             {"@type": "ListItem", "position": i + 1, "url": f'{SITE}/cases/{r["id"]}/', "name": r["title"]} for i, r in enumerate(case_rows)]}},
    ]
    secs = []
    for p in CAT_ORDER:
        rows = cases_for(p)
        if not rows:
            continue
        items = "".join(
            f'<li><a href="/cases/{r["id"]}/"><b>{esc(r["title"])}</b><span>{esc(r["year"])} · {esc(r["place"])}</span></a></li>' for r in rows
        )
        secs.append(
            f'<section class="cat-section" id="{p}"><h2><a href="{PRODUCT_URL[p]}">{esc(PRODUCT_LABEL[p])}</a> 시공사례</h2><ul class="case-list-index">{items}</ul></section>'
        )
    body = (
        f'<body class="case-page">{HEADER}<main id="main" class="detail-main"><div class="wrap">'
        + breadcrumb_html([("홈", "/"), ("시공사례", "")])
        + f'<div class="detail-heading"><p class="eyebrow">PROJECT REFERENCES</p><h1>주요 시공사례</h1></div>'
        + '<p class="lead-copy">(주)유승토탈솔루션이 설계·시공·납품한 현장입니다. 품목별로 모아 보았고, 사례 이름을 누르면 사진과 내용을 볼 수 있습니다. 한 사례가 두 품목에 걸치면 각 품목에 모두 나옵니다.</p>'
        + "".join(secs) + "</div></main>" + FOOTER + '<a class="floating-contact" href="/#contact"><span>↗</span><b>상담문의</b></a></body></html>'
    )
    write("cases/index.html", head(title, desc, url, "assets/og-image.jpg", "website", ld) + body)


# ---------------------------------------------------------------- sitemap / llms.txt
def page_file(u):
    """사이트 주소 → 저장소 안 HTML 파일 경로"""
    if u == "/":
        return "index.html"
    if u.endswith(".html"):
        return u.lstrip("/")
    return u.strip("/") + "/index.html"


def git_lastmod():
    """파일별 마지막 커밋 날짜. 아직 커밋하지 않은(내용이 바뀐) 파일은 오늘 날짜."""
    import subprocess
    from datetime import date

    def git(*args):
        return subprocess.run(["git", *args], capture_output=True, text=True, encoding="utf-8", check=True).stdout

    dates = {}
    try:
        cur = None
        for line in git("-c", "core.quotepath=off", "log", "--format=@%cs", "--name-only").splitlines():
            if line.startswith("@"):
                cur = line[1:]
            elif line and line not in dates:
                dates[line] = cur  # 최신 커밋부터 나오므로 처음 본 날짜가 마지막 수정일
        changed = git("-c", "core.quotepath=off", "diff", "--ignore-cr-at-eol", "--name-only", "HEAD").split()
        changed += git("-c", "core.quotepath=off", "ls-files", "--others", "--exclude-standard").split()
    except (OSError, subprocess.CalledProcessError):
        return None
    today = date.today().isoformat()
    for p in changed:
        dates[p] = today
    return dates


def build_sitemap():
    """lastmod = 페이지 파일의 실제 최종 수정일(git 기준). 홈은 화면을 그리는 content.json·app.js 수정일도 함께 본다."""
    dates = git_lastmod()

    def lastmod(u):
        files = [page_file(u)] + (["content.json", "app.js"] if u == "/" else [])
        found = [dates[x] for x in files if dates and dates.get(x)]
        return max(found) if found else LASTMOD

    urls = [("/", "1.0"), ("/ehs.html", "0.7")] + [(f"/{s}/", "0.8") for s in CAT_ORDER] + [("/smart-lcd-signage/", "0.8"), ("/led-signage/", "0.8"), ("/system-air-conditioner/", "0.8"), ("/vxt-solution/", "0.8"), ("/cases/", "0.7")] + [(f'/cases/{r["id"]}/', "0.6") for r in case_rows]
    urls += [(detail_url(f, p), "0.6") for f, d in DETAIL.items() if d for p in d["products"]]
    xml = '<?xml version="1.0" encoding="UTF-8"?>\n<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">\n'
    xml += "".join(f"  <url><loc>{SITE}{u}</loc><lastmod>{lastmod(u)}</lastmod><priority>{p}</priority></url>\n" for u, p in urls)
    xml += "</urlset>\n"
    write("sitemap.xml", xml)


def build_llms():
    s = open("llms.txt", encoding="utf-8").read()
    marker = "## 시공사례 페이지 (전체 목록)"
    if marker in s:
        s = s[: s.index(marker)].rstrip() + "\n"
    s += f"\n{marker}\n\n- [시공사례 전체 목록]({SITE}/cases/): 품목별로 모은 주요 시공사례\n"
    for r in case_rows:
        labels = ", ".join(PRODUCT_LABEL[p] for p in r["products"])
        s += f'- [{r["title"]}]({SITE}/cases/{r["id"]}/): {labels}, {r["place"]}, {r["year"]}\n'
    write("llms.txt", s)


def build_ehs_ld():
    """손으로 쓴 ehs.html 의 구조화 데이터(회사정보·서비스·FAQ·이동경로)를 다른 품목 페이지와 같은 형식으로 채운다.
    FAQ 는 화면에 보이는 질문·답을 그대로 읽어 쓴다(본문을 고치면 다음 빌드 때 함께 바뀜)."""
    f = "ehs.html"
    s = open(f, encoding="utf-8").read()
    url = f"{SITE}/ehs.html"
    faq = []
    for q, a in re.findall(r"<details><summary>(.*?)</summary><p>(.*?)</p></details>", s, re.S):
        q = html.unescape(re.sub(r"<span[^>]*>.*?</span>|<[^>]+>", "", q)).strip()
        a = html.unescape(re.sub(r"<[^>]+>", "", a)).strip()
        faq.append((q, a))
    assert faq, "ehs.html FAQ 를 찾지 못함"
    desc = re.search(r'<meta name="description" content="([^"]*)"', s).group(1)
    org = {k: v for k, v in BUSINESS.items() if k not in ("address",)}
    ld = [
        org,
        {"@context": "https://schema.org", "@type": "Service", "@id": url + "#service", "name": "삼성 EHS 히트펌프 보일러 판매·설계·시공",
         "serviceType": "히트펌프 보일러 판매·설계·시공", "description": html.unescape(desc), "url": url, "provider": {"@id": BUSINESS["@id"]},
         "areaServed": {"@type": "Country", "name": "대한민국"}, "image": f"{SITE}/assets/ehs/front.webp"},
        {"@context": "https://schema.org", "@type": "FAQPage", "@id": url + "#faq", "mainEntity": [
            {"@type": "Question", "name": q, "acceptedAnswer": {"@type": "Answer", "text": a}} for q, a in faq]},
        breadcrumb_ld([("홈", "/"), ("EHS 히트펌프 보일러", "/ehs.html")]),
    ]
    s = re.sub(r'<script type="application/ld\+json">.*?</script>', "", s, flags=re.S)
    canon = f'<link rel="canonical" href="{url}">'
    assert s.count(canon) == 1
    s = s.replace(canon, canon + "".join(ldjson(o) for o in ld))
    write(f, s)


if __name__ == "__main__":
    for slug in CAT_ORDER:
        if slug == "flip-pro":
            build_flip_pro()  # 전용 상세 페이지(사이즈·모델 선택)
        else:
            build_category(slug)
    build_smart_lcd()  # 스마트 LCD 사이니지 전 제품 목록(유형·사이즈·해상도·밝기 필터)
    build_led_signage()  # LED 사이니지 전 제품 목록(삼성 목록 필터 그대로)
    build_system_aircon()  # 시스템에어컨 전 제품 목록(분류별 삼성 목록 필터 그대로)
    build_vxt()  # VXT 솔루션(삼성 VXT CMS) 전용 상세 페이지
    detail_n = build_details()  # 전 제품 상세(특장점·스펙·설치 안내·FAQ)
    for r in case_rows:
        build_case(r)
    build_case_index()
    build_ehs_ld()
    build_sitemap()
    build_llms()
    print(f"OK: 품목 {len(CAT_ORDER)}개, 사례 {len(case_rows)}개, 상세 {detail_n}")
