# 유튜브 원고 스킬

유튜브 원고를 쓰는 스킬과 그 원고에서 AI 티를 잡는 스킬을 모아 둔 저장소입니다. 점검 스킬은 블로그나 카톡 같은 다른 한국어 글에도 씁니다. SKILL.md 형식이라 Claude Code와 Codex에 같은 폴더를 그대로 넣으면 됩니다.

youtube-script는 유튜브 대본을 쓰는 스킬입니다. 말로 막 떠든 메모를 주면 그 말을 골라 순서대로 이어서 대본으로 만듭니다.

no-ai-writing-signs는 AI가 쓴 티가 나는 한국어 표현을 찾아 고치는 스킬입니다. 파이썬 스캐너가 같이 들어 있습니다.

## 설치

두 폴더를 같은 스킬 폴더에 넣어야 합니다. youtube-script 점검 단계에 no-ai-writing-signs 규칙과 스캐너가 들어 있기 때문입니다.

Claude Code는 `~/.claude/skills/`, Codex는 `~/.agents/skills/`에 넣습니다. 한 프로젝트에서만 쓰려면 프로젝트 안 `.claude/skills/`나 `.agents/skills/`에 넣으세요.

```
git clone https://github.com/yoons10251-lab/youtube-script-skills.git
```

Windows PowerShell

```powershell
# Claude Code
Copy-Item -Recurse youtube-script-skills\youtube-script, youtube-script-skills\no-ai-writing-signs $HOME\.claude\skills\

# Codex
New-Item -ItemType Directory -Force $HOME\.agents\skills
Copy-Item -Recurse youtube-script-skills\youtube-script, youtube-script-skills\no-ai-writing-signs $HOME\.agents\skills\
```

Mac, Linux

```bash
# Claude Code
cp -r youtube-script-skills/youtube-script youtube-script-skills/no-ai-writing-signs ~/.claude/skills/

# Codex
mkdir -p ~/.agents/skills
cp -r youtube-script-skills/youtube-script youtube-script-skills/no-ai-writing-signs ~/.agents/skills/
```

스킬 목록에 안 보이면 Claude Code나 Codex를 다시 여세요.

## youtube-script 쓰는 법

Claude Code에서는 `/youtube-script`, Codex에서는 `$youtube-script`를 치면 시작합니다. "유튜브 대본 써줘"라고만 해도 됩니다. 주제, 영상 길이, 보는 사람을 알려 주세요. 빠진 게 있으면 에이전트가 묻습니다.

메모를 많이 줄수록 내 말투에 가까운 대본이 나옵니다. 친구한테 설명하듯 5분쯤 막 적은 글이나 녹음 받아쓰기를 주세요. 문법은 틀려도 상관없습니다. 메모에 없는 경험은 지어내지 않고 `[내 경험]`으로 비워 둡니다.

내가 직접 말한 영상 자막을 2~3개 주면 말투를 먼저 분석해서 `style.md`에 저장해 두고 다음 대본부터 그 기준에 맞춥니다.

에이전트는 흐름과 첫 15초 훅 후보 5개를 먼저 보여 주고 멈춥니다. 그중에서 고르면 한 섹션씩 쓰고 다 쓴 대본은 `scripts/날짜_주제.md`로 저장합니다. 그 뒤에 "이 줄 어색해"라고 하면 그 줄만 다시 씁니다. 촬영하고 실제 자막을 주면 초안과 달라진 말투를 `style.md`에 더합니다.

## no-ai-writing-signs 쓰는 법

글을 쓰거나 고칠 때 에이전트가 알아서 적용합니다. 이미 써 둔 글을 검사하려면 "AI 티 빼줘"라고 하거나 `/no-ai-writing-signs`(Claude Code), `$no-ai-writing-signs`(Codex)로 부르면 됩니다.

기준은 `references/signs-catalog.md`에 있습니다. 위키백과 "Signs of AI writing" 문서에서 한국어에 맞는 항목을 가져오고 한국어 AI 글에 자주 보이는 문형을 더했습니다. "혁신적" 같은 과장어나 "이 제품은 ~을 제공합니다" 같은 무생물 주어는 한 번도 쓰면 안 되고 "A가 아니라 B" 같은 말은 정해진 횟수까지만 씁니다.

스캐너를 직접 돌릴 수도 있습니다. 파이썬 3.7 이상이면 따로 설치할 건 없습니다.

```
python no-ai-writing-signs/scripts/scan_signs.py 초안.txt
python no-ai-writing-signs/scripts/scan_signs.py --script 대본.md
```

유튜브 대본은 `--script`를 붙여서 돌리세요. 대본에서는 `[훅]` 같은 표시나 자문자답을 써도 되니 그런 항목을 빼고 검사합니다. 빼는 항목은 youtube-script/SKILL.md 표에 적어 두었습니다.

결과는 줄 번호와 함께 나옵니다. [금지]는 전부 고치고 [반복]은 허용 횟수 안으로 줄이면 됩니다. 걸린 줄이 다 틀린 건 아닙니다. "역 바로 앞"처럼 문제없는 말도 걸리니 읽어 보고 고치세요.
