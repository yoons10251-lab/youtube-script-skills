"""Flag Korean AI-writing signs listed in references/signs-catalog.md.

Usage: python scan_signs.py [--script] FILE   (or pipe text via stdin)
--script: YouTube script mode. Skips C3, C6, C7, K1, R11, R15, R16 (see youtube-script SKILL.md).
[금지] lines are flagged on any match. [반복] items are flagged only when the count
goes over the allowed number. Exit code 1 if anything is flagged.
Hits are candidates; read each sentence and fix the substance.
"""
import re
import statistics
import sys
from collections import Counter, defaultdict

EMOJI = "\U0001F300-\U0001FAFF☀-➿⭐✅"

# 1부 금지: 한 번이라도 나오면 표시
BAN = [
    ("A1 의미 부풀리기", r"(중요성|의미)[을를]?\s?(보여|일깨|강조|부각)|(핵심적인|결정적인|중추적인|중요한|큰)\s?역할|상징(이다|한다|하는|합니다|적)|증거(다|이다|입니다)|방증|전환점|발판을 마련|새로운? 장을 열|(변화하는|급변하는)\s?(환경|지형|시장)|구심점|지울 수 없는|깊이 뿌리|큰 흐름|일부를 이룬|중요한 이유는|시사하는 바|주목할 만"),
    ("A2 논의를 이끌었다", r"논의를 (이끌|형성)|화두를 던|담론을 형성"),
    ("A3 언론 노출 나열", r"(여러|다수|각종)\s?(언론|매체)|매체가 주목|전문지에 실린|방송에도 나온"),
    ("A4 온라인 존재감", r"온라인 존재감|SNS 활동을 이어"),
    ("A5 해석 꼬리", r"(강조|반영|상징|기여|조성|보장|부각|아우르)(하며|며)|에 기여(한다|하며|하는|합니다)|(와|과) (맞닿아|궤를 같이)|공감을 얻"),
    ("A6 막연한 출처", r"업계(에서는|에 따르면| 보고서)|전문가들[은이]|관계자들[은이]|일각에서는|여러 (매체|보도|자료|연구)가"),
    ("A7 과제와 전망 공식", r"이러한 (과제|어려움|한계)에도|과제를 안고|과제와 전망|향후 전망|앞으로가 (더 )?기대"),
    ("B1 홍보성 과장어", r"혁신적|획기적|압도적|폭발적|전례 없는|놀라운|진정한|차원이 다른|남다른|의 정수|자랑(한다|하는|합니다)|활기찬|다채로운|에 자리 잡은|의 중심에 (있는|위치한)|명성 높은|시너지|극대화|패러다임|생태계|여정|레버리지"),
    ("B2 분석하는 척", r"깊이 (살펴|파고)|파고들|다면적|상호작용|견고한|정교한|변치 않는|귀중한"),
    ("B3 서술어 회피", r"역할을 (한다|합니다|하는|하며|해)|(로|으로) 자리(매김|잡았|한다|합니다)|[을를] 지닌다|[을를] 지닙니다|[을를] 지니고 있"),
    ("B4 정의형 도입", r"^.{0,20}(이)?란\s.{0,40}(말한다|뜻한다|의미한다|가리킨다|말합니다|뜻합니다)"),
    ("B5 맺음 공식", r"요약하(면|자면)|정리하(면|자면)|결론적으로|전반적으로|할 (때|시점)(입니다|이다)"),
    ("K1 자문자답", r"그렇다면 .{0,40}(까요|는가)\?|(비결|이유|답|정답|해답|방법)은 (무엇|뭘)일까(요)?\?"),
    ("K2 바로 ~입니다", r"(^|[.?!]\s)\s*(그 답은 )?바로 .{0,30}(입니다|이다|예요|이에요|죠)[.!]"),
    ("K3 과장된 단정", r"과언이 아|라고 해도 지나치지 않"),
    ("K4 당위 훈계", r"(하는|는) 것이 (중요|필요|바람직)(합니다|하다|해요)|명심해야|잊지 말아야 할"),
    ("K5 광고 빈말", r"특별한 (혜택|경험|순간)|새로운 경험|더 나은 (내일|미래|일상)|의 모든 것|단 하나의|고민 끝|한 번에 해결|[을를] 경험해 ?보세요|품격 있는|감성 가득"),
    ("K7 무생물 주어(주어 확인)", r"[가-힣]+[은는이가]\s.{0,40}?(보여\s?(준|줍|주는|주며|줬)|제공(한다|합니다|하는|하며|해|했)|가져(왔|온다|옵니다|다\s?(준|줍))|요구(한다|합니다|하고 있)|시사(한다|합니다|하는)|가능하게 (한다|합니다|해)|선사(한다|합니다|하는|해)|안겨\s?(준|줍|드)|불러일으(킨|킵|켰)|도와\s?(준|줍|드)|(시켜|해|여)\s?(준다|줍니다|드립니다))"),
    ("C1 대시", r"[—–]|\s-\s"),
    ("C2 굵은 글씨", r"\*\*[^*]+\*\*|__[^_]+__"),
    ("C3 항목명: 설명 목록", r"^\s*([-*•·]|\d+[.)])\s*[^:：\n]{1,25}[:：]\s"),
    ("C4 머리표 이모지", rf"^\s*([-*•·#]+\s*)?[{EMOJI}]"),
    ("C5 둥근 따옴표", "[“”‘’]"),
    ("C6 마크다운 잔해", r"^\s*#{1,6}\s|^\s*-{3,}\s*$|\[[^\]]+\]\(https?://"),
    ("C7 자리표시자", r"\[[^\]\n]{1,20}\]|OO|○○|XX|20\d\d-XX|example\.com"),
    ("D1 협업 말투", r"도움이 되(셨|었)(길|으면)|물론(이죠|입니다)|좋은 질문|정확하십니다|해 드릴까요|필요하(시면|신 게 있으면) .{0,10}말씀|궁금한 점이 있으시면 (언제든|편하게)|다음은 .{0,20}입니다|게시 전에"),
    ("D2 지식 시점", r"학습한 시점|최신 정보가? 아닐 수"),
    ("D3 유보 단서", r"정보[는가]? (제한적|부족)|널리 알려지지|공개된 자료(에서는|로는)|확인 가능한 정보|(로|으로) 봐야 (한다|합니다)|(로|으로) 받아들여야|그 자체로 .{0,15}(뜻하지|의미하지|입증하지)|혼동해서는|혼동하지 말"),
    ("D4 거절 문구", r"AI로서|언어 모델(이라|로서)"),
    ("E1 도구 잔해", r"contentReference|oaicite|oai_citation|turn\d+search\d+|attributableIndex|\[cite:|start_span|grok_card|【|†|attached_file|ppl-ai-file-upload|:::writing|utm_source="),
    ("F1 메시지 공식", r"보장하겠습니다|우려를 이해|기꺼이|존중하지만|했을 수 있습니다|분명히 말씀드리|의견을 환영|잘 지내(고 계)?시길|시간 내어|정책을 (지켜|준수)"),
    ("F3 작업 보고 공식", r"다듬었|향상했|풍부하게 했|간결하게 정리|개선했|유지했습니다|보존했|피했습니다|보장했|명확성|가독성|흐름을 살|출처를 보강"),
]

