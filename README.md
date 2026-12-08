# 개발팀 스튜디오 · development-studio

제품 기획, 디자인, 개발, 최적화, QA, 출시 판단을 한 흐름으로 묶는 공용 Agent Skill입니다. 작업을 나눌 수 있고 실행 환경이 지원할 때만 팀을 병렬로 운영합니다. 지원하지 않으면 순차 진행하고 독립 검증 여부를 구분합니다. 특정 모델·서비스·API 키가 필수는 아닙니다.

## 설치

이 저장소를 내려받고 `skills/development-studio/` 폴더 **전체**를 아래 위치로 복사해요. 스킬 본문과 참고 문서를 함께 복사해야 합니다.

```bash
git clone --depth 1 https://github.com/devunis/development-studio.git
```

둘 다 쓰려면 같은 폴더를 각 도구의 스킬 위치에 복사해요.

| 도구 | 프로젝트에 복사할 위치 | 모든 프로젝트에서 쓰는 위치 | 명시 호출 |
|---|---|---|---|
| [Codex](https://learn.chatgpt.com/docs/build-skills) | `.agents/skills/development-studio/` | `~/.agents/skills/development-studio/` | `$development-studio` |
| [Claude Code](https://code.claude.com/docs/en/skills) | `.claude/skills/development-studio/` | `~/.claude/skills/development-studio/` | `/development-studio` |

윈도우의 `~`는 사용자 홈 폴더예요. 같은 이름의 폴더가 이미 있으면 기존 파일을 무심코 덮어쓰지 말고 먼저 확인해요. 설치한 도구에서 새 프로젝트 세션을 열어 호출하면 됩니다. 저장소를 내려받는 것만으로는 프로젝트 설정이나 스킬이 바뀌지 않습니다.

## 바로 써보기

Codex:

```text
$development-studio 이 게임의 첫 5분을 상용 출시 수준으로 다듬어줘. 기존 세이브를 유지하고, 모바일에서 시작·첫 목표·복귀까지 확인해줘. 배포는 하지 마.
```

Claude Code:

```text
/development-studio 게임을 켜고 첫 던전을 고르기까지 개선해줘. 디자인, 개발, 성능, QA 결과를 남기고 검증한 범위를 구분해줘.
```

## 확인 도구

[출시 체크 문서](skills/development-studio/references/release-and-qa.md)에 출시 기록의 형식과 검사 예시가 있습니다. 검사기는 기록의 빠진 항목이나 실패만 찾고, 운영 서버에 접속하거나 배포하지 않습니다.

사용자 실행 환경에서 다른 에이전트나 모델이 지원되지 않아도 스킬은 순차 모드로 동작하도록 작성되어 있습니다.

## v1 검증 범위

- 공용 Agent Skills 형식 검사 및 Codex의 실제 프로젝트 스킬 로딩 성공.
- 출시 기록 검사기 자동 테스트 7개 통과. 기록이 비거나 테스트가 실패하면 통과로 표시하지 않습니다.
- Claude Code 설치 경로와 호출 방식은 공식 문서를 확인했습니다. 실제 Claude Code 세션에서의 호출은 아직 검증하지 않았습니다.

검사기 테스트는 저장소 루트에서 추가 의존성 없이 실행할 수 있어요.

```bash
python3 -m unittest discover -s qa -v
```
