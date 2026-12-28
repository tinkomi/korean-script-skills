#!/usr/bin/env python3
"""한국어 대본의 분량과 말버릇을 세어 준다. 파이썬 3.8 이상, 추가 설치 없음.

사용법
  python3 check_script.py 대본.md --minutes 10
  python3 check_script.py 대본.md --short --seconds 45

파일에 "읽는 대본"이라는 제목이 있으면 그 부분만 센다. 없으면 전체를 센다.
제목(#), 구분선, 인용(>), 표, [로고] 같은 대괄호 줄, (한숨) 같은 괄호는 빼고 센다.
"""
import argparse
import re
import statistics
import sys

LONG_CHARS_PER_MIN = 370   # 공백 제외, 문장부호 포함. 쉼을 잘라 낸 완성본에서 잰 값
SHORT_CHARS_PER_SEC = 6    # 공백과 문장부호 제외. 릴스 네 편을 재 보니 초당 5.2~6.7자였다

ENDINGS = ["거든요", "더라고요", "잖아요", "거예요", "이에요", "예요", "대요", "습니다", "니다", "네요", "죠", "까요", "세요"]
PHRASES = {
    "발표문 말투": ["살펴보겠습니다", "알아보겠습니다", "말씀드리겠습니다", "결론적으로", "에 대해 알아"],
    "글에서만 쓰는 말": ["에 있어서", "함에 따라", "로 인해", "을 통해", "를 통해", "또한 ", "이는 "],
    "과장": ["충격적", "이것만 하면", "무조건 사", "역대급", "놀라운 비밀"],
    "틀에 박힌 대구": ["단순한 ", "를 넘어", "을 넘어"],
}


def spoken_part(text):
    lines, out, level = text.splitlines(), [], None
    for line in lines:
        m = re.match(r"^(#+)\s*(.*)", line)
        if m:
            if level is None and "읽는 대본" in m.group(2):
                level = len(m.group(1))
                continue
            if level is not None and len(m.group(1)) <= level:
                break
        if level is not None:
            out.append(line)
    body = out if level is not None else lines
    keep = []
    for line in body:
        s = line.strip()
        if not s or s[0] in "#>|" or re.fullmatch(r"[-*_]{3,}", s) or re.fullmatch(r"\[[^\]]*\]", s):
            continue
        s = re.sub(r"\([^)]*\)", "", s)
        s = re.sub(r"^(?:[-*]|\d+\.)\s+", "", s)
        s = s.replace("**", "").strip()
        if s:
            keep.append(s)
    return keep


def sentences(lines):
    out = []
    for line in lines:
        out += [s.strip() for s in re.findall(r"[^.?!…]+(?:\.(?=\d)[^.?!…]+)*[.?!…]*", line) if re.search(r"[가-힣]", s)]
    return out


def ending(sentence):
    body = re.sub(r"[^가-힣]+$", "", sentence)
    return next((e for e in ENDINGS if body.endswith(e)), None)