# 2부 반복 제한: (항목, 정규식, 허용 횟수, 범위). 범위 doc은 글 전체, para는 문단마다 센다.
LIMIT = [
    ("R1 부정 대구", r"아니라(?![면고])|라기보다", 1, "doc"),
    ("R2 문두 접속어", r"(?:^\s*|(?<=[.!?] ))(또한|게다가|아울러|나아가|더욱이|따라서|즉|이를 통해|이는)(?=[ ,])", 2, "doc"),
    ("R3 흔한 AI 어휘", r"다양한|효과적|활용|체계적|꾸준히|지속적|원활한|꼼꼼하게|실용적|믿을 수 있는|선보|부각|강조|향상|조성|최적의|탄탄한|조용히|보편적으로|우선순위", 2, "doc"),
    ("R4 갖추고 있다", r"[을를] 갖추고 있", 1, "doc"),
    ("R5 라고 할 수 있다", r"(라고|다고) 할 수 있(다|습니다|어요|죠)", 1, "doc"),
    ("R6 도움이 된다", r"도움이 (된다|됩니다|돼요|되는|될)|도움을 (준다|줍니다|드립니다)", 1, "doc"),
    ("R7 에도 불구하고", r"에도 불구하고", 1, "doc"),
    ("R8 통해", r"(을|를) 통(해|한)", 2, "para"),
    ("R9 막연한 연결", r"(와|과) 관련(해|하여|된)|(와|과) 연관(된|돼)|(와|과) 맞물려", 1, "doc"),
    ("R10 광고 재촉", r"지금 바로|놓치지 마세요|서두르세요", 1, "doc"),
    ("R11 호명과 권유", r"여러분|해 ?보세요", 2, "doc"),
    ("R12 외래어", r"인사이트|솔루션|임팩트|니즈|퀄리티|밸류|퍼포먼스|어프로치|포텐셜|모먼트", 2, "doc"),
    ("R13 메시지 상투어", r"하도록 하겠습니다|구체적인 (근거|예시|사례)", 1, "doc"),
    ("R14 본문 이모지", rf"[{EMOJI}]", 2, "doc"),
]

BAN_RX = [(name, re.compile(pat, re.M)) for name, pat in BAN]
LIMIT_RX = [(name, re.compile(pat, re.M), cap, scope) for name, pat, cap, scope in LIMIT]

# --script: 유튜브 대본 모드. youtube-script SKILL.md 'no-ai-writing-signs와 함께 쓰기' 표의 항목을 뺀다.
SCRIPT_SKIP = {"C3", "C6", "C7", "K1", "R11", "R15", "R16"}


