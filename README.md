# Si-Hyeon Paik 개인 학술 홈페이지

Jekyll 기반 개인 학술 홈페이지입니다. 프로젝트의 데이터는 `_data`의 YAML/JSON, 프로젝트 본문은 `_projects`의 Markdown으로 관리합니다. 디자인 구조는 al-folio의 간결한 학술 포트폴리오 방식을 참고했습니다.

## 구조

| 경로 | 용도 |
| --- | --- |
| `_pages/` | About, Publications, Projects, Posts, CV |
| `_projects/` | 프로젝트 상세 Markdown |
| `_data/` | 프로필, 논문, 프로젝트, CV, 블로그 설정과 게시글 |
| `_layouts/`, `_includes/` | 공통 화면 템플릿 |
| `assets/css/`, `assets/js/` | 디자인과 테마/메뉴/필터 동작 |
| `assets/img/`, `assets/pdf/` | 사진, 그림, PDF |
| `scripts/` | Tistory RSS 동기화 |
| `.github/workflows/` | GitHub Pages 배포 및 블로그 동기화 |

## 로컬 실행

Ruby 3.3과 Bundler를 설치한 뒤 프로젝트 루트에서 다음을 실행합니다.

```bash
bundle install
bundle exec jekyll serve --livereload
```

`http://127.0.0.1:4000/`에서 확인할 수 있습니다. 빌드만 검증하려면 `bundle exec jekyll build --trace`를 실행합니다.

### Windows PowerShell / VS Code

이 프로젝트의 로컬 검증 환경에는 Ruby+Devkit 3.3이 `C:\Ruby33-x64`에 설치되어 있습니다. VS Code에서 이 폴더를 연 뒤 PowerShell 터미널에서 다음 한 명령을 실행하세요.

```powershell
.\run_local.ps1
```

스크립트가 Ruby 경로를 찾고, 필요한 Gem이 없으면 설치한 다음, Jekyll을 LiveReload와 함께 시작합니다. 터미널에 `Server address: http://127.0.0.1:4000/`와 LiveReload 시작 메시지가 나타나면 `http://localhost:4000/`에 접속하세요. 중지는 `Ctrl+C`입니다.

PowerShell의 스크립트 실행 정책이 실행을 막는 경우, 사용자·시스템 정책을 변경하지 않고 해당 실행에만 다음 옵션을 적용할 수 있습니다.

```powershell
powershell.exe -NoProfile -ExecutionPolicy Bypass -File .\run_local.ps1
```

설치 직후 이미 열려 있던 PowerShell이나 VS Code는 이전 PATH를 유지해 `ruby`, `gem`, `bundle` 명령을 찾지 못할 수 있습니다. `run_local.ps1`은 그런 터미널에서도 설치된 Ruby를 직접 찾아 실행합니다. 개별 명령을 사용하려면 VS Code와 PowerShell을 완전히 종료한 뒤 다시 열고 `ruby -v`, `gem -v`, `bundle -v`를 확인하세요.

## 콘텐츠 수정

- **프로필:** `_data/profile.yml`의 소개 문장, `_data/social.yml`의 이메일·GitHub·LinkedIn 링크를 수정합니다. Google Scholar는 실제 주소를 등록하기 전까지 About에 표시하지 않습니다.
- **프로필 사진:** `assets/img/profile.jpg`를 추가합니다. 없으면 사진 영역이 숨겨집니다. 세로 사진을 권장합니다.
- **논문:** `_data/publications.yml`에서 제목, 저자 순서, `status`를 관리합니다. 현재 About과 Publications에는 대표 이미지 영역, 제목, 저자, 상태가 표시됩니다. `selected: true`인 항목만 About에 표시됩니다. 추후 `venue`, `year`, `abstract`, `paper_url`, `code_url`, `bibtex`에 실제 값을 입력하면 Publications 페이지에 해당 정보만 표시됩니다. `bibtex`에는 BibTeX 원문을 입력하며, 여러 줄이면 YAML 블록(`bibtex: |`)을 사용합니다. `doi`는 데이터에 보관할 수 있지만 현재 화면에는 표시하지 않습니다.
- **논문 대표 이미지:** PCB 논문은 `assets/img/publications/pcb-anomaly-detection/thumbnail.png`, 반도체 논문은 `assets/img/publications/semiconductor-anomaly-detection/thumbnail.png`에 파일을 추가합니다. 경로는 `_data/publications.yml`의 `thumbnail`에서 관리합니다. 파일이 없으면 4:3 Placeholder가 표시되고, 파일을 추가한 뒤 Jekyll을 다시 빌드하면 이미지가 자동으로 표시됩니다. 원본 이미지는 잘리지 않으며 4:3 이미지를 권장합니다.
- **프로젝트:** `_data/projects.yml`에 목록용 정보와 `url`을 추가하고 같은 슬러그로 `_projects/<slug>.md`를 만듭니다. 상세 본문에는 `## Overview`, `## My Contributions`, `## Research & Implementation`, `## Results`, `## Project Links`, `## References` 중 실제 내용이 있는 섹션만 작성합니다. Markdown 그림은 `![대체 텍스트]({{ '/assets/img/projects/<slug>/image.png' | relative_url }})` 형식을 사용합니다. PDF는 `assets/pdf/projects/`에 추가하고 `relative_url`을 적용합니다.
- **CV:** 교육, 수상, 활동, 기술, 자격증은 각각 `_data/education.yml`, `awards.yml`, `activities.yml`, `skills.yml`, `certifications.yml`에서 수정합니다. 언어 정보는 `_data/languages.yml`에 추가하면 표시됩니다.
- **CV PDF:** `assets/pdf/cv.pdf`를 추가하거나 교체하면 About의 CV 버튼과 CV 페이지의 다운로드 버튼에 자동 반영됩니다. About의 CV 버튼은 새 탭에서 PDF를 엽니다.
- **색상과 글꼴:** `assets/css/style.css`의 `:root`에서 기본 다크 색상을, `:root[data-theme='light']`에서 라이트 색상을 수정합니다. 첫 줄에서 Inter 폰트를 설정합니다. 최초 방문은 다크 모드이며 선택한 테마는 브라우저에 저장됩니다.
- **CV 목차:** CV의 9개 섹션 제목에서 목차가 자동 생성됩니다. 제목이나 섹션 순서를 바꾸려면 `_pages/cv.md`를 수정합니다.

