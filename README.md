# 영화봇 · 배우·감독별 영화 체크리스트

배우별 장편 출연작 · 감독별 장편 연출작 시청 체크 (모바일 우선 · 기기 간 서버 동기화)

**배우 27명** (1169편) · **감독 3명** (63편) · **테마 8** (역사 영화 62편 · 나라별 웃음과 감동 227편 · 예술가 영화 32편 · 체스 영화 17편 · 카드 게임 영화 18편 · 바이킹 영화 38편 · 삼국지 영화 10편 · 뮤지컬 영화 28편) · 총 **1664편**

| 배우 | EN | 편수 |
|---|---|---:|
| 덴젤 워싱턴 | Denzel Washington | 52 |
| 맷 데이먼 | Matt Damon | 48 |
| 다니엘 크레이그 | Daniel Craig | 34 |
| 톰 크루즈 | Tom Cruise | 45 |
| 러셀 크로우 | Russell Crowe | 58 |
| 레오나르도 디카프리오 | Leonardo DiCaprio | 28 |
| 매튜 맥커너히 | Matthew McConaughey | 41 |
| 톰 하디 | Tom Hardy | 28 |
| 제라드 버틀러 | Gerard Butler | 37 |
| 샤를리즈 테론 | Charlize Theron | 43 |
| 레아 세이두 | Léa Seydoux | 29 |
| 앤 해서웨이 | Anne Hathaway | 33 |
| 마고 로비 | Margot Robbie | 22 |
| 키아누 리브스 | Keanu Reeves | 56 |
| 휴 잭맨 | Hugh Jackman | 33 |
| 드웨인 존슨 | Dwayne Johnson | 41 |
| 리암 니슨 | Liam Neeson | 90 |
| 채드윅 보즈먼 | Chadwick Boseman | 15 |
| 모건 프리먼 | Morgan Freeman | 86 |
| 제이슨 스타뎀 | Jason Statham | 48 |
| 헨리 카빌 | Henry Cavill | 22 |
| 라이언 레이놀즈 | Ryan Reynolds | 51 |
| 크리스찬 베일 | Christian Bale | 48 |
| 레베카 퍼거슨 | Rebecca Ferguson | 24 |
| 윌 스미스 | Will Smith | 33 |
| 포레스트 휘태커 | Forest Whitaker | 80 |
| 밀라 요보비치 | Milla Jovovich | 44 |

| 감독 | EN | 편수 |
|---|---|---:|
| 리들리 스콧 | Ridley Scott | 30 |
| 올리버 스톤 | Oliver Stone | 20 |
| 크리스토퍼 놀란 | Christopher Nolan | 13 |

| 테마 | EN | 편수 |
|---|---|---:|
| 역사 영화 | Ancient & Medieval | 50 |
| 예술가 영화 | Films about European Artists | 32 |
| 체스 영화 | Chess Films | 17 |
| 카드 게임 영화 | Card Game Films | 18 |
| 바이킹 영화 | Viking Films & Series | 38 |
| 삼국지 영화 | Three Kingdoms Films & Dramas | 10 |
| 뮤지컬 영화 | Musical Films | 28 |
| 한국사 영화 | Korean History Films | 56 |

