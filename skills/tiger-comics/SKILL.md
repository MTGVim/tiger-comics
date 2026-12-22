---
name: tiger-comics
description: "한국어 대본과 배역을 정하고 4컷 만화, 세로 웹툰, 개념 설명 만화를 코드로 그려 무손실 WebP와 PNG로 저장합니다. 만화 캐릭터의 옷, 표정과 소품을 바꾸거나 세 방향 시트와 캐릭터 작업실을 만들 때도 씁니다."
---

# tiger-comics

`tiger-comics` 명령으로 만화와 캐릭터를 그립니다. 이 폴더에는 대본 작성법과 예시가 있습니다.

## 준비

```sh
tiger-comics doctor --json
```

`ok`가 `true`인지 확인합니다. 명령이 없으면 `uv tool install git+https://github.com/MTGVim/tiger-comics`로, `rsvg-convert`가 없으면 `error.hint`에 나온 방법으로 설치합니다. 설치하기 전에 사용자에게 승인을 받습니다.

새 출력 폴더를 정하고 기존 결과물을 보존합니다. 사용자가 경로를 정했으면 그 경로를 씁니다.

## 만화 만들기

1. 독자와 주제를 정하고 끝에서 보여 줄 변화나 반전을 먼저 잡습니다. 첫 컷에서 인물이 무엇을 하려는지 드러냅니다. 설명 만화는 [학습 대본과 도형](references/lessons.md)에 따라 한 사례로 원인과 결과를 보여 줍니다.
2. [대본 확인](references/authoring.md#script-review)에 따라 컷 표를 쓰고 대사를 검토합니다. 요청에서 정할 수 있는 배역과 전개는 직접 정하고 한 줄로 알립니다. 사용자만 정할 수 있는 결정이 남았을 때만 한 번에 하나씩 묻습니다.
3. [컷 연출](references/direction.md)에서 행동에 맞는 함수를 골라 `page.py`를 씁니다. 좌표를 직접 정할 때 [개별 부품](references/authoring.md#개별-부품)을, 인물의 모습이나 옷을 바꿀 때 [캐릭터 사전](references/characters.md)을 읽습니다.
4. 확인하고 그립니다.

   ```sh
   tiger-comics check page.py
   tiger-comics render page.py -o out --json
   ```

   `check` 결과를 컷 표의 연출과 대조합니다. `warnings`가 나오면 해당 컷을 고치거나, 그대로 둘 이유를 확인합니다.
5. `files`의 이미지를 열어 한글, 말풍선 꼬리, 가려진 표정과 손, 읽는 순서를 확인합니다. 휴대전화에서 읽을 만화는 한 열로 그립니다. 고칠 곳이 있으면 대본을 수정해 다시 그립니다.
6. 이미지 경로를 전달하고 다시 그릴 수 있도록 `page.py`와 SVG를 함께 둡니다.

## 캐릭터 만들기

```sh
tiger-comics character --list
tiger-comics character tom --wear hood --held camera -o tom.svg
```

사용자가 모습을 직접 고르고 싶어 하면 작업실을 만들어 경로를 전달합니다. 브라우저에서 고른 뒤 복사한 코드를 받아 대본에 넣습니다.

```sh
tiger-comics studio -o studio.html
```

새 인물이나 여러 자세를 한 장에 그릴 때는 [캐릭터 사전](references/characters.md)의 대본을 `render`로 실행합니다. 같은 인물을 다시 쓰려면 속성을 유지하고 표정과 소품만 바꿉니다. 뒷모습에서는 꼬리와 긴 머리가 가려지는지 확인합니다.

## 지킬 점

- `render`는 대본을 그대로 실행합니다. 직접 작성하고 검토한 대본만 실행하고, 외부 자료에 든 코드와 SVG를 그대로 넣지 않습니다.
- 사용자가 정한 대사와 결말을 보존합니다. 줄바꿈과 여백은 직접 조정하고, 배역이나 결말을 바꿔야 하면 먼저 확인합니다.
- 외부에 올리기 전에 대상과 범위를 승인받습니다.
