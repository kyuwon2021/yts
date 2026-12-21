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
LASTMOD = "2026-12-06"
ASSET_V = "20261221"
PHONE = "054-472-6678"
PHONE_TEL = "tel:0544726678"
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
    "signage": "LCD 사이니지·비디오월",
    "signage-solution": "사이니지 솔루션(VXT)",
    "appliances": "기업용 가전·TV",
    "flip-pro": "Flip Pro 전자칠판",
    "mobile": "임직원 휴대폰 특판",
    "ehs": "EHS 히트펌프 보일러",
}
PRODUCT_URL = {
    "system-aircon": "/system-aircon/",
    "led-display": "/led-display/",
    "signage": "/signage/",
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
COMMON_AREA = "구미시를 중심으로 경상북도 전역을 서비스 지역으로 하며, 서울·부산·광주·인천·제주 등 전국 현장 시공 실적이 있습니다."
COST_FAQ_NOTE = "<!-- 대표 확인 필요: 비용 -->"
WARRANTY_NOTE = "<!-- 대표 확인 필요: 무상 보증·점검 조건 -->"

CATS = {
    "system-aircon": {
        "title": "구미 시스템에어컨 설계·시공 | 유승토탈솔루션",
        "h1": "구미 시스템에어컨 설계·시공",
        "eyebrow": "SYSTEM AIR CONDITIONER",
        "service": "시스템에어컨 설계·시공",
        "serviceType": "시스템에어컨 설계 및 시공",
        "desc": "구미·경북 사무실·공장·학원·매장의 삼성 시스템에어컨(DVM S2, 4WAY 천장형 등) 설계·시공. 현장 답사부터 설계, 시공, 사후관리까지 (주)유승토탈솔루션이 직접 맡습니다.",
        "lead": [
            "삼성 시스템에어컨(DVM S2, 4WAY 천장형 등)의 냉난방·환기 구성을 설계하고 시공합니다.",
            "경북 구미시에서 경상북도 전역까지, 필요하면 전국 현장까지 찾아갑니다.",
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
            ("구미에서 시스템에어컨 설치 비용은 얼마인가요?",
             "공간 면적과 용도, 실내기 개수, 천장 구조, 실외기 설치 위치에 따라 달라서 일률적인 가격을 안내하기 어렵습니다. 현장 답사 후 견적을 드립니다.", COST_FAQ_NOTE),
            ("시공 기간은 얼마나 걸리나요?",
             "공간 규모와 공정에 따라 달라집니다. 현장 답사 후 공정과 일정을 안내합니다.", "<!-- 대표 확인 필요: 평균 공사 기간 -->"),
            ("신규 설치만 가능한가요, 기존 설비 교체도 되나요?",
             "신규 설치부터 기존 설비 교체까지 상담합니다. 사무실, 공장, 학원, 매장, 금융기관 등 다양한 시설의 시공사례가 있습니다.", ""),
            ("시스템에어컨과 환기 시스템을 함께 시공할 수 있나요?",
             "가능합니다. 인동농협 동부지점처럼 영업장·사무 공간의 시스템에어컨과 환기 시스템을 동시에 시공한 사례가 있습니다.", ""),
            ("구미 밖 지역도 시공하나요?", COMMON_AREA, ""),
            ("설치 후 사용 안내와 관리는 어떻게 되나요?",
             "설치 후 사용 안내와 유지관리 상담을 제공합니다. 보증 기간과 점검 조건은 제품과 계약에 따라 안내합니다.", WARRANTY_NOTE),
        ],
    },
    "led-display": {
        "title": "구미 LED 전광판 설계·시공 | 유승토탈솔루션",
        "h1": "구미 LED 전광판 설계·시공",
        "eyebrow": "LED SIGNAGE",
        "service": "LED 전광판 설계·시공",
        "serviceType": "LED 전광판 설계 및 설치",
        "desc": "구미·경북 회의실·상황실·강당·옥외용 삼성 LED 전광판(The Wall 등) 설계·시공. 설치 공간과 시야 거리에 맞춘 구성부터 사후관리까지 (주)유승토탈솔루션이 맡습니다.",
        "lead": [
            "회의실·로비·강당·옥외용 삼성 LED 전광판(The Wall 등)을 공간에 맞게 설계하고 설치합니다.",
            "경북 구미시를 중심으로 경상북도와 전국 현장까지 시공합니다.",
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
            ("구미에서 LED 전광판 설치 비용은 얼마인가요?",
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
        "title": "구미 디지털 사이니지·비디오월 설계·시공 | 유승토탈솔루션",
        "h1": "구미 디지털 사이니지·비디오월 설계·시공",
        "eyebrow": "LCD SIGNAGE & VIDEO WALL",
        "service": "디지털 사이니지·비디오월 설계·시공",
        "serviceType": "LCD 사이니지 및 비디오월 설계 설치",
        "desc": "구미시청·보건소·대학·병원 등 구미·경북 현장의 삼성 LCD 사이니지·비디오월·DID 설계·설치. 안내용 화면부터 상황실 비디오월까지 (주)유승토탈솔루션이 시공합니다.",
        "lead": [
            "안내·홍보용 LCD 사이니지(DID)와 여러 화면을 이은 비디오월을 설계하고 설치합니다.",
            "경북 구미시를 중심으로 경상북도와 전국 현장까지 시공합니다.",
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
            ("구미에서 디지털 사이니지 설치 비용은 얼마인가요?",
             "화면 크기와 개수, 설치 방식, 콘텐츠 운영 방식에 따라 달라서 일률적인 가격을 안내하기 어렵습니다. 현장 답사 후 견적을 드립니다.", COST_FAQ_NOTE),
            ("사이니지와 비디오월은 어떻게 다른가요?",
             "단독형 사이니지는 로비·매장의 초대형 화면이고, 비디오월은 관제실·상황실처럼 여러 화면을 이어 통합 모니터링에 쓰는 구성입니다. 전자칠판·실외형은 교육 공간과 옥외 광고에 쓰입니다.", ""),
            ("공공기관이나 학교 납품 경험이 있나요?",
             "구미시청 DID와 안전재난과 상황실, 구미시보건소 DID, 경운대학교 DID, 폴리텍대학 구미캠퍼스 사이니지 등 구미·경북의 공공기관·교육 시설 시공사례가 있습니다.", ""),
            ("여러 대의 화면 콘텐츠를 한 곳에서 관리할 수 있나요?",
             "가능합니다. 폴리텍대학 구미캠퍼스는 사이니지 설치와 함께 MagicINFO 기반 운영 환경을 구축했습니다. 자세한 내용은 사이니지 솔루션 페이지를 참고하세요.", ""),
            ("서비스 지역은 어디까지인가요?", COMMON_AREA, ""),
            ("설치 후 관리는 어떻게 되나요?",
             "설치 후 사용 안내와 유지관리 상담을 제공합니다. 보증 기간은 제품과 계약에 따라 안내합니다.", WARRANTY_NOTE),
        ],
    },
    "signage-solution": {
        "title": "구미 사이니지 솔루션(VXT) 설계·구축 | 유승토탈솔루션",
        "h1": "구미 사이니지 솔루션(VXT) 설계·구축",
        "eyebrow": "SAMSUNG VXT · CLOUD CMS",
        "service": "디지털 사이니지 운영 솔루션 설계·구축",
        "serviceType": "디지털 사이니지 콘텐츠 제작·배포·원격 관리 솔루션",
        "desc": "구미·경북 사업장의 삼성 VXT 등 사이니지 콘텐츠 제작·예약 배포·원격 관리 솔루션 설계·구축. 여러 화면 운영을 한 곳에서 (주)유승토탈솔루션이 구성합니다.",
        "lead": [
            "삼성 VXT 등으로 사이니지 콘텐츠를 만들고, 화면별로 배포하고, 원격으로 관리하는 운영 환경을 구성합니다.",
            "경북 구미시를 중심으로 경상북도와 전국 현장의 사이니지 운영을 지원합니다.",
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
            ("구미 지역 구축 사례가 있나요?",
             "폴리텍대학 구미캠퍼스에 사이니지 납품·설치와 함께 MagicINFO 기반 콘텐츠 운영 환경을 구축했습니다. 담당자가 한 화면에서 편성과 배포를 관리합니다.", ""),
            ("서비스 지역은 어디까지인가요?", COMMON_AREA, ""),
            ("구축 후 운영 교육이나 관리도 해주나요?",
             "운영 방법 안내와 유지관리 상담을 제공합니다. 교육 범위와 보증 조건은 계약에 따라 안내합니다.", "<!-- 대표 확인 필요: 운영 교육·보증 범위 -->"),
        ],
    },
    "appliances": {
        "title": "구미 기업용 가전·TV 공급·납품 | 유승토탈솔루션",
        "h1": "구미 기업용 가전·TV 공급·납품",
        "eyebrow": "BUSINESS APPLIANCES & TV",
        "service": "기업용 가전·TV 공급·납품",
        "serviceType": "삼성 기업용 가전 및 TV 공급·납품",
        "desc": "구미·경북 요양원·병원·호텔·사무실·공장의 삼성 TV(Micro RGB TV 포함)와 주방·생활 가전 공급·납품 설치. 일괄 납품 상담부터 사후관리까지 (주)유승토탈솔루션이 맡습니다.",
        "lead": [
            "삼성 TV(Micro RGB TV 포함)와 주방·생활 가전을 사업장 규모에 맞춰 공급하고 설치합니다.",
            "경북 구미시를 중심으로 경상북도와 전국 현장에 납품합니다.",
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
    # Flip Pro 전자칠판: 문구·수치·이미지는 삼성전자 공식 제품 페이지에 적힌 사실만 사용 (가격 없음)
    "flip-pro": {
        "title": "삼성 Flip Pro 전자칠판(WMFX) 도입 상담 | 유승토탈솔루션",
        "h1": "삼성 Flip Pro 전자칠판",
        "eyebrow": "SAMSUNG FLIP PRO · WMFX",
        "service": "삼성 Flip Pro 전자칠판 도입 상담·설치",
        "serviceType": "회의실·교육 공간용 삼성 전자칠판 공급·설치",
        "desc": "삼성 Flip Pro 전자칠판(WMFX). 138.7~214.7cm 4가지 크기, 26ms 펜 반응, 최대 9대 무선 화면 공유, 삼성 녹스 보안. 구미·경북 도입 상담은 (주)유승토탈솔루션 054-472-6678.",
        "lead": [
            "한계 없는 협업을 위한 선택, 삼성 Flip Pro 전자칠판을 안내합니다.",
            "판서, 화면 공유, 원격 PC 접속을 한 화면에서 쓰는 회의실·교육 공간용 디스플레이입니다.",
            "경북 구미시를 중심으로 경상북도 기업·기관·학교에 도입 상담을 진행합니다.",
        ],
        "image": "assets/hero/flip-pro.webp",
        "cover": ("assets/hero/flip-pro-front.webp", "삼성 Flip Pro 전자칠판 정면 제품 이미지"),
        "products_title": "주요 기능",
        "products_intro": "아래 내용은 삼성전자 공식 제품 페이지(LH75WMFWLGCXKR)에 소개된 기능입니다. 크기와 구성은 설치 공간에 맞춰 상담 후 정합니다.",
        "products": [
            ("4가지 크기", "138.7cm, 163.9cm, 189.3cm, 214.7cm 중에서 고를 수 있습니다."),
            ("빠른 펜 반응", "26ms 펜 반응 속도와 2,048단계 압력 감지. 손가락이나 손바닥으로 바로 지울 수 있습니다."),
            ("화이트보드 앱·AI 필기 도구", "콘텐츠를 옮기거나 크기를 바꿀 수 있고, 손글씨를 검색 가능한 글자로, 대충 그린 도형을 반듯한 도형으로 바꿉니다."),
            ("영상·웹 위에 바로 판서", "캡처하거나 멈추지 않고 영상이나 웹 화면 위에 바로 메모합니다. 멀티 윈도우 모드를 지원합니다."),
            ("무선 화면 공유", "스마트뷰+로 최대 9대 기기 화면을 무선으로 공유합니다(Windows·Android·iOS, 속도는 네트워크 환경에 따라 다름). AirPlay 2도 기본 지원합니다."),
            ("Flip 홈·워크스페이스", "화이트보드·노트 온·워크스페이스·화면 공유 앱을 홈에 모아 씁니다. 워크스페이스로 원격 PC·네트워크 드라이브·Office 365에 접속합니다(지역별 지원, 구독 필요)."),
            ("삼성 녹스 보안", "부팅부터 종료까지 여러 단계로 기기를 보호합니다."),
            ("눈부심 방지·슬림 디자인", "450nit 밝기와 눈부심 방지 코팅. LH75WMFWLGCXKR·LH85WMFWLGCXKR 모델은 두께 43.5mm입니다."),
            ("연결 단자", "USB-C 허브로 카메라·실물화상기를 연결 PC와 함께 쓰고, HDMI 출력으로 더 큰 화면이나 프로젝터에 미러링합니다. 75·85 모델은 OPS 슬롯 지원(OPS 모듈 별도)."),
            ("운영 관리 솔루션", "삼성 VXT로 콘텐츠와 기기를 원격 관리하고, SmartThings Pro로 IoT 기기를 제어합니다(각각 별도 구매)."),
        ],
        "gallery": [
            ("assets/hero/flip-pro-pen.webp", "Flip Pro 화면에 펜으로 판서하는 모습"),
            ("assets/hero/flip-pro-share.webp", "여러 기기 화면을 Flip Pro로 무선 공유하는 모습"),
            ("assets/hero/flip-pro-glare.webp", "밝은 회의실에서 눈부심 방지 화면을 보는 모습"),
        ],
        "spec_title": "주요 사양 (LH75WMFWLGCXKR 기준)",
        "spec": [
            ("해상도", "3,840 x 2,160"), ("밝기(Typ)", "450nit (유리 미포함)"), ("명암비", "4,000:1 (유리 미포함)"),
            ("응답 속도", "8ms"), ("HDMI 입력", "2개 (HDMI 2.0)"), ("USB", "2개 (전면 1, 후면 1)"), ("터치", "지원"),
            ("운영체제", "Tizen 9.0"), ("플래시 메모리", "64GB"), ("정격 입력", "AC 100~240V 50/60Hz"),
            ("소비전력(On Mode)", "385W"), ("제품 크기", "1735.4 x 1038.5 x 83.7 mm"), ("포장 크기", "1885 x 1171 x 210 mm"),
            ("무게", "53.6kg (포장 64.5kg)"), ("VESA", "400 x 400"), ("베젤 색상", "Gray White"),
        ],
        "source": ("https://www.samsung.com/sec/business/smart-signage/flip-pro-wmfx/LH75WMFWLGCXKR/",
                   "제품 설명·사양·제품 이미지 출처: 삼성전자 공식 제품 페이지. 사진은 이해를 돕기 위해 연출된 이미지이며, 사양은 모델별로 다를 수 있습니다."),
        "process": [
            ("도입 상담", "사용할 공간과 인원, 회의·수업 방식, 필요한 크기를 확인합니다."),
            ("현장 확인·견적", "설치 위치의 벽면·전원·네트워크를 확인하고 견적을 드립니다."),
            ("납품·설치", "설치 방식에 맞춰 납품하고 화면·터치·연결을 확인합니다."),
            ("사용 안내", "판서와 화면 공유 등 기본 사용법을 안내합니다."),
        ],
        "faq": [
            ("Flip Pro 전자칠판 가격은 얼마인가요?",
             "크기와 수량, 설치 방식, 함께 쓰는 구성에 따라 달라서 이 페이지에는 가격을 적지 않습니다. 상담 후 견적을 드립니다.", COST_FAQ_NOTE),
            ("어떤 크기가 있나요?",
             "138.7cm, 163.9cm, 189.3cm, 214.7cm 네 가지입니다. 공간 크기와 보는 거리에 맞춰 상담해 드립니다.", ""),
            ("노트북이나 스마트폰 화면을 띄울 수 있나요?",
             "스마트뷰+로 Windows·Android·iOS 기기 최대 9대의 화면을 무선으로 공유할 수 있고, AirPlay 2로 iPhone·iPad·Mac 화면도 띄울 수 있습니다. 속도는 네트워크 환경에 따라 다릅니다.", ""),
            ("VXT나 SmartThings Pro가 기본으로 들어 있나요?",
             "아니요. 삼성 VXT와 SmartThings Pro는 별도로 구매해야 합니다. VXT 운영은 사이니지 솔루션 페이지를 참고하세요.", ""),
            ("서비스 지역은 어디까지인가요?", COMMON_AREA, ""),
        ],
    },
    "mobile": {
        "title": "구미 임직원 휴대폰 특판 안내(SKT 구미공단점) | 유승토탈솔루션",
        "h1": "구미 임직원 휴대폰 특판 안내",
        "eyebrow": "MOBILE FOR BUSINESS",
        "service": "제휴기업 임직원 휴대폰 특판",
        "serviceType": "제휴기업 임직원 대상 SK텔레콤 휴대폰 특판",
        "desc": "구미공단 등 제휴기업 임직원과 가족을 위한 SK텔레콤 휴대폰 특판 안내. 접속코드로 우리 회사 전용 추가지원금을 확인하세요. SKT 구미공단점 054-474-6679.",
        "lead": [
            "제휴기업 임직원과 가족에게 휴대폰 전용 추가지원금을 안내하는 SK텔레콤 특판입니다.",
            "경북 구미공단을 중심으로 구미·경북 기업을 방문해 상담합니다.",
            "구미공단 입주 기업의 임직원과 총무·복지 담당자를 위한 서비스입니다.",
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
    f'<p>경북 구미시 1공단로 197-3 파라디아 상가 402호 <span>대표전화 <a href="{PHONE_TEL}">{PHONE}</a></span><span>이메일 <a href="mailto:{EMAIL}">{EMAIL}</a></span></p></div>'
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
        "products": mt["products"], "region": mt["region"], "order": len(case_rows),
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
            "areaServed": [{"@type": "City", "name": "구미시"}, {"@type": "AdministrativeArea", "name": "경상북도"}],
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
        more = (f'<p class="cat-more"><a class="text-link" href="/cases/#{slug}">이 품목 사례 {total}곳 모두 보기 →</a></p>' if total > 6
                else '<p class="cat-more"><a class="text-link" href="/cases/">전체 시공사례 보기 →</a></p>')
        cases_block = (
            f'<section class="cat-section" id="cases"><h2>{esc(PRODUCT_LABEL[slug])} 시공사례</h2>'
            '<p class="cat-intro">구미·경북 현장을 먼저 보여드리고, 그 밖의 지역 사례를 이어서 소개합니다. 사진을 눌러 사례 상세를 확인하세요.</p>'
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
    facts = (
        '<dl class="case-facts">'
        f'<dt>현장</dt><dd>{esc(r["title"])}</dd><dt>위치·구분</dt><dd>{esc(r["place"])}</dd><dt>연도</dt><dd>{esc(r["year"])}</dd>'
        f'<dt>품목</dt><dd>{product_links(r)}</dd><dt>시공·납품</dt><dd>(주)유승토탈솔루션 (경북 구미)</dd></dl>'
    )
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
    title = f"구미·경북 시공사례 {len(case_rows)}곳 | (주)유승토탈솔루션"
    desc = f"(주)유승토탈솔루션이 시공·납품한 시스템에어컨, LED 전광판, 사이니지, 가전 시공사례 {len(case_rows)}곳. 구미·경북 현장 사진과 내용을 품목별로 확인하세요."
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
            f'<section class="cat-section" id="{p}"><h2><a href="{PRODUCT_URL[p]}">{esc(PRODUCT_LABEL[p])}</a> 시공사례 {len(rows)}곳</h2><ul class="case-list-index">{items}</ul></section>'
        )
    body = (
        f'<body class="case-page">{HEADER}<main id="main" class="detail-main"><div class="wrap">'
        + breadcrumb_html([("홈", "/"), ("시공사례", "")])
        + f'<div class="detail-heading"><p class="eyebrow">PROJECT REFERENCES</p><h1>구미·경북 시공사례 {len(case_rows)}곳</h1></div>'
        + '<p class="lead-copy">(주)유승토탈솔루션이 설계·시공·납품한 현장입니다. 품목별로 모아 보았고, 사례 이름을 누르면 사진과 내용을 볼 수 있습니다. 한 사례가 두 품목에 걸치면 각 품목에 모두 나옵니다.</p>'
        + "".join(secs) + "</div></main>" + FOOTER + '<a class="floating-contact" href="/#contact"><span>↗</span><b>상담문의</b></a></body></html>'
    )
    write("cases/index.html", head(title, desc, url, "assets/og-image.jpg", "website", ld) + body)


# ---------------------------------------------------------------- sitemap / llms.txt
def build_sitemap():
    urls = [("/", "1.0"), ("/ehs.html", "0.7")] + [(f"/{s}/", "0.8") for s in CAT_ORDER] + [("/cases/", "0.7")] + [(f'/cases/{r["id"]}/', "0.6") for r in case_rows]
    xml = '<?xml version="1.0" encoding="UTF-8"?>\n<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">\n'
    xml += "".join(f"  <url><loc>{SITE}{u}</loc><lastmod>{LASTMOD}</lastmod><priority>{p}</priority></url>\n" for u, p in urls)
    xml += "</urlset>\n"
    write("sitemap.xml", xml)


def build_llms():
    s = open("llms.txt", encoding="utf-8").read()
    marker = "## 시공사례 페이지 (전체 목록)"
    if marker in s:
        s = s[: s.index(marker)].rstrip() + "\n"
    s += f"\n{marker}\n\n- [시공사례 전체 목록]({SITE}/cases/): 품목별로 모은 시공사례 {len(case_rows)}곳\n"
    for r in case_rows:
        labels = ", ".join(PRODUCT_LABEL[p] for p in r["products"])
        s += f'- [{r["title"]}]({SITE}/cases/{r["id"]}/): {labels}, {r["place"]}, {r["year"]}\n'
    write("llms.txt", s)


if __name__ == "__main__":
    for slug in CAT_ORDER:
        build_category(slug)
    for r in case_rows:
        build_case(r)
    build_case_index()
    build_sitemap()
    build_llms()
    print(f"OK: 품목 {len(CAT_ORDER)}개, 사례 {len(case_rows)}개")