- 감독 목록은 `movies-data.js`의 `directors` 배열(배우와 같은 `{id, nameKo, nameEn, movies}` 구조)에 있고, 사이드바·전체 현황에 '감독' 섹션으로 표시됩니다
- 테마 목록은 `movies-data.js`의 `themes` 배열(같은 구조)에 있고, 사이드바·전체 현황에 '테마' 섹션으로 표시됩니다. 역사 영화(`history`)는 나두연표 영화 목록을 이야기가 놓인 시대 순으로 담습니다. 나라별 웃음과 감동(`laughs`)은 유럽·미국 코미디·따뜻한 유머 영화를 나라별(`country`, 상단 나라 필터)로 담고, 각 작품에 한 줄 줄거리(`plot`)·웃음:감동 비율(`ratio`)·아이와 함께 볼 수 있는지(`kids`, 관람등급 기준)를 표시합니다. 넷플릭스(KR) 표시는 확인된 작품만 붙입니다. 예술가 영화(`arts`)는 나두예술(/films)의 유럽 음악가·화가 영화 32편을 같은 한국어·원제로 담고, 각 작품에 관련 예술가(`artist`)·감독·나두예술 예술가 글 링크(`sourceUrl`)를 표시합니다. 체스 영화(`chess`)·카드 게임 영화(`cards`)는 게임별(`game`, 상단 게임 필터)로 담고, 각 작품에 한 줄 줄거리(`plot`)·게임 종류·아이와 함께 볼 수 있는지(`kids`)를 표시하며, 시리즈·다큐는 따로 표시합니다. 바둑 영화는 체스 목록의 '바둑'(보드게임)으로 분류합니다. 바이킹 영화(`viking`)는 viking-stories /films의 영화·시리즈·다큐·애니 38편을 같은 제목·연도·넷플릭스 확인 표시로 담고 각 작품을 viking-stories /films#<id>로 잇습니다. 역사 영화와 겹치는 12편도 들어 있으며, 목록 간 참조가 없어 체크 키는 `viking:<id>`입니다. 삼국지 영화(`samguk`)는 나두삼국지 /films의 영화·드라마 10편을 연도 순으로 담고 각 작품을 /films#<id>로 잇습니다. 체크 키는 `samguk:<id>`입니다. 뮤지컬 영화(`musical`)는 나두뮤지컬(nadoo-musical)의 작품과 이어지는 뮤지컬 영화·원작 영화 28편을 연도 순으로 담고 각 작품을 /musicals/<slug>로 잇습니다. 체크 키는 `musical:<id>`입니다
- 체크 키는 배우와 같은 `<목록id>:<영화id>` 형식(예: `ridley:alien`, `history:300-2006`)이라 진행률·동기화·저장된 체크와 그대로 호환됩니다

## 사용
- `index.html` 을 브라우저에서 열거나 Vercel 배포 URL로 접속
- 목록 보기는 로그인 없이 누구나 가능 · 체크는 기본적으로 이 기기 `localStorage`에 저장
- **비번으로 저장**: 기기마다 비밀번호를 한 번 입력하면(약 400일 유지되는 httpOnly 쿠키) 체크가 서버(Upstash Redis)의 **목록 하나**에 저장되고 모든 기기가 같은 목록을 봄
  - 기기 첫 로그인 때 그 기기의 체크(`movie-checklist-items-v2`의 v:1 + 구버전 `movie-checklist-v1`)와 예전 동기화 코드(`movie-checklist-sync-code`)의 체크를 **합집합으로만** 서버에 합침(아무것도 지우지 않음) → `movie-checklist-imported-v1` = `1`, 원래 로컬 값은 `movie-checklist-pre-shared-backup-v1`에 보관
  - 이후 병합 규칙: 영화별 마지막 변경 우선(체크·해제 모두 전파)
- 로직: `sync-client.js` (두 페이지 공용), 서버: `api/login.js` · `api/logout.js` · `api/shared.js` · `api/_lib/store.js`

## API
- `POST /api/login {password}` → 맞으면 `mc_session` 쿠키(HttpOnly·Secure·SameSite=Lax·400일), 틀리면 401 · IP당 15분에 10회 실패 시 429
- `POST /api/logout` → 쿠키 삭제
- `GET /api/shared` (로그인 필요, 아니면 401) → `{ items, updatedAt, checked, now }`
- `POST /api/shared {items}` → 마지막 변경 우선 병합 · `{mode:"import", items, legacyCode}` → 합집합만(첫 로그인)
- Redis 키
  - `movie-checklist:shared:v1` — 공유 목록 `{ items: {"<목록id>:<영화id>": {v:0|1, t:ms}}, updatedAt }`
  - `movie-checklist:shared:v1:history` — 매 쓰기 전 이전 값(최근 50개, LPUSH/LTRIM)
  - `movie-checklist:sync:<CODE>` — 예전 동기화 코드별 기록(백업으로 그대로 보존, 읽기만 함). 예전 페이지용 `GET/POST /api/sync`도 그대로 동작
  - `movie-checklist:loginfail:<ip>` — 로그인 실패 횟수(15분 만료)
- 환경 변수: `KV_REST_API_URL`, `KV_REST_API_TOKEN` (Upstash), `MOVIE_CHECKLIST_PASSWORD_HASH` (Sensitive, `scrypt$N$r$p$salt$hash`), `MOVIE_CHECKLIST_SESSION_SECRET` (Sensitive, 바꾸면 모든 기기 로그아웃)

