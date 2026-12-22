import argparse
from contextlib import redirect_stdout
from importlib.metadata import PackageNotFoundError, version
import json
import os
from pathlib import Path
import runpy
import shutil
import sys
import traceback
import warnings

# 대본은 `from comic import *`처럼 엔진 모듈을 바로 불러온다.
sys.path.insert(0, str(Path(__file__).resolve().parent / "scripts"))
import comic
import comic_usage
import diagrams  # noqa: F401  대본 폴더에 같은 이름의 파일이 있어도 엔진을 쓰도록 먼저 불러온다.
import direction  # noqa: F401
from tkchar.drawing import COATS, MOODS, OPTIONS, POSES, PROPS, VIEWS, WEAR, actor, sheet

HTML_MODULES = {"collection", "gallery"}
INSTALL = (
    "macOS는 brew install librsvg, Ubuntu·Debian은 sudo apt install librsvg2-bin으로 설치하세요."
)


class Failure(Exception):
    def __init__(self, message, hint, code):
        super().__init__(message)
        self.hint, self.code = hint, code


def invalid(message, hint="tiger-comics --help로 사용법을 확인하세요."):
    raise Failure(message, hint, 2)


class Parser(argparse.ArgumentParser):
    def error(self, message):
        invalid(message)


def parser():
    app = Parser(prog="tiger-comics", description="한국어 대본을 만화 이미지로 그립니다.")
    try:
        release = version("tiger-comics")
    except PackageNotFoundError:
        release = "source"
    app.add_argument("--version", action="version", version="%(prog)s " + release)
    commands = app.add_subparsers(dest="command", required=True)

    def command(name, description, example):
        sub = commands.add_parser(name, help=description, description=description, epilog=example)
        sub.add_argument("--json", action="store_true", help="표준 출력에 JSON 객체 하나를 씁니다.")
        return sub

    command("doctor", "변환 도구와 한글 렌더링 확인", "tiger-comics doctor --json")
    check = command("check", "대본을 실행하지 않고 연출과 값 확인", "tiger-comics check page.py")
    check.add_argument("page", type=Path, help="Python 대본")
    render = command("render", "대본을 실행해 만화 저장", "tiger-comics render page.py -o out")
    render.add_argument("page", type=Path, help="직접 작성하고 검토한 Python 대본")
    render.add_argument("-o", "--output", type=Path, help="저장할 폴더 (기본: 현재 폴더)")
    character = command(
        "character",
        "캐릭터의 세 방향 시트 저장",
        "tiger-comics character tom --wear hood -o tom.svg",
    )
    target = character.add_mutually_exclusive_group(required=True)
    target.add_argument("name", nargs="?", choices=sorted(COATS), help="캐릭터 이름")
    target.add_argument("--list", action="store_true", help="이름과 표정, 자세, 옷, 소품 목록")
    character.add_argument("-o", "--output", type=Path, help="새 SVG 경로")
    character.add_argument("--emotion", choices=MOODS, default="smile", help="표정 (기본 smile)")
    character.add_argument("--pose", choices=POSES, default="stand", help="자세 (기본 stand)")
    character.add_argument("--wear", choices=list(WEAR), default="", help="옷")
    character.add_argument("--held", choices=list(PROPS), default="", help="손에 든 소품")
    studio = command(
        "studio",
        "표정과 옷, 손 위치를 바꿔 보는 HTML 작업실 저장",
        "tiger-comics studio -o studio.html",
    )
    studio.add_argument("-o", "--output", type=Path, required=True, help="새 HTML 경로")
    return app


def script(path):
    path = path.expanduser().absolute()
    if path.suffix != ".py" or not path.is_file():
        invalid(f"Python 대본을 찾지 못했습니다. {path}")
    return path


def doctor(args):
    tools = {name: shutil.which(name) for name in ("rsvg-convert", "cwebp", "node")}
    if not tools["rsvg-convert"]:
        raise Failure("만화 이미지 출력에 rsvg-convert가 필요합니다.", INSTALL, 3)
    page = comic.panel(
        "cream",
        comic.actor("bomi", 150, 220),
        comic.actor("tobi", 420, 210),
        comic.say("반가워!", 300, 59),
    )
    try:
        _, webp = comic.raster(comic.render("한글 확인", [page]))
    except Exception as exc:
        raise Failure(f"시험 컷을 그리지 못했습니다 ({exc}).", INSTALL, 3) from exc
    result = {"python": sys.version.split()[0], "tools": tools, "format": "webp" if webp else "png"}
    notes = [
        f"rsvg-convert  {tools['rsvg-convert']}",
        f"cwebp         {tools['cwebp'] or '없음 · 무손실 WebP 대신 PNG로 저장합니다.'}",
        f"node          {tools['node'] or '없음 · 손그림 선 대신 매끈한 선을 씁니다.'}",
        f"한글 시험 컷을 {result['format'].upper()}로 그렸습니다.",
    ]
    return result, notes


