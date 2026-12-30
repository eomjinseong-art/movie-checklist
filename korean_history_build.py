#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Generate korean-history.html (한국사 영화) from korean_history_films_part1/2/3. Not a deploy build step.
Template pieces come from the current italy.html so layout, ads, tabs and sync stay identical."""
import html
import json
import re
from pathlib import Path

from korean_history_films_part1 import PART1
from korean_history_films_part2 import PART2
from korean_history_films_part3 import PART3

ROOT = Path(__file__).resolve().parent
FILMS = PART1 + PART2 + PART3
SITE = "https://movie-checklist-sigma.vercel.app"
ERA_ORDER = ["고대·삼국", "고려", "조선 전기", "조선 후기", "대한제국·일제강점기", "광복·한국전쟁", "현대사"]
ERA_TAG = {
    "고대·삼국": "고대삼국",
    "고려": "고려",
    "조선 전기": "조선전기",
    "조선 후기": "조선후기",
    "대한제국·일제강점기": "일제강점기",
    "광복·한국전쟁": "광복한국전쟁",
    "현대사": "현대사",
}
TAG_ORDER = [ERA_TAG[e] for e in ERA_ORDER] + ["입문추천"]
TAG_LABEL = {ERA_TAG[e]: e for e in ERA_ORDER}
TAG_LABEL["입문추천"] = "입문 추천"
KEY_RE = re.compile(r"^[a-z0-9][a-z0-9-]{0,63}:[a-z0-9][a-z0-9-]{0,127}$", re.I)
RATINGS = None
SITE_MOVIES = None

BEGINNER = [
    ("ansi", "안시성 (2018, 12세) — [삼국] 고구려의 기상과 고구려-당 전쟁(645)을 스케일 있게 체감"),
    ("forbidden-dream", "천문: 하늘에 묻는다 (2019, 12세) — [조선 전기] 세종 시대의 과학·문화 전성기와 군신 관계"),
    ("face-reader", "관상 (2013, 15세) 또는 왕과 사는 남자 (2026, 12세) — [조선 전기] 계유정난(1453)과 단종 유배(1457)를 앞뒤로 연결해 보면 이해가 배가됨"),
    ("hansan", "한산: 용의 출현 (2022, 12세) — [조선 전기] 임진왜란과 이순신 전략(학익진)을 가장 깔끔하게 정리"),
    ("fortress", "남한산성 (2017, 15세) — [조선 후기] 병자호란(1636) 속 명분(척화) vs 실리(주화)의 치열한 외교 논쟁"),
    ("throne", "사도 (2015, 12세) — [조선 후기] 영조~정조 시대를 이해하는 핵심 열쇠, 임오화변(1762)"),
    ("harbin", "하얼빈 (2024, 15세) 또는 동주 (2016, 12세) — [일제강점기] 무장 의거(1909)와 일제 말기 지식인의 저항(1945)을 각각 대표"),
    ("malmoe", "말모이 (2019, 12세) — [일제강점기] 민족 말살 통치 속 우리말을 지킨 조선어학회 실화(입문·가족 시청에도 부담 적음)"),
    ("seoul-spring", "서울의 봄 (2023, 12세) — [현대사] 12·12 군사반란(1979)을 압도적 몰입감으로 정리 (이어서 '남산의 부장들'을 보면 10·26~12·12 흐름 완성)"),
    ("taxi-driver", "택시운전사 (2017, 15세) 또는 1987 (2017, 15세) — [현대사] 5·18 광주 민주화운동(1980)과 6월 민주항쟁(1987)으로 민주화 흐름 마무리"),
]
BEGINNER_IDS = {
    "ansi", "forbidden-dream", "face-reader", "hansan", "fortress",
    "throne", "harbin", "malmoe", "seoul-spring", "taxi-driver",
}


def site_movies():
    raw = (ROOT / "movies-data.js").read_text(encoding="utf-8")
    raw = raw.replace("window.MOVIE_CHECKLIST_DATA = ", "", 1).strip().rstrip(";")
    data = json.loads(raw)
    out = {}
    for g in ("actors", "directors", "themes"):
        for a in data.get(g, []):
            for m in a["movies"]:
                out.setdefault(f"{a['id']}:{m['id']}", m)
    return out


def imdb_rating(tid):
    global RATINGS
    if RATINGS is None:
        RATINGS = json.loads((ROOT / "korean_history_ratings.json").read_text(encoding="utf-8"))
    return RATINGS[tid]


def esc(v):
    return html.escape(str(v), quote=True)


def score_of(f):
    """Reuse the score already shown elsewhere on the site for linked films; otherwise IMDb weighted rating."""
    global SITE_MOVIES
    if SITE_MOVIES is None:
        SITE_MOVIES = site_movies()
    for k in f.get("links") or []:
        m = SITE_MOVIES.get(k)
        if m and "score" in m:
            return (m["score"], bool(m.get("scoreEstimated")), m.get("imdb"), m.get("imdbVotes"))
    r, v = imdb_rating(f["imdb"])
    wr = (v / (v + 10000)) * r + (10000 / (v + 10000)) * 6.9
    return (round(wr * 10, 1), True, r, v)


def known_keys():
    keys = set(site_movies())
    for page in ("true-stories.html", "space.html", "boxing.html", "whisky.html", "italy.html"):
        keys |= set(re.findall(r'data-keys="([^"]+)"', (ROOT / page).read_text(encoding="utf-8")))
    out = set()
    for k in keys:
        out |= set(k.split(","))
    return out


def tags_of(f):
    tags = [ERA_TAG[f["era"]]]
    if f.get("beginner") or f["id"] in BEGINNER_IDS:
        tags.append("입문추천")
    return tags


def validate():
    ids = [f["id"] for f in FILMS]
    assert len(FILMS) == 56, len(FILMS)
    assert len(ids) == len(set(ids)), "duplicate id"
    known = known_keys()
    eras = []
    for f in FILMS:
        for field in ("ko", "en", "era", "event", "grade", "kind", "figures", "plot", "adapt", "learn", "imdb"):
            assert str(f.get(field, "")).strip(), (f["id"], field)
        assert f["era"] in ERA_ORDER, (f["id"], f["era"])
        assert f["caution"] in ("", "주의", "불가"), (f["id"], f["caution"])
        if not eras or eras[-1] != f["era"]:
            eras.append(f["era"])
        for t in tags_of(f):
            assert t in TAG_ORDER and " " not in t, (f["id"], t)
        for k in f.get("links") or []:
            assert KEY_RE.match(k) and k in known, (f["id"], k)
        score_of(f)
    assert eras == ERA_ORDER, eras
    beginner_flagged = {f["id"] for f in FILMS if f.get("beginner") or f["id"] in BEGINNER_IDS}
    assert beginner_flagged == BEGINNER_IDS, beginner_flagged
    for fid, _ in BEGINNER:
        assert fid in ids, fid


def caution_badge(f):
    if f["caution"] == "불가":
        return '<span class="kid-badge ban" title="초등학교 저학년 시청 불가">아이 시청 불가</span>'
    if f["caution"] == "주의":
        return '<span class="kid-badge warn" title="초등학교 저학년 동반 시청 주의">아이 시청 주의</span>'
    return ""


def film_html(f):
    links = f.get("links") or []
    storage = links or [f"korean-history:{f['id']}"]
    score, est, imdb, votes = score_of(f)
    tags = tags_of(f)
    basis_class = "basis loose" if f["kind"] in ("실화 바탕", "참고·픽션") else "basis"
    tag_html = "".join(f'<span class="tagpill">#{esc(TAG_LABEL[t])}</span>' for t in tags if t != "입문추천")
    shared = '<p class="shared-note">이 작품은 다른 목록(배우별·역사 영화·뮤지컬 영화)과 같은 시청 체크로 연결되어 있습니다.</p>' if links else ""
    runtime = f"{f['runtime']}분 · " if f.get("runtime") else ""
    beginner = '<span class="beginner-badge">입문 추천</span>' if "입문추천" in tags else ""
    search = " ".join([
        f["ko"], f["en"], str(f["year"]), f["era"], f["event"], f["plot"], f["figures"],
        f["grade"], f["kind"], " ".join(TAG_LABEL[t] for t in tags),
        "입문 추천" if "입문추천" in tags else "",
        "아이 시청 불가" if f["caution"] == "불가" else "",
        "아이 시청 주의" if f["caution"] == "주의" else "",
    ]).lower()
    return f"""