## 규칙
- 배우: 장편 출연(극장·주요 스트리밍) · 감독: 장편 연출작
- 제작만 / 미개봉 / TV 시리즈 / 다큐 나레이션 / 사소한 카메오 / (감독) 단편·옴니버스 단편 제외
- 역사 영화 테마는 그 기준과 별도로, 나두연표 `films.json`의 영화·시리즈·다큐를 모두 수록한다. 순서는 개봉년이 아니라 이야기가 놓인 시대(오래된 것부터)이고, 시대 태그는 그리스·로마·이집트·페르시아·성경·한반도·중세다. `netflixKr`가 true인 작품만 'N 넷플릭스' 배지를 단다
- 출처: Wikipedia filmography · 역사 영화는 [나두연표 영화 목록](https://nadoo-timeline.vercel.app/movies) · 한국 제목은 통용 표기(씨네21 등)

## 불확실 제목
- Léa Seydoux: The Beautiful Person / Belle Épine — 한국 개봉명 불확실
- Gerard Butler: Butterfly on a Wheel — 한국명 '샤터드'로도 표기
- Russell Crowe: Prisoners of the Sun — 일명 Blood Oath
- Russell Crowe: The Weight — 한국 개봉명 미확인 (더 웨이트)
- Russell Crowe: Gladiator II — 아카이브 영상만 사용되어 출연작에서 제외 (신규 촬영 없음)
- Matt Damon: Glory Daze 등 초기 소작 일부 제외
- Keanu Reeves: Generation Um... / Exposed 등 일부 저예산작 제외 또는 제한 포함
- Hugh Jackman: Erskineville Kings — 한국 개봉명 불확실
- Dwayne Johnson: Fast X 등 카메오·목소리 카메오, 다큐, 단편, DTV(Empire State), 미개봉작(Jumanji: Open World) 제외
- Liam Neeson: Pilgrim's Progress·Christiana(70년대 종교 소품), 포뇨 영어 더빙, 카메오, 내레이션, 미개봉작(The Mongoose 2026.10.30 · 4 Kids Walk Into a Bank) 제외 · Lamb/The Innocent/Wildcat 한국 개봉명 불확실
- Chadwick Boseman: 단편, 블랙 팬서: 와칸다 포에버(아카이브 영상만 사용) 제외 · The Kill Hole 한국 개봉명 불확실 (킬 홀)
- Morgan Freeman: 1964~68 무크레딧 단역·70년대 소품(Who Says I Can't Ride a Rainbow!, Blade), TV, 다큐·내레이션, 무크레딧(Brian Banks), 본인 카메오(커밍 2 아메리카), 제작만, DTV(Guilty by Association), 미개봉작(Rode to Ruin 2027) 제외 · Harry & Son/That Was Then... This Is Now/Levity/The Minute You Wake Up Dead/My Dead Friend Zoe 한국 개봉명 불확실 · Gone Baby Gone은 국내 DVD 제목(가라, 아이야, 가라) 기준
- Ridley Scott (감독): 단편(Boy and Bicycle 등)·옴니버스 보이지 않는 아이들의 단편·제작만·TV·미개봉작(Treasure Island 2027) 제외 · 블랙 호크 다운은 2001년(미국 첫 개봉) 기준, Wikipedia 표에는 2002년
- Oliver Stone (감독): 장편 극영화만 수록 · 단편(Last Year in Viet Nam, Mad Man of Martinique), 다큐(코만단테·사우스 오브 더 보더·JFK 리비지티드·뉴클리어 나우·룰라 등), TV(언톨드 히스토리·푸틴 인터뷰), 각본·제작만(미드나잇 익스프레스·스카페이스·에비타·행운의 반전 등), 미개봉작(White Lies) 제외 · 강탈(Seizure)은 씨네21 제목, 일명 지옥의 여왕 · 핸드(The Hand)는 씨네21 제목, 일명 손 · 더 프레지던트(W.)는 국내 개봉명, 일명 더블유 · 연도는 미국 첫 개봉 기준
- Christopher Nolan (감독): 장편 극영화만 수록 · 단편(두들버그, 퀘이), 제작만(맨 오브 스틸 등) 제외 · 미행(Following)은 한국 통용 제목 · 인썸니아는 씨네21 개봉명 · 오디세이는 2026.7.17 개봉 · 연도는 미국 첫 개봉 기준
- Henry Cavill: TV 시리즈(튜더스·위쳐·린리 미스터리·미드서머 머더), TV 영화(굿바이 미스터 칩스), DTV(헬레이저: 헬월드, 레드 라이딩 후드 2006 DVD 개봉), 카메오(블랙 아담 미크레딧·플래시 CGI·데드풀과 울버린), 미개봉(볼트론·하이랜더), 라구나/Vendetta(2001, 위키백과 영화 필모그래피 표에 없음) 제외 · I Capture the Castle은 한국 비디오 제목 성 안에 갇힌 사랑(씨네21 인물 페이지는 아이 캡쳐 더 캐슬) · The Ministry of Ungentlemanly Warfare 한국 개봉명은 언젠틀 오퍼레이션
- Ryan Reynolds: TV 시리즈·TV 영화, 단편(No Good Deed·Deadpool and Korg React), 다큐·내레이션(더 웨일·Great Bear Rainforest), 제작만(샷건 웨딩 등), 무크레딧·카메오(해롤드와 쿠마·테드·밀리언 웨이즈·불릿 트레인·고스티드), 목소리 카메오(분노의 질주: 홉스 & 쇼), 미개봉(어벤져스: 둠스데이·애니멀 프렌즈·엘로이즈) 제외 · Ordinary Magic/Coming Soon/Boltneck/Finder's Fee/Buying the Cow 한국 개봉명 불확실(오더너리 매직·커밍 순·빅 몬스터 온 캠퍼스·파인더스 피·화려한 싱글) · Spirited는 스피리티드, 위키 표기 크리스마스 스피릿 · Chaos Theory 연도는 미국 개봉 2008
- Christian Bale: TV 영화·시리즈, 영어 더빙(하울의 움직이는 성·그대들은 어떻게 살 것인가), 비디오 게임, 미개봉(매든) 제외 · Prince of Jutland는 프린스 오브 주틀랜드, 원제 Royal Deceit · Mio in the Land of Faraway 한국 개봉명 미오 민 미오 · Newsies 한국 표기 뉴스보이 · Swing Kids(1993)는 스윙 재즈(2018년 한국 영화 스윙 키즈와 구분) · Hostiles 한국 개봉명 몬태나 · The Bride! 한국 개봉명 브라이드!
- Rebecca Ferguson: TV 시리즈·미니시리즈(화이트 퀸·사일로·레드 텐트 등), 단편(레나르트·펄스·이리저스티블·리틀 매치 걸), 내레이션, 미개봉(듄: 파트 3·허니문/퓨너럴) 제외 · A One-Way Trip to Antibes·Us(Vi)·Despite the Falling Snow·Cold Night·The Magic Faraway Tree 한국 개봉명 불확실 · Mercy 한국 제목은 노 머시: 90분 · 미션 임파서블: 파이널 레코닝에는 출연하지 않음
- Will Smith: TV(프레시 프린스 등), 다큐·본인 출연, 제작만(카라테 키드·애니 등), 카메오(웰컴 투 할리우드·저지 걸·앵커맨 2·윈터스 테일·학생의 해 2), 미개봉(슈퍼맥스) 제외 · 배드 보이즈 시리즈 한국 개봉명은 배드 보이즈
- Forest Whitaker: TV·단편, 무크레딧(미스터 홀랜드 오퍼스), 본인 카메오, 내레이션만(도프), 영어 더빙, DTV(허리케인 시즌·익스페리먼트·캐치 .44·폰), 제작만, 미개봉(업 어게인스트 잇) 제외 · 감독작은 사랑을 기다리며·사랑이 다시 올 때·대통령의 딸 · 일부 초기·저예산작 한국 개봉명 불확실
- Milla Jovovich: TV 영화·시리즈(카트만두로 가는 밤기차 등), 단편(고어 비달의 칼리귤라 예고편), 다큐·본인 출연(팔레르모 슈팅 무크레딧·쇼비즈 키즈 등), 미개봉작(Midnight) 제외 · 영어 더빙 애니메이션 목소리(정글북: 마법 원정대) 포함
