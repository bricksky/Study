#!/usr/bin/env python3
"""Generate a self-contained, static GitHub Pages study site from a backend checkout."""

import argparse
import html
import re
import subprocess
from pathlib import Path

from lessons import LESSONS
from deep_dives import DEEP_DIVES


ROOT = Path(__file__).resolve().parents[1]
REPO_URL = "https://github.com/sugkamoney/geupjido-backend"
GITHUB = f"{REPO_URL}/blob"
TOKENS = re.compile(
    r"(?P<comment>//[^\n]*|#[^\n]*|--[^\n]*)"
    r"|(?P<string>\"(?:\\.|[^\"\\])*\"|'(?:\\.|[^'\\])*')"
    r"|(?P<keyword>\b(?:public|private|static|final|return|if|else|new|class|record|void|int|boolean|SELECT|FROM|WHERE|JOIN|ORDER|BY|CREATE|INDEX|ON|USING|GIST|AND|OR|DO|NOTHING|TRUE|false|true|FROM|RUN|COPY|ENTRYPOINT)\b)"
    r"|(?P<number>\b\d+(?:\.\d+)?\b)"
)


def highlight(source):
    result, position = [], 0
    for match in TOKENS.finditer(source):
        result.append(html.escape(source[position:match.start()]))
        result.append(f'<span class="tok-{match.lastgroup}">{html.escape(match.group())}</span>')
        position = match.end()
    result.append(html.escape(source[position:]))
    return "".join(result)


def excerpt(repo, ref, commit):
    label, relative, needle, before, after = ref
    path = repo / relative
    if not path.is_file():
        raise FileNotFoundError(path)
    lines = path.read_text(encoding="utf-8").splitlines()
    matches = [i for i, line in enumerate(lines) if needle in line]
    if not matches:
        raise ValueError(f"source anchor missing: {relative}: {needle}")
    pos = matches[0]
    first, end = max(0, pos - before), min(len(lines), pos + after + 1)
    code = "\n".join(lines[first:end])
    url = f"{GITHUB}/{commit}/{relative}#L{first + 1}-L{end}"
    return (
        '<figure class="code-figure">'
        f'<figcaption>{html.escape(label)}<a href="{html.escape(url, quote=True)}" '
        'target="_blank" rel="noopener noreferrer" aria-label="원본 코드 새 창에서 보기">원본 코드 ↗</a></figcaption>'
        f'<pre><code>{highlight(code)}</code></pre>'
        f'<div class="code-foot">{html.escape(relative)} · {first + 1}–{end}행 · {commit[:7]}</div>'
        '</figure>'
    )


def page_shell(title, description, inner, prefix=""):
    return f'''<!doctype html>
<html lang="ko">
<head>
  <meta charset="utf-8">
  <meta name="viewport" content="width=device-width, initial-scale=1">
  <meta name="description" content="{html.escape(description, quote=True)}">
  <meta name="robots" content="noindex,nofollow">
  <meta name="theme-color" content="#ffffff">
  <title>{html.escape(title)} · 급지도 CS 노트</title>
  <link rel="icon" type="image/svg+xml" href="{prefix}assets/favicon.svg">
  <link rel="stylesheet" href="{prefix}assets/site.css">
  <script defer src="{prefix}assets/site.js"></script>
</head>
<body>
  <header class="site-header"><div class="site-header-inner">
    <a class="brand" href="{prefix}index.html" aria-label="급지도 CS 노트 홈"><span class="brand-mark">G</span>급지도 CS 노트</a>
    <div class="header-actions"><span class="header-caption">개념부터 코드까지</span><button id="theme-toggle" class="icon-button" type="button" aria-label="색상 모드 바꾸기" title="색상 모드 바꾸기">◐</button></div>
  </div></header>
  {inner}
  <footer class="site-footer"><div>급지도 백엔드 학습 노트 · 실제 구현과 학습용 비교를 구분해 기록합니다.</div><a href="{prefix}index.html">전체 목차로</a></footer>
</body>
</html>'''


