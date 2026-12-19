"""CLI subcommand `agentfit optimize`: builds taxonomy-guided AGENTS.optimized.md."""

import argparse
import json
from pathlib import Path

from agentfit.core.logging import get_logger
from agentfit.core.output import Console
from agentfit.features.harness.data.store import HarnessRunReader, write_optimized_harness
from agentfit.features.harness.domain.split import (
    DEFAULT_DEV_RATIO,
    MAX_DEV_RATIO,
    MIN_DEV_RATIO,
    split_dev_test,
)
from agentfit.features.harness.domain.variants import (
    DEFAULT_MAX_VARIANTS,
    build_baseline_variant,
    generate_variants,
)
from agentfit.features.harness.strings import (
    ARG_BASELINE_HELP,
    ARG_DEV_RATIO_HELP,
    ARG_JSON_HELP,
    ARG_MAX_VARIANTS_HELP,
    ARG_OUT_HELP,
    ARG_RUNS_DIR_HELP,
    CMD_OPTIMIZE_HELP,
    ERR_INVALID_ARGS,
    ERR_NO_RUNS,
    HARN_COMPLETED,
    HARN_EMPTY,
    HARN_STARTED,
    HARN_WRITTEN,
    OPT_FAILURES_HEADER,
    OPT_NO_FAILURES,
    OPT_REPORT_SAVED,
    OPT_SAVED,
    OPT_STATUS_BASELINE,
    OPT_STATUS_CANDIDATE,
    OPT_STATUS_SELECTED,
    OPT_TITLE,
    OPT_VARIANTS_HEADER,
    OPT_VARIANTS_SEP,
)

LOGGER_SCOPE = "harness"
EXIT_OK = 0
EXIT_ERROR = 1
DEFAULT_OUT_DIR = "agentfit_out/harness"
JSON_INDENT = 2


def register_optimize_subparser(
    subparsers: "argparse._SubParsersAction[argparse.ArgumentParser]",
) -> None:
    """Attach the `optimize` subcommand to the root argument parser."""
    parser = subparsers.add_parser(
        "optimize", help=CMD_OPTIMIZE_HELP, description=CMD_OPTIMIZE_HELP
    )
    parser.add_argument("runs_dir", help=ARG_RUNS_DIR_HELP)
    parser.add_argument("--baseline", default=None, help=ARG_BASELINE_HELP)
    parser.add_argument("--out", default=DEFAULT_OUT_DIR, help=ARG_OUT_HELP)
    parser.add_argument(
        "--dev-ratio", type=float, default=DEFAULT_DEV_RATIO, help=ARG_DEV_RATIO_HELP
    )
    parser.add_argument(
        "--max-variants",
        type=int,
        default=DEFAULT_MAX_VARIANTS,
        help=ARG_MAX_VARIANTS_HELP,
    )
    parser.add_argument("--json", action="store_true", dest="as_json", help=ARG_JSON_HELP)


def _read_baseline_content(baseline_arg: str | None) -> str:
    if baseline_arg is None:
        return ""
    path = Path(baseline_arg)
    if not path.is_file():
        return ""
    return path.read_text(encoding="utf-8", errors="replace")


def run_optimize_command(
    args: argparse.Namespace,
    console: Console,
    reader: HarnessRunReader,
) -> int:
    """Execute `agentfit optimize` from recorded runs and generate AGENTS.optimized.md."""
    logger = get_logger(LOGGER_SCOPE)
    if not (MIN_DEV_RATIO <= args.dev_ratio <= MAX_DEV_RATIO) or args.max_variants < 1:
        console.fail(ERR_INVALID_ARGS)
        return EXIT_ERROR

    logger.info(HARN_STARTED, dev_ratio=args.dev_ratio, max_variants=args.max_variants)
    snapshot = reader.read_failures(Path(args.runs_dir))
    if snapshot.total_runs == 0:
        logger.warn(HARN_EMPTY, skipped=snapshot.skipped_files)
        console.fail(ERR_NO_RUNS)
        return EXIT_ERROR

    split = split_dev_test(snapshot.task_ids, dev_ratio=args.dev_ratio)
    baseline_text = _read_baseline_content(args.baseline)
    baseline = build_baseline_variant(baseline_text)
    variants = generate_variants(
        baseline_text, snapshot.failure_counts, max_variants=args.max_variants
    )

    selected = variants[0] if variants else baseline
    payload: dict[str, object] = {
        "total_runs": snapshot.total_runs,
        "skipped_files": snapshot.skipped_files,
        "dev_tasks": list(split.dev_tasks),
        "test_tasks": list(split.test_tasks),
        "failure_counts": snapshot.failure_counts,
        "selected_variant": selected.name,
        "variants": [
            {
                "name": v.name,
                "target_failure": v.target_failure,
                "rules": list(v.rules),
            }
            for v in variants
        ],
    }

    out_dir = Path(args.out)
    agents_path, report_path = write_optimized_harness(out_dir, selected.content, payload)
    logger.info(HARN_WRITTEN, path=str(agents_path), selected=selected.name)
    logger.info(HARN_COMPLETED, variants=len(variants))

    if args.as_json:
        console.say(json.dumps(payload, ensure_ascii=False, indent=JSON_INDENT))
        return EXIT_OK

    console.say(
        OPT_TITLE.format(
            total=len(snapshot.task_ids),
            dev=len(split.dev_tasks),
            test=len(split.test_tasks),
        )
    )
    if snapshot.failure_counts:
        summary = ", ".join(
            f"{cat}={cnt}"
            for cat, cnt in sorted(snapshot.failure_counts.items(), key=lambda x: (-x[1], x[0]))
        )
        console.say(OPT_FAILURES_HEADER.format(summary=summary))
        console.say(OPT_VARIANTS_HEADER)
        console.say(OPT_VARIANTS_SEP)
        console.say(f"{baseline.name:<26}  {'none':<16}  {0:>6}  {OPT_STATUS_BASELINE}")
        for variant in variants:
            status = OPT_STATUS_SELECTED if variant.name == selected.name else OPT_STATUS_CANDIDATE
            console.say(
                f"{variant.name:<26}  {variant.target_failure:<16}  "
                f"{len(variant.rules):>6}  {status}"
            )
    else:
        console.say(OPT_NO_FAILURES)

    console.say(OPT_SAVED.format(path=agents_path))
    console.say(OPT_REPORT_SAVED.format(path=report_path))
    return EXIT_OK
