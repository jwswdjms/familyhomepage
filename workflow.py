#!/usr/bin/env python3
"""
우리 가족 홈페이지 설정 스크립트

하는 일
1. Supabase 주소와 anon key를 index.html, family(1)~(4).html에 넣습니다.
2. 관리자 이메일(dad, mom, me, bro)을 family(1)~(4).html의 ADMIN_EMAIL에 넣습니다.
3. Supabase SQL Editor에 붙여넣을 setup.sql을 만듭니다.
4. 아직 채워지지 않은 자리표시(여기에...)가 남았는지 확인합니다.

사용법
    python3 workflow.py            # 값을 입력받아 설정
    python3 workflow.py --check    # 남은 자리표시만 확인

주의
- family 페이지의 ADMIN_EMAIL은 HTML에 그대로 들어갑니다. 저장소를 공개하면 이메일도 공개됩니다.
  비공개 저장소를 쓰거나, 실제 권한은 Supabase(page_admins)에서만 판단한다는 점을 기억하세요.
- 비밀번호는 이 스크립트에서 다루지 않습니다. Supabase 대시보드에서 계정을 만들 때만 입력하세요.
"""

import re
import sys
from pathlib import Path

BASE = Path(__file__).resolve().parent
INDEX = BASE / "index.html"
FAMILY_PAGES = {n: BASE / f"family({n}).html" for n in range(1, 5)}
ADMIN_NAMES = {1: "dad", 2: "mom", 3: "me", 4: "bro"}
SQL_OUT = BASE / "setup.sql"
PLACEHOLDER = "여기에"


def replace_const(text, name, value):
    pattern = re.compile(rf"const {name} = '[^']*';")
    if not pattern.search(text):
        raise SystemExit(f"[오류] {name} 줄을 찾지 못했습니다.")
    return pattern.sub(f"const {name} = '{value}';", text)


def write_html(path, edits):
    text = path.read_text(encoding="utf-8")
    for name, value in edits.items():
        text = replace_const(text, name, value)
    path.write_text(text, encoding="utf-8")
    print(f"  ✔ {path.name} 갱신")


def build_sql(emails):
    e = emails
    return f"""-- 관리자 권한 테이블 (한 번만 실행)
create table if not exists page_admins (
  page text not null,
  email text not null,
  primary key (page, email)
);

alter table page_admins enable row level security;

drop policy if exists "본인 권한 행만 조회" on page_admins;
create policy "본인 권한 행만 조회"
on page_admins for select
to authenticated
using (email = lower(auth.jwt() ->> 'email'));

insert into page_admins (page, email) values
  ('index', '{e['dad']}'),
  ('index', '{e['mom']}'),
  ('index', '{e['me']}'),
  ('index', '{e['bro']}'),
  ('family1', '{e['dad']}'),
  ('family2', '{e['mom']}'),
  ('family3', '{e['me']}'),
  ('family4', '{e['bro']}')
on conflict do nothing;
"""


def check():
    leftovers = []
    for path in [INDEX, *FAMILY_PAGES.values()]:
        if not path.exists():
            leftovers.append(f"{path.name}: 파일 없음")
            continue
        for lineno, line in enumerate(path.read_text(encoding="utf-8").splitlines(), 1):
            if PLACEHOLDER in line and line.lstrip().startswith("const "):
                leftovers.append(f"{path.name}:{lineno}: {line.strip()}")
    if leftovers:
        print("아직 채워지지 않은 자리표시:")
        for item in leftovers:
            print("  -", item)
    else:
        print("모든 자리표시가 채워졌습니다.")


def ask(prompt):
    value = input(prompt).strip()
    if not value:
        raise SystemExit("[중단] 빈 값은 넣을 수 없습니다.")
    return value


def setup():
    print("Supabase 프로젝트 정보 (Settings → API)")
    url = ask("  Project URL (https://xxxx.supabase.co): ")
    key = ask("  anon public key: ")

    print("\n관리자 이메일 (소문자로 입력됩니다)")
    emails = {name: ask(f"  {name}: ").lower() for name in ADMIN_NAMES.values()}

    print("\n파일 갱신 중...")
    write_html(INDEX, {"SUPABASE_URL": url, "SUPABASE_ANON_KEY": key})
    for n, path in FAMILY_PAGES.items():
        write_html(path, {
            "SUPABASE_URL": url,
            "SUPABASE_ANON_KEY": key,
            "ADMIN_EMAIL": emails[ADMIN_NAMES[n]],
        })

    SQL_OUT.write_text(build_sql(emails), encoding="utf-8")
    print(f"  ✔ {SQL_OUT.name} 생성")

    print("\n완료. 다음 단계")
    print("  1. setup.sql 내용을 Supabase SQL Editor에서 실행")
    print("  2. Authentication → Users에서 관리자 계정 4개 생성")
    print("  3. 파일을 GitHub에 올리고 Pages 설정")
    print("  4. python3 workflow.py --check 로 자리표시가 남았는지 확인")


def main():
    if "--check" in sys.argv:
        check()
    else:
        setup()


if __name__ == "__main__":
    main()