def card(lesson, index):
    slug = lesson["slug"]
    return f'''<article class="lesson-card" data-search="{html.escape((lesson['title'] + ' ' + lesson['lead'] + ' ' + lesson['category']).lower(), quote=True)}" data-category="{html.escape(lesson['category'])}">
      <div class="card-copy"><div class="card-meta"><span class="category">{html.escape(lesson['category'])}</span><span>{index:02d} / {len(LESSONS):02d}</span><span>약 {lesson['time'] + 10}분</span></div>
      <h2><a href="lessons/{slug}.html">{html.escape(lesson['title'])}</a></h2><p>{html.escape(lesson['lead'])}</p>
      <div class="card-bottom"><span class="read-indicator" data-read-indicator="{slug}">읽기 전</span><a href="lessons/{slug}.html" aria-label="{html.escape(lesson['title'])} 읽기">글 읽기 <span aria-hidden="true">↗</span></a></div></div>
      <div class="card-visual" aria-hidden="true"><span>{index:02d}</span><div class="visual-line"><i></i><i></i><i></i></div><small>{html.escape(lesson['flow'][0])} → {html.escape(lesson['flow'][-1])}</small></div>
    </article>'''


def build_index():
    categories = list(dict.fromkeys(item["category"] for item in LESSONS))
    filters = '<button class="filter is-active" type="button" data-filter="all">전체</button>' + ''.join(
        f'<button class="filter" type="button" data-filter="{html.escape(category)}">{html.escape(category)}</button>'
        for category in categories
    )
    body = f'''<main class="index-main">
      <section class="intro"><p class="eyebrow">BACKEND ENGINEERING · STUDY SERIES</p>
      <h1>코드에서 출발해,<br><span>원리까지 설명할 수&nbsp;있게</span></h1>
      <p class="intro-lead">급지도 백엔드의 실제 구현을 바탕으로 네트워크, 데이터베이스, 배치, 배포를 다시 공부합니다. 각 글에서 개념의 동작 원리, 코드의 선택 이유, 검증의 범위, 면접에서 설명할 문장까지 이어 읽을 수 있습니다.</p>
      <div class="intro-facts"><span>{len(LESSONS)}개 학습 장</span><span>실제 코드와 테스트 연결</span><span>운영 · 실험 · 비교 구분</span></div></section>
      <section class="guide" aria-label="학습 방법"><h2>이 자료를 읽는 방법</h2><div class="guide-grid">
        <p><strong>원리부터</strong><br>기술 용어의 정의와 내부 동작을 먼저 이해합니다.</p>
        <p><strong>코드에서 확인</strong><br>현재 저장소의 구현을 읽고, 왜 그렇게 나눴는지 살펴봅니다.</p>
        <p><strong>증거를 구분</strong><br>테스트가 검증한 범위와 아직 측정하지 않은 부분을 따로 봅니다.</p>
      </div></section>
      <section class="catalog" id="catalog"><div class="catalog-head"><div><p class="eyebrow">CONTENTS</p><h2>학습 목차 <span class="progress-label" id="progress-label">0 / {len(LESSONS)} 읽음</span></h2></div><input id="lesson-search" class="search" type="search" placeholder="개념이나 기술 검색" aria-label="학습 글 검색"></div>
      <div class="filters" aria-label="분야 필터">{filters}</div>
      <div class="lesson-list">{''.join(card(lesson, i) for i, lesson in enumerate(LESSONS, 1))}</div><p id="empty-state" class="empty-state" hidden>검색 결과가 없습니다.</p></section>
      <section class="scope"><h2>사실 관계의 기준</h2><p><strong>실제 구현</strong>은 현재 백엔드 저장소의 코드와 테스트를 가리킵니다. <strong>학습 실험</strong>은 개념을 재현하기 위한 제안입니다. <strong>개념 비교</strong>는 아직 도입하지 않은 기술을 현재 구조와 견준 것입니다. Hikari 풀 크기 실험과 Kubernetes는 운영 사실로 쓰지 않았습니다.</p></section>
    </main>'''
    (ROOT / "index.html").write_text(page_shell("전체 목차", "급지도 백엔드 CS 개념 학습 자료", body), encoding="utf-8")


