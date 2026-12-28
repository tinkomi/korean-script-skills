# 한국어 영상 대본 스킬

Claude에게 한국어 유튜브 대본을 맡길 때 쓰는 스킬 두 개입니다. 읽는 글이 아니라 **말하는 글**이 나오도록 순서, 말투 규칙, 검사 도구를 담았습니다.

| 스킬 | 언제 쓰나 | 무엇이 나오나 |
|---|---|---|
| [korean-youtube-longform-script](korean-youtube-longform-script/SKILL.md) | 3~15분 유튜브 영상 | 읽는 대본, 카드별 화면 계획, 문장별 근거, 제목 5개와 썸네일 문구 |
| [korean-shortform-script](korean-shortform-script/SKILL.md) | 35~50초 쇼츠, 릴스, 틱톡 | 첫 문장 후보 3개, 컷 표, 음성용 글, 제목과 본문과 고정댓글 |

어떤 대본이 나오는지는 예시로 먼저 보실 수 있습니다: [롱폼 예시](korean-youtube-longform-script/references/example-script.md), [숏폼 예시](korean-shortform-script/references/example-script.md). 같은 소재(1+1 행사)를 길게도 짧게도 써 두었습니다.

## 이 스킬이 지키는 것

- **지어내지 않습니다.** 숫자는 원문을 확인하고 출처를 표로 남깁니다. 진행자의 경험담은 만들지 않고 빈칸으로 두고 묻습니다.
- **말하듯 씁니다.** 번역투, 발표문 말투, 같은 말끝이 이어지는 버릇을 걸러 냅니다.
- **분량을 셉니다.** 공백을 뺀 글자 수로 읽는 시간을 계산하고, 숫자와 질문이 얼마나 자주 나오는지도 봅니다.

## 설치

### Claude Code

```bash
git clone https://github.com/tinkomi/korean-script-skills.git
mkdir -p ~/.claude/skills
cp -r korean-script-skills/korean-youtube-longform-script ~/.claude/skills/
cp -r korean-script-skills/korean-shortform-script ~/.claude/skills/
```

한 프로젝트에서만 쓰려면 `~/.claude/skills/` 대신 그 프로젝트의 `.claude/skills/`에 넣습니다. 바로 보이지 않으면 `/reload-skills`를 입력합니다.

### claude.ai (웹, 앱)

1. 이 페이지의 **Code > Download ZIP**으로 받아 압축을 풉니다.
2. 스킬 폴더를 하나씩 따로 ZIP으로 압축합니다. ZIP을 열었을 때 `korean-shortform-script` 같은 폴더가 바로 보이면 됩니다.
3. claude.ai의 **Settings > Capabilities**에서 "Code execution and file creation"을 켭니다.
4. 왼쪽 메뉴의 **Plugins > Add > Upload plugin**에서 ZIP을 올립니다. 메뉴가 다르게 보이면 **Customize > Skills**에서 올립니다.

메뉴 이름은 바뀔 수 있으니 [공식 안내](https://support.claude.com/en/articles/12512180-use-skills-in-claude)를 함께 봐 주세요.

## 쓰는 법

평소처럼 부탁하면 됩니다.

```
전기요금 누진제가 뭔지 8분짜리 유튜브 대본으로 써 줘.
```

```
이 롱폼 대본에서 쇼츠 두 편 뽑아 줘. 음성은 TTS로 할 거야.
```

Claude Code에서는 이름으로 부를 수도 있습니다.

```
/korean-shortform-script 자취생 냉장고 정리, 40초, 인스타 릴스
```

### 내 채널 말투로 맞추기

[채널 프로필 양식](korean-youtube-longform-script/references/channel-profile-template.md)을 채워 작업 폴더에 `channel-profile.md`로 저장해 두면, 두 스킬 모두 그 말투와 금지 표현을 먼저 따릅니다. 내가 직접 말한 녹음을 글로 옮겨 넣는 것이 가장 효과가 큽니다.

### 검사 도구만 따로 쓰기

파이썬 3.8 이상이면 따로 설치할 것 없이 돌아갑니다.

```bash
python3 korean-youtube-longform-script/scripts/check_script.py 대본.md --minutes 10
python3 korean-shortform-script/scripts/check_script.py 대본.md --short --seconds 45
```

읽는 속도가 다르면 `--speed`로 바꿉니다. 롱폼은 1분에 읽는 글자 수(기본 370), 숏폼은 1초에 읽는 글자 수(기본 6)입니다.

## 알아 두실 점

- 사실 확인은 웹 검색이 켜져 있을 때 제대로 됩니다. 검색을 못 하면 숫자 자리를 `[확인: ]`으로 비워 둡니다.
- 출처 표가 있어도 올리기 전에 직접 한 번 열어 보세요. 책임은 영상을 올리는 사람에게 있습니다.
- 분량 기준은 실제 영상 몇 편에서 잰 값입니다. 말하는 속도는 사람마다 다르니 `--speed`로 맞춰 주세요.
- 조회수를 보장하지 않습니다.

## 라이선스

[MIT](LICENSE). 고쳐 쓰셔도 되고, 영상 수익에 쓰셔도 됩니다.