def code(name):
    return name.split()[0]

# K6 연결어미 뒤 쉼표. 접속부사와 '-고'로 끝나는 흔한 명사는 뺀다.
CONN = ("고", "며", "지만", "는데", "은데", "인데", "면서", "니까", "어서", "아서", "해서", "여서")
NOT_CONN = {"그리고", "하지만", "그런데", "그러면서", "그러니까", "광고", "최고", "재고", "참고",
            "보고", "사고", "경고", "원고", "창고", "신고", "공고"}


def sentences(text):
    out = []
    for s in re.split(r"(?<=[.!?])\s+|\n+", text):
        s = s.strip()
        if len(s) > 4 and re.search(r"[.!?][\"')\]]*$", s):
            out.append(s)
    return out


def ending(s):
    words = re.sub(r"[^가-힣]+$", "", s).split()
    return words[-1][-3:] if words else None


def style(e):
    if e.endswith("세요"):  # ~하세요, ~주세요는 합쇼체 글에도 자연스럽게 섞인다
        return None
    if e.endswith(("니다", "니까")):
        return "합쇼체"
    if e.endswith(("요", "죠")):
        return "해요체"
    if e.endswith(("함", "임", "음", "됨")):
        return "명사형"
    if e.endswith("다"):
        return "해라체"
    return None


def rhythm(text):
    msgs = []
    sents = sentences(text)
    if len(sents) >= 6:
        lens = [len(s) for s in sents]
        cv = statistics.pstdev(lens) / statistics.mean(lens)
        if cv < 0.3:
            msgs.append(f"[반복 R15 문장 길이 균일] 문장 {len(sents)}개, 변동계수 {cv:.2f} (0.3 미만). 짧은 문장과 이어 붙인 긴 문장을 섞을 것")
        comma = sum("," in s for s in sents) / len(sents)
        if comma >= 0.7:
            msgs.append(f"[반복 R18 쉼표 과다] 문장 {comma:.0%}에 쉼표. 꼭 필요한 곳에만 찍을 것")
    if len(sents) >= 10 and not re.search(r"[?!()（）\"']", text):
        msgs.append("[반복 R16 구두점 단조] 마침표와 쉼표만 쓰임. 물음, 괄호 보충, 인용을 섞을 것")
    ends = [ending(s) for s in sents]
    run = 1
    for i in range(1, len(ends)):
        run = run + 1 if ends[i] and ends[i] == ends[i - 1] else 1
        if run == 4:
            msgs.append(f"[반복 R17 종결어미 연속] '~{ends[i]}' 4번 연속 | {sents[i][:60]}")
    styles = Counter(style(e) for e in ends if e and style(e))
    mixed = [k for k, v in styles.items() if v >= 2]
    if len(mixed) >= 2:
        msgs.append("[금지 B6 높임 등급 섞임] " + ", ".join(f"{k} {styles[k]}문장" for k in mixed) + ". 한 글에 한 등급만")
    return msgs


def main():
    sys.stdout.reconfigure(encoding="utf-8")
    args = sys.argv[1:]
    skip = SCRIPT_SKIP if "--script" in args else set()
    args = [a for a in args if a != "--script"]
    text = open(args[0], encoding="utf-8").read() if args else sys.stdin.read()
    lines = text.splitlines()
    hits = 0
    if skip:
        print("(대본 모드: " + " ".join(sorted(skip)) + " 제외)")

    for i, line in enumerate(lines, 1):
        for name, rx in BAN_RX:
            if code(name) in skip:
                continue
            for m in rx.finditer(line):
                hits += 1
                print(f"{i}: [금지 {name}] {m.group(0)!r}  | {line.strip()[:80]}")
        for m in re.finditer(r"([가-힣]+),", line):
            w = m.group(1)
            if w not in NOT_CONN and w.endswith(CONN):
                hits += 1
                print(f"{i}: [금지 K6 연결어미 뒤 쉼표] {m.group(0)!r}  | {line.strip()[:80]}")

    para, p = [], 0
    for line in lines:
        if not line.strip():
            p += 1
        para.append(p)
    for name, rx, cap, scope in LIMIT_RX:
        if code(name) in skip:
            continue
        groups = defaultdict(list)
        for i, line in enumerate(lines, 1):
            for m in rx.finditer(line):
                groups[para[i - 1] if scope == "para" else 0].append((i, m.group(0), line))
        for found in groups.values():
            if len(found) > cap:
                hits += 1
                where = "한 문단에" if scope == "para" else "글 전체에"
                print(f"[반복 {name}] {where} {len(found)}번 ({cap}번까지)")
                for i, s, line in found:
                    print(f"  {i}: {s!r}  | {line.strip()[:80]}")

    for msg in rhythm(text):
        if msg.split()[1] in skip:
            continue
        hits += 1
        print(msg)
    print(f"-- {hits} flag(s)")
    sys.exit(1 if hits else 0)


if __name__ == "__main__":
    main()
