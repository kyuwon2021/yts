"""IndexNow 로 바뀐 주소를 빙·네이버 등 검색엔진에 알린다.

기본은 '미리보기'(전송 안 함). 배포가 끝난 뒤에만 --send 를 붙여 실행한다.

  python scripts/indexnow.py                    # 직전 커밋에서 바뀐 페이지 주소 미리보기
  python scripts/indexnow.py --since origin/main~3   # 특정 커밋 이후 바뀐 주소
  python scripts/indexnow.py --all              # sitemap.xml 의 전체 주소
  python scripts/indexnow.py URL [URL ...]      # 직접 지정
  python scripts/indexnow.py --send ...         # 실제 전송 (배포 후)

키 파일: 사이트 루트의 <키>.txt (내용 = 키). 키를 바꾸면 파일 이름과 내용도 함께 바꾼다.
"""
import argparse
import glob
import json
import os
import re
import subprocess
import sys
import urllib.error
import urllib.request

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
SITE = "https://jb2b.co.kr"
HOST = "jb2b.co.kr"
ENDPOINT = "https://api.indexnow.org/indexnow"


def find_key():
    for p in glob.glob(os.path.join(ROOT, "*.txt")):
        name = os.path.basename(p)[:-4]
        if re.fullmatch(r"[0-9a-f]{32}", name) and open(p, encoding="utf-8").read().strip() == name:
            return name
    sys.exit("IndexNow 키 파일(<32자리 키>.txt)을 사이트 루트에서 찾지 못했습니다.")


def sitemap_urls():
    xml = open(os.path.join(ROOT, "sitemap.xml"), encoding="utf-8").read()
    return re.findall(r"<loc>([^<]+)</loc>", xml)


def file_to_url(path):
    """저장소 파일 경로 → 공개 주소 (페이지가 아니면 None)"""
    path = path.replace("\\", "/")
    if path == "index.html":
        return SITE + "/"
    if path in ("ehs.html", "llms.txt"):
        return f"{SITE}/{path}"
    if path.endswith("/index.html"):
        return f"{SITE}/{path[:-len('index.html')]}"
    return None


def changed_urls(since):
    out = subprocess.run(["git", "-c", "core.quotepath=off", "diff", "--name-only", since, "HEAD"],
                         cwd=ROOT, capture_output=True, text=True, encoding="utf-8", check=True).stdout.split()
    listed = set(sitemap_urls())
    urls = []
    for p in out:
        u = file_to_url(p)
        if u and (u in listed or u.endswith("llms.txt")) and u not in urls:
            urls.append(u)
    if any(p in ("content.json", "app.js") for p in out) and SITE + "/" not in urls:
        urls.insert(0, SITE + "/")
    return urls


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("urls", nargs="*", help="알릴 주소 (생략하면 git 변경분)")
    ap.add_argument("--since", default="HEAD~1", help="이 커밋 이후 바뀐 페이지 (기본 HEAD~1)")
    ap.add_argument("--all", action="store_true", help="sitemap.xml 전체 주소")
    ap.add_argument("--send", action="store_true", help="실제 전송 (배포 후에만)")
    a = ap.parse_args()

    key = find_key()
    urls = a.urls or (sitemap_urls() if a.all else changed_urls(a.since))
    urls = [u for u in urls if u.startswith(SITE + "/")]
    if not urls:
        print("알릴 주소가 없습니다.")
        return
    payload = {"host": HOST, "key": key, "keyLocation": f"{SITE}/{key}.txt", "urlList": urls[:10000]}
    print(f"주소 {len(payload['urlList'])}건")
    for u in payload["urlList"]:
        print(" ", u)
    if not a.send:
        print("\n미리보기만 했습니다. 배포가 끝난 뒤 --send 를 붙여 실행하세요.")
        return
    req = urllib.request.Request(ENDPOINT, data=json.dumps(payload).encode("utf-8"),
                                 headers={"Content-Type": "application/json; charset=utf-8"}, method="POST")
    try:
        with urllib.request.urlopen(req, timeout=30) as r:
            print("응답:", r.status, "(200·202 = 접수됨)")
    except urllib.error.HTTPError as e:
        print("응답:", e.code, e.read().decode("utf-8", "replace")[:300])
        print("403 = 키 파일이 아직 공개되지 않음(배포 확인), 422 = 주소가 사이트와 맞지 않음, 429 = 너무 자주 보냄")
        sys.exit(1)


if __name__ == "__main__":
    main()
