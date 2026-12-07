# PhotoCraft 자동화 요점 (GitHub storytold/photocraft 문서 정리, 0.23.1)

원문: `docs/control-protocol.md`(150KB), `docs/mcp.md`, `book/src/automation/{cli,mcp,security-model}.md`
— `https://raw.githubusercontent.com/storytold/photocraft/main/<경로>`

## 세 가지 방식

| 방식 | 실행 | 창 | 파일 넣기 | 쓰임 |
|------|------|----|----------|------|
| **데스크톱 제어** (기본) | `photocraft.exe --control 7878 --control-token-file F --automation-read-root IN --automation-write-root OUT` | 보임 | `app.open`만. place ⛔ → 열고 `layer.copyToDocument` | 사용자가 보면서 같이 작업 |
| 헤드리스 서버 | `photocraft-cli serve [--port N]` (stdio면 인증 불필요) | 없음 | `doc.place {path}` ✅ (read root 기준) | 많은 장 일괄, 빠름 |
| CLI 한 번 | `photocraft-cli run IN --cmd ID --params JSON … --out OUT` | 없음 | 경로 제한 없음 | 단순 변환·필터 |

MCP(`photocraft-cli mcp --bridge 127.0.0.1:7878 --control-token-file F`)도 있으나 Claude Code 재시작이 필요해 이 프로젝트는 `pcraft.py`(소켓 직접)로 쓴다.

## 데스크톱 제어 채널

- 줄 단위 JSON: `{"id":1,"method":"…","params":{…}}` → `{"id":1,"ok":true,"result":…}`
- 첫 요청은 인증: `{"method":"auth","params":{"token":"…"}}` (문서 권장은 `auth.challenge` HMAC — 토큰을 안 보냄). 연결당 1번.
- 루프백 전용, 암호화 없음. 토큰 = 앱 전체 조작 권한 → 프로젝트 밖(`~/.config/photocraft/control.token`), 출력 금지.
- 주요 메서드: `engine.execute {command, params, wait?}` · `engine.commands {filter?}` · `app.open {path}` · `app.save {path, quality(0~12)?}` · `app.quit` · `ui.inspect` · `ui.screenshot {path}` · `ui.menu.invoke {id}` · `ui.click/key/type` · `jobs.list/cancel` · `prefs.set`
- **없는 것**: `batch`, `doc.*`, `session.list` (헤드리스 전용)
- 거부: `file.*` 경로 명령(open/save/placeEmbedded/export…), `image.mode.*`, 경로 파라미터를 가진 명령(`layer.exportAs`, displace mapPath, 프리셋 import)
- 파일 루트: 읽기·쓰기 폴더는 실행 시 지정, 자동화로 못 바꿈. `..`·루트 밖 경로 거부. 쓰기 루트는 1개.
- 한도: 요청 1MiB, 응답 8MiB, 연결 16개, 응답 대기 60초(긴 명령은 `wait:false` → `jobs.list`). 유휴 연결 30초 후 끊김.
- `filter.*`, 열기, place, 저장은 백그라운드 작업 — 기본은 끝날 때까지 기다림.
- 제어 없이 실행된 앱은 Preferences › AI Integrations(`integrations.allowAgentControl`)와 `agent-connection.json`(설정 폴더) 방식 — 이 프로젝트는 쓰지 않음.

## 헤드리스 `serve` 메서드 (참고)

`doc.open/new/place/replaceSmartObject/exportLayers/exportDataSets/importDataSets/save/inspect/render/select/close`, `session.list`, `batch {steps:[{command,params}], stopOnError}`(최대 256), `engine.execute`, `jobs.*`. 30분 미사용 시 종료.

## 명령 찾기

- 전체 1,009개: `references/commands_index.md` (그룹별, grep용) / `commands.json`
- `py -3 -X utf8 scripts/pcraft.py find <키워드>` → 전체 파라미터
- 앱 업데이트 후: `py -3 -X utf8 scripts/gen_index.py`
- 그룹 크기: layer 233 · filter 124 · type 99 · edit 79 · image 66 · file 60 · select 35 · path 27 · shape 10 …
