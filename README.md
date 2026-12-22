<h1 align="center">
  <img src="assets/tiger-comics.svg" alt="TigerComics" width="523">
</h1>

짧은 Python 대본을 4컷 만화, 세로 웹툰, 개념 설명 만화로 그립니다. 동물 친구 다섯과 일상·판타지 인물, 말풍선, 배경과 한글 글꼴이 들어 있습니다. 모델 다운로드나 API 키 없이 내 컴퓨터에서 그립니다.

<p align="center"><img src="assets/encore.webp" alt="도서관에서 헤드셋으로 음악을 듣던 톰이 연결이 끊긴 것을 알아차리고, 친구들이 한 곡만 더 들려 달라고 하는 네 컷 만화" width="480"></p>

## 첫 만화 그리기

[uv](https://docs.astral.sh/uv/getting-started/installation/)와 Git, `rsvg-convert`를 준비하세요.

- **Mac**에서는 `brew install librsvg`로 `rsvg-convert`를 설치하세요.
- **Ubuntu와 Debian**에서는 `sudo apt install librsvg2-bin`으로 설치하세요.

```bash
uv tool install git+https://github.com/MTGVim/tiger-comics
```

셸에서 명령을 찾지 못하면 `uv tool update-shell`을 실행한 뒤 터미널을 다시 여세요. 설치가 끝나면 `page.py`를 만듭니다.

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

`out`에 `hello.webp`, `hello.png`, 편집용 `hello.svg`가 생깁니다. 같은 이름으로 다시 그리면 이전 이미지를 바꿉니다.

**`render`는 대본을 그대로 실행합니다.** 직접 작성하고 검토한 파일에만 사용하세요.

## 업데이트

위 명령으로 설치하면 GitHub의 `main` 브랜치에서 최신 커밋을 가져옵니다. 새 커밋을 적용하려면 다음 명령을 실행하세요.

```bash
uv tool upgrade tiger-comics
```

CLI 버전 번호가 같아도 최신 커밋을 받을 수 있습니다.

## 만화

```bash
tiger-comics check page.py
tiger-comics render page.py -o out
```

- `check`는 대본을 실행하지 않고 사용한 연출과 글자 크기, 손 위치를 확인합니다.
- `render`는 글자가 작거나 대사가 그림에 가리면 해당 컷을 경고합니다.
- `cwebp`가 있으면 무손실 WebP도 저장하고, 없으면 PNG만 저장합니다. Node.js가 있으면 컷 테두리를 손그림처럼 그립니다.

연출 함수와 좌표는 [대본 작성](skills/tiger-comics/references/authoring.md)과 [컷 연출](skills/tiger-comics/references/direction.md)에 있습니다. 완성된 대본은 [예시 11편](skills/tiger-comics/examples)을 참고하세요.

## 캐릭터

```bash
tiger-comics studio -o studio.html
tiger-comics character --list
tiger-comics character tom --wear hood -o tom.svg
```

`studio`는 캐릭터 작업실을 HTML 파일 하나로 만듭니다. 브라우저로 열어 표정과 옷, 소품, 양손 위치를 바꾸고 새 인물의 머리와 얼굴도 골라 보세요. 마음에 드는 모습은 SVG로 저장하거나 화면에 나온 코드를 복사해 대본에 붙여 넣습니다. 인터넷 연결은 필요 없습니다.

`character`는 정면, 사선, 뒷모습을 SVG 한 장으로 저장합니다. 고를 수 있는 이름은 `--list`로 확인하세요. 두 명령은 기존 파일을 덮어쓰지 않으므로 새 경로를 지정하세요.

## 에이전트에게 맡기기

```bash
npx skills add MTGVim/tiger-comics
```

스킬에는 대본을 짜고 연출을 고르는 방법이 들어 있습니다. 설치한 뒤 “퀵정렬을 4컷 만화로 설명해 줘”처럼 요청하세요.

## 상태 확인과 자동화

```bash
tiger-comics --help
tiger-comics doctor
tiger-comics render page.py -o out --json
```

`doctor`는 변환 도구를 찾고 한글이 든 시험 컷을 그려 봅니다.

모든 하위 명령은 `--json`을 지원합니다. 표준 출력에 JSON 객체 하나를 쓰고 나머지 출력은 표준 오류로 보냅니다. `render`의 `files`에는 대표 이미지(WebP, 없으면 PNG)와 SVG, HTML의 절대 경로가, `warnings`에는 확인할 컷이 들어갑니다. 실패하면 `error.message`와 `error.hint`를 확인하세요. 종료 코드는 성공 0, 입력 오류 2, 변환 도구 오류 3, 대본 실행 오류 4, 사용자 중단 130입니다.

## 제거

`uv tool uninstall tiger-comics`는 CLI를 제거합니다. 그린 만화와 대본은 남습니다.

## 검증과 라이선스

Apple Silicon Mac에서 예시 11편과 모든 캐릭터, 작업실을 확인했습니다. Linux에서는 아직 실행해 보지 않았습니다.

자체 코드와 그림은 [MIT](LICENSE)입니다. 글꼴 Jua와 Comical-JS, Rough.js에는 [각각의 조건](THIRD_PARTY_NOTICES.txt)이 적용됩니다. 저장한 만화 SVG의 메타데이터에도 고지가 들어갑니다. 개발용 테스트는 `PYTHONPATH=src python3 -m unittest discover -s tests`로 실행할 수 있습니다.

[유지보수 지침](AGENTS.md)에서 변경할 코드와 검증 방법을 찾을 수 있습니다.
