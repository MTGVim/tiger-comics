<h1 align="center"><img src="logo.svg" alt="" width="96"><br>tiger-comics</h1>

짧은 Python 대본을 4컷 만화, 세로 웹툰, 개념 설명 만화로 그립니다. 다섯 동물 친구와 일상·판타지 인물, 말풍선, 배경과 한글 글꼴이 들어 있습니다. 모델 다운로드나 API 키 없이 내 컴퓨터에서 실행합니다.

<p align="center"><img src="docs/encore.webp" alt="도서관에서 헤드셋으로 음악을 듣던 톰이 연결이 끊긴 것을 알아차리고, 친구들이 한 곡만 더 들려 달라고 하는 네 컷 만화" width="480"></p>

## 설치

[uv](https://docs.astral.sh/uv/getting-started/installation/)와 `rsvg-convert`가 필요합니다. `rsvg-convert`는 macOS에서 `brew install librsvg`, Ubuntu와 Debian에서 `sudo apt install librsvg2-bin`으로 설치합니다.

```bash
uv tool install git+https://github.com/MTGVim/tiger-comics
tiger-comics doctor
```

`cwebp`가 있으면 무손실 WebP로 저장하고, 없으면 PNG로 저장합니다. Node.js가 있으면 컷 테두리를 손그림처럼 그립니다.

에이전트에게 만화를 맡기려면 스킬도 설치하세요. 대본을 짜고 연출을 고르는 방법이 들어 있습니다.

```bash
npx skills add MTGVim/tiger-comics
```

## 첫 만화

`page.py`를 만듭니다.

```python
from comic import *

save("hello", "첫인사", [
    panel("park", actor("tobi", 300, 260, 1, "smile", "wave"),
          say("안녕!", 300, 64, (305, 166)))
])
```

```bash
tiger-comics render page.py -o out
```

`out`에 `hello.webp`, `hello.png`, 편집용 `hello.svg`가 생깁니다. 같은 이름으로 다시 그리면 이전 결과를 바꿉니다. `render`는 대본을 그대로 실행하므로 직접 작성하고 검토한 파일에만 사용하세요.

연출 함수와 좌표는 [대본 작성](skills/tiger-comics/references/authoring.md)과 [컷 연출](skills/tiger-comics/references/direction.md)에, 완성된 대본은 [예시 11편](skills/tiger-comics/examples)에 있습니다.

## 명령

| 명령 | 하는 일 |
| --- | --- |
| `tiger-comics doctor` | 변환 도구를 찾고 한글이 든 시험 컷을 그려 봅니다. |
| `tiger-comics check page.py` | 대본을 실행하지 않고 사용한 연출과 글자 크기, 손 위치를 확인합니다. |
| `tiger-comics render page.py -o out` | 대본을 실행해 만화를 저장합니다. 글자가 작거나 대사가 가리면 경고합니다. |
| `tiger-comics character tom --wear hood -o tom.svg` | 캐릭터의 정면, 사선, 뒷모습을 SVG 한 장으로 저장합니다. |
| `tiger-comics character --list` | 캐릭터와 표정, 자세, 옷, 소품 이름을 보여 줍니다. |

모든 명령은 `--json`을 지원합니다. 표준 출력에 JSON 객체 하나를 쓰고 나머지 출력은 표준 오류로 보냅니다. `render`의 `files`에는 이미지와 SVG의 절대 경로가, `warnings`에는 확인할 컷이 들어갑니다. 실패하면 `error.message`와 `error.hint`를 확인하세요.

종료 코드는 성공 0, 입력 오류 2, 변환 도구 오류 3, 대본 실행 오류 4, 사용자 중단 130입니다.

## 업데이트와 제거

```bash
uv tool upgrade tiger-comics
uv tool uninstall tiger-comics
```

## 라이선스

자체 코드와 그림은 [MIT](LICENSE)입니다. 글꼴 Jua와 Comical-JS, Rough.js에는 [각각의 조건](THIRD_PARTY_NOTICES.txt)이 적용됩니다. 저장한 만화 SVG의 메타데이터에도 고지가 들어갑니다.
