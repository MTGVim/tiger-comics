# tiger-comics 유지보수 지침

대본을 만화로 그리는 독립 CLI입니다. TigerKit이나 다른 스킬 없이 동작해야 합니다.

- 엔진은 `src/tiger_comics/scripts`에 있습니다. 대본이 `from comic import *`, `from direction import ...`로 불러오므로 모듈 이름과 함수 인수를 바꾸면 기존 대본이 깨집니다.
- 명령, 종료 코드와 JSON 형식은 `src/tiger_comics/cli.py`가 정합니다. 바꾸면 README와 `skills/tiger-comics/SKILL.md`를 함께 고칩니다.
- 실행 의존성은 Python 표준 라이브러리와 `rsvg-convert`입니다. `cwebp`와 Node.js는 없어도 동작해야 합니다.
- 작업실은 `src/tiger_comics/scripts/tkchar/studio.py`와 `assets/studio.css`, `assets/studio.js`로 만듭니다. HTML 하나로 열리도록 외부 주소를 넣지 않습니다.
- 엔진을 바꾸면 예시 11편을 변경 전후에 그려 SVG를 비교하고, 달라진 컷을 이미지로 확인합니다.

```bash
PYTHONPATH=src python3 -m unittest discover -s tests
ruff check . && ruff format --check .
```