def check(args):
    path = script(args.page)
    try:
        summary = comic_usage.report(path)
    except (OSError, SyntaxError, UnicodeError, ValueError) as exc:
        invalid(str(exc), "표시된 줄을 고친 뒤 다시 확인하세요.")
    return {"summary": summary}, [summary]


def script_error(exc, path):
    lines = [f.lineno for f in traceback.extract_tb(exc.__traceback__) if f.filename == str(path)]
    where = f" ({path.name}:{lines[-1]})" if lines else ""
    return f"{type(exc).__name__}: {exc}{where}"


def render(args):
    path = script(args.page)
    if args.output:
        try:
            args.output.mkdir(parents=True, exist_ok=True)
            os.chdir(args.output)
        except OSError as exc:
            invalid(f"출력 폴더를 쓸 수 없습니다 ({exc}).")
    comic.OUTPUTS.clear()
    sys.path.insert(0, str(path.parent))
    sys.argv = [str(path)]
    with warnings.catch_warnings(record=True) as caught:
        warnings.simplefilter("always", UserWarning)
        try:
            runpy.run_path(str(path), run_name="__main__")
        except comic.MissingTool as exc:
            raise Failure(str(exc), INSTALL, 3) from exc
        except ModuleNotFoundError as exc:
            hint = "대본의 import를 확인하세요."
            if exc.name in HTML_MODULES:
                hint = "단편집과 갤러리는 지원하지 않습니다. comic.save로 이미지를 저장하세요."
            raise Failure(script_error(exc, path), hint, 4) from exc
        except SystemExit as exc:
            if exc.code not in (None, 0):
                raise Failure(
                    f"대본이 오류로 끝났습니다 ({exc.code}).", "대본을 확인하세요.", 4
                ) from exc
        except Exception as exc:
            raise Failure(
                script_error(exc, path), "표시된 줄의 값을 고쳐 다시 그리세요.", 4
            ) from exc
    issues = [str(w.message) for w in caught if issubclass(w.category, UserWarning)]
    if not comic.OUTPUTS:
        issues.append(
            "save로 저장한 만화가 없습니다. 대본이 직접 쓴 파일은 이 목록에 나오지 않습니다."
        )
    files = [
        {kind: str(Path(path).absolute()) for kind, path in saved.items()}
        for saved in comic.OUTPUTS
    ]
    # 저장한 경로는 엔진이 이미 출력했다.
    return {"files": files, "warnings": issues}, ["경고 · " + issue for issue in issues]


def character(args):
    if args.list:
        listing = {
            "name": sorted(COATS),
            "emotion": list(MOODS),
            "pose": list(POSES),
            "wear": list(WEAR),
            "held": list(PROPS),
            "person": OPTIONS,
        }
        lines = [f"{k}: {' '.join(v)}" for k, v in listing.items() if k != "person"]
        return listing, lines + [f"person {k}: {' '.join(v)}" for k, v in OPTIONS.items()]
    if not args.output or args.output.suffix.lower() != ".svg":
        invalid("-o에 새 SVG 경로를 지정하세요.")
    look = dict(emotion=args.emotion, pose=args.pose, wear=args.wear, held=args.held)
    svg = sheet(*(actor(args.name, 180, 180, angle=view, **look) for view in VIEWS))
    path = args.output.expanduser().absolute()
    try:
        path.parent.mkdir(parents=True, exist_ok=True)
        with path.open("x", encoding="utf-8") as out:
            out.write(svg)
    except OSError as exc:
        invalid(f"SVG를 저장하지 못했습니다 ({exc}).", "아직 없는 새 경로를 지정하세요.")
    return {"files": [{"source": str(path)}]}, [str(path)]


def studio(args):
    from tkchar.studio import studio as build  # 그림을 미리 그리느라 불러오는 데 시간이 걸린다.

    path = args.output.expanduser().absolute()
    try:
        path.parent.mkdir(parents=True, exist_ok=True)
        build(path)
    except (OSError, ValueError) as exc:
        invalid(f"작업실을 저장하지 못했습니다 ({exc}).", "아직 없는 새 .html 경로를 지정하세요.")
    return {"files": [{"html": str(path)}]}, [str(path)]


def main(argv=None):
    argv = sys.argv[1:] if argv is None else argv
    as_json = "--json" in argv
    try:
        args = parser().parse_args(argv)
        run = {
            "doctor": doctor,
            "check": check,
            "render": render,
            "character": character,
            "studio": studio,
        }
        # JSON을 요청하면 엔진과 대본의 출력은 표준 오류로 보낸다.
        with redirect_stdout(sys.stderr if as_json else sys.stdout):
            result, lines = run[args.command](args)
    except Failure as exc:
        if as_json:
            error = {"message": str(exc), "hint": exc.hint}
            print(json.dumps({"ok": False, "error": error}, ensure_ascii=False))
        else:
            print(f"오류: {exc}\n{exc.hint}", file=sys.stderr)
        return exc.code
    except KeyboardInterrupt:
        print("중단했습니다.", file=sys.stderr)
        return 130
    print(json.dumps({"ok": True, **result}, ensure_ascii=False) if as_json else "\n".join(lines))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