def main():
    ap = argparse.ArgumentParser(description="한국어 대본 검사")
    ap.add_argument("file")
    ap.add_argument("--short", action="store_true", help="숏폼 기준으로 검사")
    ap.add_argument("--minutes", type=float, default=10, help="롱폼 목표 길이(분)")
    ap.add_argument("--seconds", type=float, default=45, help="숏폼 목표 길이(초)")
    ap.add_argument("--speed", type=float, help="진행자 속도. 롱폼은 분당, 숏폼은 초당 글자 수")
    a = ap.parse_args()
    if min(a.minutes, a.seconds, a.speed or 1) <= 0:
        sys.exit("길이와 속도는 0보다 커야 합니다.")
    try:
        text = open(a.file, encoding="utf-8-sig").read()
    except (OSError, UnicodeDecodeError) as e:
        sys.exit(f"파일을 읽지 못했습니다: {e}")
    lines = spoken_part(text)
    sents = sentences(lines)
    if not sents:
        sys.exit("읽는 대사를 찾지 못했습니다. '읽는 대본' 제목 아래에 대사가 있는지 확인하세요.")
    full = " ".join(lines)
    warn = []

    if a.short:
        chars = len(re.findall(r"[가-힣A-Za-z0-9]", full))
        speed = a.speed or SHORT_CHARS_PER_SEC
        now, goal = chars / speed, a.seconds
        print(f"글자 수(공백·문장부호 제외) {chars}자, 예상 {now:.0f}초 / 목표 {goal:.0f}초")
    else:
        chars = len(re.sub(r"\s", "", full))
        speed = a.speed or LONG_CHARS_PER_MIN
        now, goal = chars / speed, a.minutes
        print(f"글자 수(공백 제외) {chars}자, 예상 {now:.1f}분 / 목표 {goal:g}분")
    if abs(now - goal) > goal * 0.1:
        warn.append(f"목표보다 {'깁니다' if now > goal else '짧습니다'} ({(now - goal) / goal:+.0%})")

    lens = [len(re.sub(r"\s", "", s)) for s in sents]
    print(f"문장 {len(sents)}개, 문장 길이 가운데값 {statistics.median(lens):.0f}자")

    if a.short:
        first = len(re.findall(r"[가-힣A-Za-z0-9]", sents[0]))
        print(f"첫 문장 {first}자: {sents[0]}")
        if first > 35:
            warn.append("첫 문장이 한 호흡보다 깁니다")
        if re.search(r"안녕하세요|오늘은 .*(대해|소개)", sents[0]):
            warn.append("첫 문장이 인사나 소개로 시작합니다")
        digits = re.findall(r"\d[\d,.]*", full)
        if digits:
            warn.append("음성용이면 숫자를 소리 나는 대로 바꾸세요: " + ", ".join(digits[:8]))
        days = re.findall(r"오늘|어제|내일|이번 주|이번 달|지금 막", full)
        if days:
            warn.append("올리는 날짜에 맞는지 확인: " + ", ".join(sorted(set(days))))
        asks = {k: len(re.findall(p, full)) for k, p in
                {"공유": r"공유|보내|알려\s?주세요", "댓글": r"댓글|번호만|어느 쪽|몇 번", "저장": r"저장", "팔로우": r"팔로우|구독"}.items()}
        print("부탁하는 말: " + ", ".join(f"{k} {v}" for k, v in asks.items()))
        if not asks["공유"]:
            warn.append("보낼 사람을 떠올리게 하는 말이 없습니다")
        if not asks["댓글"] and "?" not in sents[-1] + (sents[-2] if len(sents) > 1 else ""):
            warn.append("마지막에 답하기 쉬운 질문이 없습니다")
        if sum(1 for v in asks.values() if v) == 4:
            warn.append("부탁이 네 가지나 됩니다. 하나를 빼 보세요")
    else:
        nums = len(re.findall(r"\d[\d,.]*", re.sub(r"\d\s*\+\s*\d", "", full)))  # "1+1"은 숫자로 세지 않는다
        qs = full.count("?")
        print(f"1분에 숫자 {nums / now:.1f}개(기준 5~7), 질문 {qs / now:.1f}개(기준 3~5)")
        if nums / now > 7.5:
            warn.append("숫자가 많습니다. 하나를 더 오래 풀어 주세요")
        if qs / now < 2:
            warn.append("질문이 적습니다")

    run = [sents[0]]
    for prev, cur in zip(sents, sents[1:] + [""]):
        if cur and ending(cur) and ending(cur) == ending(prev):
            run.append(cur)
            continue
        if len(run) >= 3 and ending(run[0]):
            warn.append(f"'~{ending(run[0])}' {len(run)}번 연속: {run[0][:24]} …")
        run = [cur]
    if not a.short:
        for i in range(len(lens) - 2):
            if max(lens[i:i + 3]) <= 9 and (i == 0 or lens[i - 1] > 9):
                warn.append(f"짧은 문장이 이어집니다: {' '.join(sents[i:i + 3])}")
    for s in sents:
        if re.search(r"(?:[가-힣A-Za-z0-9]{1,8}(?: [가-힣]{1,6})?, ){2,}[가-힣A-Za-z0-9 ]{1,12}(?:까지|등)", s):
            warn.append(f"명사를 늘어놓은 문장: {s[:40]}")
    for kind, words in PHRASES.items():
        hit = [w.strip() for w in words if w in full]
        if hit:
            warn.append(f"{kind}: {', '.join(hit)}")
    blanks = re.findall(r"\[(?:경험담|확인|예상)[^\]]*\]", text)
    if blanks:
        warn.append(f"채워야 할 칸 {len(blanks)}개")

    print()
    print("\n".join("- " + w for w in warn) if warn else "걸린 곳이 없습니다. 이제 소리 내어 읽어 보세요.")


if __name__ == "__main__":
    main()
