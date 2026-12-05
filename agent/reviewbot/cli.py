"""Command line entry point.

    uv run reviewbot classify "Great book!" --rating 5
    uv run reviewbot classify "Great book!" --no-guidelines
    uv run reviewbot run --limit 10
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

    r = sub.add_parser("run", help="Moderate pending reviews in the Book Review App")
    r.add_argument("--limit", type=int, default=10)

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

        d = classify_review(args.comment, args.rating, args.book, with_guidelines=not args.no_guidelines)
        print(f"decision:   {d.decision}\nconfidence: {d.confidence:.2f}\nreason:     {d.reason}")

    elif args.command == "run":
        from .agent import moderate_pending

        if not config.AGENT_API_KEY:
            parser.error("AGENT_API_KEY is not set. Copy .env.example to .env in the project root")
        moderate_pending(limit=args.limit)  # streams the agent's work to the terminal
        print()


if __name__ == "__main__":
    main()