<article class="movie" id="film-{esc(f['id'])}" data-id="{esc(f['id'])}" data-era="{esc(f['era'])}" data-score="{score}" data-score-estimated="{'true' if est else 'false'}" data-imdb="{imdb}" data-imdb-votes="{votes}" data-keys="{esc(','.join(storage))}" data-tags="{esc(' '.join(tags))}" data-search="{esc(search)}">
  <input type="checkbox" aria-label="{esc(f['ko'])} 시청 여부" />
  <details>
    <summary>
      <h2 class="ko">{esc(f['ko'])} ({f['year']})</h2>
      <span class="en">{esc(f['en'])}</span>
      <div class="meta">
        <span class="year">{f['year']}</span>
        <span class="{basis_class}">{esc(f['kind'])}</span>
        <span class="genre">{esc(f['grade'])}</span>
        <span class="era">{esc(f['era'])}</span>
      </div>
      <span class="oneline">{esc(f['event'])}</span>
      <span class="plot">{esc(f['plot'])}</span>
      <span class="figures">주요 인물: {esc(f['figures'])}</span>
      <div class="tags">{beginner}{caution_badge(f)}{tag_html}</div>
    </summary>
    <div class="detail">
      <p class="factline"><b>시대·사건</b> {esc(f['era'])} · {esc(f['event'])}<br />
      <b>주요 실존 인물</b> {esc(f['figures'])}<br />
      <b>정보</b> {esc(runtime + f['grade'] + ' · ' + f['kind'])}</p>
      {shared}
      <div><h3>줄거리</h3><p>{esc(f['plot'])}</p></div>
      <div><h3>각색 포인트</h3><p>{esc(f['adapt'])}</p></div>
      <div><h3>연결 학습 주제</h3><p>{esc(f['learn'])}</p></div>
    </div>
  </details>
