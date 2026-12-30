# 급지도 백엔드 CS 학습 사이트

급지도 백엔드에서 실제로 사용한 기술을 CS 개념부터 다시 설명하는 정적 HTML 사이트입니다. 17개 장마다 기본 원리에서 출발해 요청·데이터의 실제 흐름, 코드의 선택 이유, 장애를 좁히는 순서, 재현 가능한 학습 실험, 검증 범위와 면접 질문까지 이어집니다. JavaScript/CSS는 모두 저장소에 포함되어 외부 CDN 없이 동작합니다.

## 사실 관계

- **실제 구현:** 기준 백엔드 커밋 `46a140af8c259fa4d1ea8243fb5bd289a4d26f82`의 코드와 테스트를 인용합니다.
- **학습 실험:** HikariCP 풀 고갈 재현은 사용자가 제공한 대화 자료의 개념 실험입니다. 프로젝트의 운영 풀 크기나 부하 측정 결과가 아닙니다.
- **개념 비교:** Kubernetes는 현재 프로젝트에 배포되지 않았습니다. 개발 EC2는 JAR + systemd + Caddy이고 Docker Compose는 격리 E2E에 사용합니다.
- **검증 구분:** 통합 테스트 코드가 존재한다는 사실과 이 문서 작성 중 실행했다는 사실을 구분합니다. PostGIS 통합 테스트 일부는 `RUN_POSTGIS_IT=true`가 필요합니다.

## 로컬 미리보기

`index.html`을 직접 열거나 아래 명령으로 정적 서버를 실행합니다.

```bash
python3 -m http.server 8000
```

브라우저에서 `http://localhost:8000/`을 엽니다. 읽음 표시와 다크 모드는 브라우저 `localStorage`에 저장되어 같은 브라우저 안에서 유지됩니다.

## GitHub Pages 게시

이 사이트는 백엔드 개발 저장소와 분리된 `bricksky/Study` 저장소의 `main/docs`에서 게시합니다.

- 게시 주소: <https://bricksky.github.io/Study/>
- 게시 소스: `main` 브랜치의 `/docs`
- `index.html`과 `.nojekyll`을 `docs/`에 둡니다. `main`에 푸시하면 Pages가 다시 게시합니다.

GitHub Pages에 게시한 파일과 글은 웹에서 접근할 수 있습니다. `noindex` 메타 태그는 검색 엔진에 대한 요청일 뿐 접근 제한이 아닙니다. 현재 글에는 비밀값, 개인 정보, 실제 환경 변수 값은 넣지 않았습니다. 외부에 공개하기 전 원고와 코드 발췌를 다시 검토하세요.

## 백엔드 코드가 바뀌었을 때

사이트 생성기는 현재 코드를 읽어 발췌와 커밋 링크를 다시 만듭니다. Python 표준 라이브러리만 사용합니다.

```bash
PYTHONPYCACHEPREFIX=/tmp/geupjido-cs-pycache python3 tools/build.py /path/to/geupjido-backend
```

기본 원고는 `tools/lessons.py`, 개념·실험·면접 심화 원고는 `tools/deep_dives.py`에 있습니다. 모든 글에 심화 원고가 있는지 빌드할 때 확인합니다. 소스 파일이나 인용한 코드 앵커가 사라지면 빌드가 실패하므로 수정된 설명을 함께 검토하세요. 생성 후 `index.html`과 `lessons/`를 다시 커밋합니다.

## 자료 출처

본문의 코드 발췌 링크는 백엔드 저장소의 특정 커밋으로 고정했습니다. HikariCP 학습 장은 사용자가 제공한 `HikariCP.Docker.Kubernetes.md`에서 학습 방식만 참고했고, 프로젝트의 실제 상태는 저장소 코드로 다시 확인했습니다. 기존 17개 구현 아티클과 달리 이 사이트는 개념을 먼저 설명하도록 재구성했습니다.
