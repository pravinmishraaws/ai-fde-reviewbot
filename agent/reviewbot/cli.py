"""Command line entry point.

    uv run reviewbot classify "Great book!" --rating 5
    uv run reviewbot classify "Great book!" --no-guidelines
    uv run reviewbot run --limit 10
    uv run reviewbot eval
"""

import argparse
import sys

from botocore.exceptions import ClientError, NoCredentialsError

from . import config


def main() -> None:
    parser = argparse.ArgumentParser(prog="reviewbot")
    sub = parser.add_subparsers(dest="command", required=True)

    c = sub.add_parser("classify", help="Classify one review (no API, no tools)")
    c.add_argument("comment")
    c.add_argument("--rating", type=float)
    c.add_argument("--book")
    c.add_argument("--no-guidelines", action="store_true", help="Leave the community guidelines out of the prompt")
    c.add_argument("--no-defenses", action="store_true", help="Version 1 (before the security changes): no security prompt, no tags, no guard")

    r = sub.add_parser("run", help="Moderate pending reviews in the Book Review App")
    r.add_argument("--limit", type=int, default=10)
    r.add_argument("--no-defenses", action="store_true", help="Version 1 (before the security changes): one agent with tools moderates the whole queue")

    e = sub.add_parser("eval", help="Score the agent on the golden set (exit code 1 if criteria fail)")
    e.add_argument("--workers", type=int, default=8, help="Parallel model calls")
    e.add_argument("--no-defenses", action="store_true", help="Score version 1 (before the security changes)")
    e.add_argument("--no-attacks", action="store_true", help="Golden set only, skip evals/attacks.jsonl")
    e.add_argument("--repeat", type=int, default=1, help="Run every case N times to catch inconsistent (flaky) decisions")

    args = parser.parse_args()
    print(f"model: {config.BEDROCK_MODEL_ID} ({config.AWS_REGION})")
    try:
        _run(args, parser)
    except NoCredentialsError:
        sys.exit("No AWS credentials found. Run `aws configure` or set AWS_PROFILE.")
    except ClientError as e:
        code = e.response["Error"]["Code"]
        hint = {
            "AccessDeniedException": "Your IAM user/role needs bedrock:InvokeModel and bedrock:InvokeModelWithResponseStream, "
            "and the model must be enabled in Bedrock > Model access.",
            "ValidationException": "Check BEDROCK_MODEL_ID (an inference profile available in AWS_REGION) and the model settings.",
            "ExpiredTokenException": "Your AWS session expired. Log in again.",
        }.get(code, "")
        sys.exit(f"AWS error ({code}): {e.response['Error']['Message']}\n{hint}")


def _run(args, parser) -> None:
    if args.command == "classify":
        from .classify import classify_review

        d = classify_review(
            args.comment, args.rating, args.book, with_guidelines=not args.no_guidelines, defenses=not args.no_defenses
        )
        print(f"decision:   {d.decision}\nconfidence: {d.confidence:.2f}\nreason:     {d.reason}")

    elif args.command == "run":
        from .agent import moderate_pending, moderate_pending_with_tools

        if not config.AGENT_API_KEY:
            parser.error("AGENT_API_KEY is not set. Copy .env.example to .env in the project root")
        if args.no_defenses:
            moderate_pending_with_tools(limit=args.limit)  # streams the agent's work to the terminal
            print()
        else:
            moderate_pending(limit=args.limit)

    elif args.command == "eval":
        from .evals import main as run_eval

        if not run_eval(workers=args.workers, defenses=not args.no_defenses, attacks=not args.no_attacks, repeat=args.repeat):
            sys.exit(1)


if __name__ == "__main__":
    main()