빈 이미지 및 PDF 디렉터리는 `.gitkeep`으로 유지됩니다. 파일이 없을 때 깨진 이미지나 PDF 버튼을 표시하지 않습니다.

## Tistory 게시글 동기화

`_data/blog.yml`의 `site_url`과 `rss_url`에 실제 주소를 입력합니다. 주소가 비어 있으면 동기화는 안전하게 건너뛰며 게시글 카드도 표시되지 않습니다. 로컬 수동 동기화:

```bash
python -m pip install -r scripts/requirements.txt
python scripts/sync_tistory.py
```

GitHub Actions의 **Sync Tistory posts**를 수동 실행하거나, 주소 설정 후 30분 간격의 예약 실행을 기다립니다. 작업은 RSS의 신규/수정 게시글을 `_data/posts.json`에 저장하고 변경이 있을 때만 커밋합니다. GitHub Actions에서 `GITHUB_TOKEN`으로 만든 커밋은 일반 `push` 워크플로를 자동으로 다시 실행하지 않으므로, 동기화 워크플로의 별도 배포 작업이 최신 게시글을 바로 배포합니다. RSS에서 사라진 게시글은 삭제하지 않습니다. 삭제 또는 비공개가 확실한 경우 JSON에서 직접 제거하세요. 네트워크 오류가 나면 기존 JSON은 유지됩니다.

게시글 카테고리는 티스토리 RSS의 상위 카테고리 태그가 `Paper Review`, `Research Notes`, `AI Trends`와 일치할 때만 분류하며, 알 수 없는 카테고리는 비워 둡니다. 제목에 해당 카테고리의 정확한 접두어가 있으면 제거합니다. 분류 규칙은 `scripts/sync_tistory.py`의 `map_category`와 `clean_title`에서 관리합니다.

## GitHub Pages 배포

1. `paiksihyeon` 계정에서 **`paiksihyeon.github.io`**라는 Public 저장소가 아직 없는지 다시 확인합니다. 기존 저장소가 있으면 덮어쓰지 않습니다.
2. 새 저장소를 만들고 이 폴더를 `main` 브랜치에 연결합니다. 기존 `portfolio` 저장소는 사용하지 않습니다.
3. 저장소의 **Settings → Pages → Build and deployment → Source**를 **GitHub Actions**로 설정합니다.
4. `main`에 푸시하면 `Deploy website`가 빌드 및 배포합니다. 배포 후 `https://paiksihyeon.github.io/`를 확인합니다.

예시 명령은 **새 빈 저장소**가 생성된 경우에만 사용합니다.

```bash
git remote add origin https://github.com/paiksihyeon/paiksihyeon.github.io.git
git add .
git commit -m "Build academic website"
git push -u origin main
```

## 문제 해결

- `bundle`을 찾지 못하면 Ruby 설치 및 PATH를 확인하고 VS Code 터미널을 다시 엽니다.
- Jekyll 빌드 오류가 나면 `bundle install` 후 `bundle exec jekyll build --trace`를 실행합니다.
- 새 페이지가 보이지 않으면 `_config.yml`의 `include: - _pages`, front matter의 `permalink`를 확인합니다.
- 깨진 그림이 있으면 파일명 대소문자, 확장자, `relative_url` 사용 여부를 확인합니다.
- 배포 실패 시 Actions 로그와 Pages의 Source 설정을 확인합니다.
- Tistory 동기화 실패 시 Actions 로그, RSS URL, RSS 응답을 확인합니다. 기존 게시글은 유지됩니다.

이 프로젝트에는 실제로 제공된 정보만 입력했습니다. 사진, PDF, 확인되지 않은 외부 소셜 URL, 상세 연구 기여와 성과는 소유자가 직접 추가해야 합니다.