def build_lesson(repo, commit, lesson, index):
    slug = lesson["slug"]
    deep_dive = DEEP_DIVES[slug]
    prev_link = f'<a href="{LESSONS[index-2]["slug"]}.html">← 이전 글</a>' if index > 1 else '<span></span>'
    next_link = f'<a href="{LESSONS[index]["slug"]}.html">다음 글 →</a>' if index < len(LESSONS) else '<a href="../index.html">목차로 →</a>'
    flow = '<span class="flow-arrow" aria-hidden="true">→</span>'.join(
        f'<span class="flow-step">{html.escape(step)}</span>' for step in lesson["flow"]
    )
    section_plan = []
    for original_index, original in enumerate(lesson["sections"]):
        section_plan.append((*original, original_index == 1))
        section_plan.extend((heading, paragraphs, False)
                            for heading, paragraphs in deep_dive["after"][original_index])
    sections = []
    for s_index, (heading, paragraphs, show_code) in enumerate(section_plan):
        p_html = ''.join(f'<p>{p}</p>' for p in paragraphs)
        sections.append(f'<section class="article-section" id="section-{s_index+1}"><h2>{html.escape(heading)}</h2>{p_html}</section>')
        if show_code:
            sections.append('<div class="code-group"><p class="eyebrow">IN THE CODE</p><h2>코드로 다시 읽기</h2>' +
                            ''.join(excerpt(repo, ref, commit) for ref in lesson["code"]) + '</div>')
    questions = ''.join(
        f'<details class="qa"><summary>{html.escape(q)}</summary><p>{a}</p></details>'
        for q, a in [*lesson["qa"], *deep_dive["qa"]]
    )
    section_nav = ''.join(
        f'<a href="#section-{i+1}">{html.escape(section[0])}</a>'
        for i, section in enumerate(section_plan)
    )
    body = f'''<main class="article-main" data-lesson="{slug}">
      <nav class="breadcrumb" aria-label="현재 위치"><a href="../index.html">전체 목차</a><span>›</span><span>{html.escape(lesson['category'])}</span></nav>
      <article><header class="article-header"><div class="article-meta"><span class="category">{html.escape(lesson['category'])}</span><span>{index:02d} / {len(LESSONS):02d}</span><span>약 {lesson['time'] + 10}분</span></div>
      <h1>{html.escape(lesson['title'])}</h1><p class="article-lead">{html.escape(lesson['lead'])}</p>
      <button class="read-button" type="button" data-mark-read="{slug}" aria-pressed="false"><span class="check-box" aria-hidden="true">✓</span><span class="read-button-label">읽음 표시</span></button></header>
      <div class="study-question"><span>이 글의 질문</span><p>{html.escape(lesson['question'])}</p></div>
      <nav class="article-toc" aria-label="이 글의 목차"><strong>이 글에서</strong>{section_nav}<a href="#interview">면접 질문</a></nav>
      <figure class="flow-figure"><div class="flow-track">{flow}</div><figcaption>{html.escape(lesson['title'])} · 개념 흐름</figcaption></figure>
      {''.join(sections)}
      <section class="verification"><p class="eyebrow">WHAT WAS CHECKED</p><h2>검증의 범위</h2><p>{lesson['evidence']}</p></section>
      <section class="interview" id="interview"><p class="eyebrow">INTERVIEW PRACTICE</p><h2>설명해 보기</h2><p class="interview-intro">답을 열기 전에 내 말로 먼저 설명해 보세요.</p>{questions}</section>
      <div class="source-stamp">기준 코드: <a href="{REPO_URL}/tree/{commit}" target="_blank" rel="noopener noreferrer">geupjido-backend {commit[:7]} ↗</a><br>학습용 해설입니다. 실행 결과와 운영 상태는 각 글의 검증 범위를 확인하세요.</div>
      </article><nav class="article-pager" aria-label="다른 글">{prev_link}<a href="../index.html">전체 목차</a>{next_link}</nav>
    </main>'''
    (ROOT / "lessons" / f"{slug}.html").write_text(
        page_shell(lesson["title"], lesson["lead"], body, "../"), encoding="utf-8"
    )


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("source", type=Path, help="geupjido-backend checkout path")
    args = parser.parse_args()
    repo = args.source.resolve()
    commit = subprocess.check_output(["git", "rev-parse", "HEAD"], cwd=repo, text=True).strip()
    assert {lesson["slug"] for lesson in LESSONS} == set(DEEP_DIVES), "심화 원고는 모든 글에 있어야 합니다."
    for lesson in LESSONS:
        expansion = DEEP_DIVES[lesson["slug"]]
        assert len(expansion["after"]) == len(lesson["sections"])
        assert sum(map(len, expansion["after"])) >= 3
        assert len(expansion["qa"]) >= 2
    expected = {f"{lesson['slug']}.html" for lesson in LESSONS}
    for old_page in (ROOT / "lessons").glob("*.html"):
        if old_page.name not in expected:
            old_page.unlink()
    build_index()
    for index, lesson in enumerate(LESSONS, 1):
        build_lesson(repo, commit, lesson, index)
    print(f"Generated {len(LESSONS)} lessons at {ROOT} from {commit}")


if __name__ == "__main__":
    main()
