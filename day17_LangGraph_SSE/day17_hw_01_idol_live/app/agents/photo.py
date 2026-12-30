import json
import logging
import os
import platform
import re
import secrets
import shutil
import signal
import subprocess
import tempfile
import time
from pathlib import Path

from app.core.database import DATA_DIR, PROJECT_DIR

logger = logging.getLogger(__name__)
PHOTO_DIR = PROJECT_DIR / "photos"
SCENES = (
    (("라디오", "방송"), "아늑한 방송실에서 라디오를 진행하는 모습"),
    (("도서관", "독서", "책"), "따뜻한 도서관에서 책을 읽는 모습"),
    (("카페", "코코아", "커피"), "아늑한 카페에서 따뜻한 음료를 마시는 모습"),
    (("바다", "해변"), "단정한 평상복을 입고 바닷가를 걷는 모습"),
    (("꽃", "정원"), "꽃이 피어 있는 정원에서 미소 짓는 모습"),
    (("캠핑", "텐트"), "별이 보이는 캠핑장에서 따뜻하게 쉬는 모습"),
    (("노래", "무대", "공연"), "별빛 무대에서 노래하는 모습"),
    (("연습", "춤"), "밝고 아늑한 연습실에서 연습하는 모습"),
    (("산책", "하늘"), "구름과 별빛이 보이는 길을 산책하는 모습"),
    (("별", "주워", "줍", "구름"), "별빛이 반짝이는 구름 위에서 별을 줍는 모습"),
)


class PhotoError(Exception):
    pass


def safe_scene(request):
    for words, scene in SCENES:
        if any(word in request for word in words):
            return scene
    return "별빛과 구름이 있는 아늑한 공간에서 팬에게 인사하는 모습"


def _stop_process(process):
    if process.poll() is None:
        try:
            os.killpg(process.pid, signal.SIGKILL)
        except ProcessLookupError:
            pass
    process.communicate()


def find_codex():
    executable = shutil.which("codex")
    if executable:
        return executable
    machine = platform.machine().lower()
    if platform.system() != "Darwin" or machine not in ("arm64", "aarch64", "x86_64"):
        return None
    arch = "aarch64" if machine in ("arm64", "aarch64") else "x86_64"
    extensions = Path.home() / ".vscode" / "extensions"
    candidates = sorted(extensions.glob(f"openai.chatgpt-*/bin/macos-{arch}/codex"), reverse=True)
    return next((str(path) for path in candidates if path.is_file() and os.access(path, os.X_OK)), None)


def generate_photo(profile_filename, look, request):
    profile_dir = (DATA_DIR / "profiles").resolve()
    profile = (profile_dir / profile_filename).resolve()
    if profile.parent != profile_dir or not profile.is_file():
        raise PhotoError("프로필 사진을 찾을 수 없습니다")
    executable = find_codex()
    if executable is None:
        raise PhotoError("Codex CLI를 찾을 수 없습니다")

    prompt = (
        "첨부된 프로필 사진 속 가상의 성인 아이돌과 같은 인물의 이미지를 한 장 만드세요. "
        "얼굴, 머리색과 주요 소품을 유지하고 외모 설명을 참고하세요. "
        f"외모: {look}\n장면: {safe_scene(request)}. "
        "포근하고 밝은 분위기, 단정하게 몸을 덮는 의상. 노출이나 선정적인 표현, "
        "실존 인물 또는 기존 캐릭터 흉내, 글자와 워터마크는 넣지 마세요. "
        "셸 명령을 실행하거나 파일을 직접 수정하지 마세요."
    )
    # 모델에 전달되는 팬의 원문은 제외하고 위에 정의된 장면만 사용한다.
    env = {key: os.environ[key] for key in ("HOME", "PATH", "TMPDIR", "LANG", "CODEX_HOME") if key in os.environ}
    started = time.time()
    with tempfile.TemporaryDirectory(prefix="idol-image-") as workdir:
        command = [
            executable,
            "exec",
            "--ignore-user-config",
            "--skip-git-repo-check",
            "--sandbox",
            "read-only",
            "--disable",
            "shell_tool",
            "--disable",
            "unified_exec",
            "--no-subagents",
            "--web-search",
            "disabled",
            "--json",
            "--cd",
            workdir,
            "--image",
            str(profile),
            "-",
        ]
        process = subprocess.Popen(
            command,
            stdin=subprocess.PIPE,
            stdout=subprocess.PIPE,
            stderr=subprocess.PIPE,
            text=True,
            encoding="utf-8",
            errors="replace",
            env=env,
            start_new_session=True,
        )
        try:
            stdout, _ = process.communicate(prompt, timeout=180)
        except subprocess.TimeoutExpired:
            _stop_process(process)
            raise PhotoError("사진 생성 시간이 초과됐습니다") from None
    if process.returncode != 0:
        logger.warning("사진 생성 프로그램 종료 코드: %s", process.returncode)
        raise PhotoError("사진 생성 프로그램 실행에 실패했습니다")
    thread_id = None
    for line in stdout.splitlines():
        try:
            event = json.loads(line)
        except json.JSONDecodeError:
            continue
        if event.get("type") == "thread.started":
            thread_id = event.get("thread_id")
            break
    if not isinstance(thread_id, str) or not re.fullmatch(r"[0-9a-fA-F-]{36}", thread_id):
        raise PhotoError("사진 생성 결과를 확인할 수 없습니다")
    codex_home = Path(env.get("CODEX_HOME", str(Path.home() / ".codex")))
    image_dir = codex_home / "generated_images" / thread_id
    candidates = sorted(
        (p for p in image_dir.glob("*.png") if p.is_file() and p.stat().st_mtime >= started - 2),
        key=lambda p: p.stat().st_mtime,
    )
    if not candidates:
        raise PhotoError("생성된 사진을 찾을 수 없습니다")
    source = candidates[-1]
    with source.open("rb") as f:
        if f.read(8) != b"\x89PNG\r\n\x1a\n":
            raise PhotoError("사진 파일 형식이 올바르지 않습니다")
    PHOTO_DIR.mkdir(exist_ok=True)
    name = secrets.token_urlsafe(24) + ".png"
    target = PHOTO_DIR / name
    try:
        with source.open("rb") as src, target.open("xb") as dst:
            shutil.copyfileobj(src, dst)
    except Exception:
        target.unlink(missing_ok=True)
        raise
    logger.info("사진 생성 완료")
    return f"/photos/{name}"
