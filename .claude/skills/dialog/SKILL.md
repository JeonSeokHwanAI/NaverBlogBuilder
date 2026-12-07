---
name: dialog
description: (쓰지 않음, 2026-12-01) 대화창 기록은 프로젝트 스킬 chat-log(.claude/skills/chat-log) 를 쓴다. 옛 기록을 볼 때만 참고.
model: sonnet
allowed-tools:
  - Bash
  - Read
  - Write
  - AskUserQuestion
---

> **2026-12-01 사용자 지시: 이 스킬 대신 `chat-log` 를 쓴다 (2026-12-07 부터 프로젝트 `.claude/skills/chat-log/`).** 새 대화창 = `docs/30.output/대화창.md`. 아래는 옛 방식 설명(보관).

# 대화창 기록

## 저장 위치 (필수 준수)
- 대화창: `docs/30.output/34.dialog/대화창.md`
- 백업: `docs/30.output/34.dialog/대화창_{YYYYMMDD}.md`

## 무엇을 기록하나 (2026-11-29 사용자 지시)
- **기록한다**: 작업을 했거나, 제안·분석·조사·판단을 담은 답변. 사용자가 나중에 자세히 보기 위한 것이다.
- **기록하지 않는다**: 「열어봐」「글쓰자」「계속」「닫아」처럼 단순한 말에 탭만 열거나 짧게 답한 대화, 되묻기만 한 답변. (「계속」이라고 했어도 실제 작업을 했으면 그 답변은 기록한다)
- 질문은 **한두 문장으로 요약**, 답변은 **최종 답변 전문을 한 글자도 줄이지 않고** 그대로(표·목록 포함).

## 순서
1. 최종 답변을 스크래치에 `.md`로 먼저 쓴다. 질문 요약도 `.txt`로 쓴다.
2. `py -3.12 -X utf8 .claude/skills/dialog/scripts/dialog.py add --q-file <질문.txt> --a-file <답변.md>` → 맨 위에 다음 번호로 들어간다.
3. 사용자에게 **그 파일과 똑같은 답변**을 보낸다. 다르게 고쳤으면 대화창도 고친다.
4. 출력에 `RENEW_ASK`가 있으면 답변 끝에 **「대화창이 1,000줄을 넘었습니다. 갱신할까요?」** 를 묻는다. **승인을 받은 뒤에만** `dialog.py renew` — 그날 날짜로 백업하고 **가장 최근 대화 1개만** 남긴다. 번호는 이어진다.

- 열기: `py -3 .claude/skills/vscode-tab/scripts/open_page.py`는 HTML용이다. 대화창은 `code -r "docs/30.output/34.dialog/대화창.md"`로 VS Code에 연다.
- 비밀번호·키 같은 값은 기록하지 않는다.
