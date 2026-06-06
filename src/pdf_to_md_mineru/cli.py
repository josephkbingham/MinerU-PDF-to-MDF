from __future__ import annotations

import argparse
import shlex
import sys
from collections.abc import Sequence
import shutil
import subprocess
from pathlib import Path


DEFAULT_PDF = Path("Magnetics Design Handbook - Lloyd H Dixon Jr.pdf")
CANDIDATE_COMMANDS = ("mineru", "magic-pdf")


def split_passthrough_args(argv: Sequence[str] | None) -> tuple[list[str], list[str]]:
    raw_args = list(sys.argv[1:] if argv is None else argv)
    if "--" not in raw_args:
        return raw_args, []

    separator = raw_args.index("--")
    return raw_args[:separator], raw_args[separator + 1 :]


def parse_args(argv: Sequence[str] | None = None) -> argparse.Namespace:
    wrapper_args, mineru_args = split_passthrough_args(argv)
    parser = argparse.ArgumentParser(
        description="Convert a PDF to Markdown by invoking the MinerU CLI.",
        epilog="Pass MinerU-specific flags after a bare --, for example: pdf-to-md input.pdf -o outputs -- --lang en",
    )
    parser.add_argument(
        "pdf",
        nargs="?",
        type=Path,
        default=DEFAULT_PDF,
        help=f"PDF to convert. Defaults to {DEFAULT_PDF!s}.",
    )
    parser.add_argument(
        "-o",
        "--output-dir",
        type=Path,
        default=Path("outputs"),
        help="Directory where MinerU should write Markdown and assets.",
    )
    parser.add_argument(
        "-m",
        "--mode",
        choices=("auto", "ocr", "txt"),
        default="auto",
        help="MinerU parse mode.",
    )
    parser.add_argument(
        "--command",
        help="MinerU executable to use, such as mineru, magic-pdf, or an absolute path.",
    )
    args = parser.parse_args(wrapper_args)
    args.mineru_args = mineru_args
    return args


def resolve_command(preferred: str | None) -> str:
    if preferred:
        resolved = shutil.which(preferred)
        if resolved:
            return resolved
        raise SystemExit(f"MinerU command not found: {preferred}")

    for command in CANDIDATE_COMMANDS:
        resolved = shutil.which(command)
        if resolved:
            return resolved

    expected = " or ".join(CANDIDATE_COMMANDS)
    raise SystemExit(
        f"MinerU CLI not found. Install the project dependencies, then ensure {expected} is on PATH."
    )


def normalize_extra_args(extra_args: list[str]) -> list[str]:
    return extra_args


def build_command(
    executable: str,
    pdf: Path,
    output_dir: Path,
    mode: str,
    extra_args: list[str],
) -> list[str]:
    return [
        executable,
        "-p",
        str(pdf),
        "-o",
        str(output_dir),
        "-m",
        mode,
        *normalize_extra_args(extra_args),
    ]


def main() -> int:
    args = parse_args()
    pdf = args.pdf.expanduser().resolve()
    output_dir = args.output_dir.expanduser().resolve()

    if not pdf.is_file():
        raise SystemExit(f"PDF not found: {pdf}")

    output_dir.mkdir(parents=True, exist_ok=True)
    executable = resolve_command(args.command)
    command = build_command(executable, pdf, output_dir, args.mode, args.mineru_args)

    print("Running:", shlex.join(command))
    completed = subprocess.run(command, check=False)
    return completed.returncode


if __name__ == "__main__":
    raise SystemExit(main())
