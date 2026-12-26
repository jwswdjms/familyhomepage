# 우리의 집 — 가족 홈페이지

가족 소개와 전체·개인별 사진 앨범을 한곳에서 보는 반응형 홈페이지입니다.

## 주요 기능
- 가족 소개 및 가족별 사진 앨범
- 전체 사진과 가족별 사진 필터
- 사진 크게 보기와 이전/다음 사진 이동
- Supabase Auth 이메일 로그인 및 로그아웃
- `page_admins` 권한이 있는 계정만 허용된 앨범에 사진 업로드
- 모바일 화면 지원

## Supabase 연결
기존 프로젝트의 Supabase URL과 Publishable Key를 유지했습니다. 설정은 `index.html` 안의 `SUPABASE_URL` 및 `SUPABASE_ANON_KEY`에 있습니다. 비밀 키나 `service_role` 키는 브라우저 코드에 넣지 마세요.

기존 데이터 구조를 사용합니다.
- Storage bucket: `photos`
- Table: `photos` (`id`, `path`, `title`, `page`, `created_at`)
- Table: `page_admins` (`page`, `email`)
- 앨범 식별자: `index`, `family1`, `family2`, `family3`, `family4`

사진 조회·업로드가 동작하려면 Supabase의 기존 RLS 및 Storage 정책이 올바르게 설정되어 있어야 합니다. 화면에서 관리자 메뉴를 숨기는 것만으로 보안이 보장되지는 않습니다.

## 배포
GitHub Pages를 사용한다면 저장소의 **Settings → Pages**에서 `Deploy from a branch`, `main`, `/(root)`를 선택하세요.

기존 가족별 HTML을 단일 홈페이지로 통합했으며 앨범 식별자를 유지해 기존 사진 데이터와 연결되도록 구성했습니다.