</article>"""


def json_ld():
    els = []
    for i, f in enumerate(FILMS, start=1):
        item = {"@type": "Movie", "name": f["ko"], "alternateName": f["en"], "datePublished": str(f["year"]),
                "description": f["plot"], "countryOfOrigin": "한국", "inLanguage": "ko"}
        if f.get("runtime"):
            item["duration"] = f"PT{int(f['runtime'])}M"
        els.append({"@type": "ListItem", "position": i, "item": item})
    return json.dumps({"@context": "https://schema.org", "@type": "ItemList", "name": "한국사 영화 체크리스트",
                       "description": "고대·삼국부터 현대사까지 한국 실사 장편 역사 영화 목록", "numberOfItems": len(FILMS),
                       "itemListOrder": "https://schema.org/ItemListOrderAscending", "itemListElement": els},
                      ensure_ascii=False, indent=2)


def tag_buttons():
    out = [f'<button type="button" class="actor-btn tag-btn active" data-tag="all"><span class="name">전체</span><span class="prog">{len(FILMS)}편</span></button>']
    for t in TAG_ORDER:
        c = sum(1 for f in FILMS if t in tags_of(f))
        label = TAG_LABEL[t]
        prefix = "" if t == "입문추천" else "#"
        out.append(f'<button type="button" class="actor-btn tag-btn" data-tag="{esc(t)}"><span class="name">{prefix}{esc(label)}</span><span class="prog">{c}편</span></button>')
    return "\n".join(out)


def beginner_html():
    items = []
    for i, (fid, text) in enumerate(BEGINNER, start=1):
        items.append(f'<li><a href="#film-{esc(fid)}">{esc(text)}</a></li>')
    return (
        '<section class="beginner-box" id="beginner" aria-label="입문 추천 10편">'
        "<h2>입문 추천 10편</h2>"
        "<p>시대 흐름대로 보기 좋은 순서입니다. 일부 항목은 같은 흐름을 잇는 다른 작품을 함께 적어 두었습니다.</p>"
        "<ol>" + "".join(items) + "</ol></section>"
    )


PAGE_STYLE = """<style>
.kid-badge, .beginner-badge { display: inline-block; margin: 0 4px 0 0; padding: 1px 8px; border-radius: 999px; font-size: 0.72rem; font-weight: 700; line-height: 1.45; }
.beginner-badge { color: #f6c96b; background: rgba(212,175,55,0.16); border: 1px solid rgba(230,170,70,0.55); }
.kid-badge.warn { color: #f0c27a; background: rgba(196,140,60,0.16); border: 1px solid rgba(196,140,60,0.5); }
.kid-badge.ban { color: #f0a0a0; background: rgba(196,92,92,0.16); border: 1px solid rgba(196,92,92,0.5); }
.movie .plot, .movie .figures { display: block; margin-top: 0.28rem; color: var(--text-muted); font-size: 0.84rem; line-height: 1.45; font-style: normal; }
.movie .figures { color: var(--text-dim); }
.beginner-box { margin: 0 0 1rem; padding: 0.9rem 1rem; border: 1px solid var(--gold-border); border-radius: var(--radius); background: var(--gold-soft); }
.beginner-box h2 { font-size: 1rem; color: var(--gold); margin-bottom: 0.35rem; }
.beginner-box p { color: var(--text-muted); font-size: 0.84rem; margin-bottom: 0.45rem; }
.beginner-box ol { margin: 0; padding-left: 1.2rem; }
.beginner-box li { margin: 0.28rem 0; font-size: 0.86rem; }
.beginner-box a { color: var(--text); text-decoration: none; }
.beginner-box a:hover { color: var(--gold); }
.era-head { margin: 1.05rem 0 0.45rem; font-size: 0.92rem; font-weight: 700; color: var(--gold); }
</style>
"""


def render():
    validate()
    n = len(FILMS)
    src = (ROOT / "italy.html").read_text(encoding="utf-8")
    head_start = src.index("<head>")
    body_start = src.index("<body>")
    head = src[head_start:body_start]
    head = re.sub(r'<script type="application/ld\+json">.*?</script>', '<script type="application/ld+json">\n' + json_ld().replace("\\", "\\\\") + "\n</script>", head, flags=re.S)
    desc = (f"고대·삼국부터 현대사까지 한국사 영화 {n}편을 시대순으로 모았습니다. 안시성, 천문, 한산, 남한산성, 사도, 말모이, 서울의 봄 같은 작품을 "
            "시대별로 보고, 제목을 누르면 사건·줄거리·실존 인물·각색 포인트가 열리며, 본 영화를 체크해 다른 목록과 함께 동기화할 수 있습니다.")
    head = re.sub(r'<meta name="description" content="[^"]*" />', f'<meta name="description" content="{esc(desc)}" />', head)
    head = head.replace(f"{SITE}/italy", f"{SITE}/korean-history")
    head = re.sub(r'<meta property="og:title" content="[^"]*" />', '<meta property="og:title" content="한국사 영화 체크리스트 · 영화봇" />', head)
    head = re.sub(r'<meta property="og:description" content="[^"]*" />', f'<meta property="og:description" content="한국사 영화 {n}편. 시청 체크는 다른 목록과 같은 기록으로 이어집니다." />', head)
    head = re.sub(r'<meta name="twitter:title" content="[^"]*" />', '<meta name="twitter:title" content="한국사 영화 체크리스트 · 영화봇" />', head)
    head = re.sub(r'<meta name="twitter:description" content="[^"]*" />', f'<meta name="twitter:description" content="고대·삼국부터 현대사까지 한국사 영화 {n}편을 모은 체크리스트." />', head)
    head = head.replace("<title>이탈리아 영화 체크리스트 · 영화봇</title>", "<title>한국사 영화 체크리스트 · 영화봇</title>")
    head = head.replace("</head>", PAGE_STYLE + "</head>")

    body = src[body_start:]
    body = body.replace('<p class="sidebar-title">이탈리아 영화</p>', '<p class="sidebar-title">한국사 영화</p>')
    body = re.sub(r'<p class="sub" id="sidebar-total">이탈리아 영화 \d+편</p>', f'<p class="sub" id="sidebar-total">한국사 영화 {n}편</p>', body)
    body = re.sub(r'(<nav class="actor-nav" id="tag-nav">\n).*?(\n    </nav>)', lambda m: m.group(1) + "      " + tag_buttons() + m.group(2), body, flags=re.S)
    body = body.replace('<a class="view-tab active" href="/italy" aria-current="page">이탈리아 영화</a>',
                        '<a class="view-tab" href="/italy">이탈리아 영화</a>\n      <a class="view-tab active" href="/korean-history" aria-current="page">한국사 영화</a>')
    body = re.sub(r'<header class="page-head">.*?</header>',
                  f'''<header class="page-head">
      <h1>한국사 영화</h1>
      <p class="intro">고대·삼국부터 현대사까지 한국 실사 장편 영화 {n}편입니다. 실존 역사 사건과 인물을 중심으로 시대순으로 모았고, 역사 배경을 살린 픽션은 참고·픽션으로 구분했습니다. 입문 추천 10편과 아이 시청 주의 표시를 함께 적었습니다. 기본은 평가가 높은 순이고, 원래 순서는 시대 흐름 순입니다. 검색창에 영화 제목이나 시대·사건 이름(예: 임진왜란, 5·18)을 넣으면 됩니다. 제목을 누르면 정보가 열리고, 체크는 시청 표시입니다.</p>
    </header>''', body, flags=re.S)
    body = re.sub(r'<strong id="progress-text">0/\d+ 봤어요</strong>', f'<strong id="progress-text">0/{n} 봤어요</strong>', body)
    body = body.replace('placeholder="영화 제목·지역 검색…"', 'placeholder="영화 제목·시대·사건 검색…"')
    body = body.replace('title="대표작을 앞에 둔 원래 순서"', 'title="시대 흐름 순"')
    body = body.replace('<div id="film-list" class="list">', beginner_html() + '\n    <div id="film-list" class="list">')
    s0 = body.index('<div id="film-list" class="list">') + len('<div id="film-list" class="list">')
    e = body.index('<p class="empty" id="empty">')
    films_html = "\n".join(film_html(f) for f in FILMS)
    body = body[:s0] + "\n" + films_html + "\n    </div>\n    " + body[e:]
    body = body.replace("이탈리아 영화 · 포스터 없이 텍스트만 정리했습니다", "한국사 영화 · 포스터 없이 텍스트만 정리했습니다")
    old_footer = '<a href="/whisky">위스키 영화</a> · <a href="/korean-history">한국사 영화</a> · <a href="/?list=history">역사 영화</a>'
    new_footer = '<a href="/whisky">위스키 영화</a> · <a href="/italy">이탈리아 영화</a> · <a href="/?list=history">역사 영화</a>'
    assert body.count(old_footer) == 1
    body = body.replace(old_footer, new_footer)
    body = body.replace('<script src="/true-stories.js"></script>', '<script src="/korean-history.js"></script>')
    page = "<!DOCTYPE html>\n<html lang=\"ko\">\n" + head + body
    leftover = page.replace('<a class="view-tab" href="/italy">이탈리아 영화</a>', "").replace('<a href="/italy">이탈리아 영화</a>', "")
    assert "이탈리아 영화 체크리스트" not in leftover, "italy leftover"
    assert page.count('article class="movie"') == 56
    (ROOT / "korean-history.html").write_text(page, encoding="utf-8")
    print(f"wrote korean-history.html films={n}")


if __name__ == "__main__":
    render()
