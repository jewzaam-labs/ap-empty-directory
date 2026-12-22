"""Command-line interface for ap-empty-directory."""

import argparse
import logging
import sys

from ap_common.logging_config import LOG_FORMAT, setup_logging
from ap_empty_directory.empty import empty_directory

# Exit codes
EXIT_SUCCESS = 0
EXIT_ERROR = 1

logger = logging.getLogger(__name__)


def main():
    """Main entry point for the CLI."""
    parser = argparse.ArgumentParser(
        prog="ap-empty-directory",
        description="Remove files from a directory and clean up empty subdirectories",
    )
    parser.add_argument(
        "directory",
        help="directory to empty",
    )
    parser.add_argument(
        "--recursive",
        "-r",
        action="store_true",
        help="recursively delete files in subdirectories",
    )
    parser.add_argument(
        "--dryrun",
        "-n",
        action="store_true",
        help="show what would be deleted without deleting",
    )
    parser.add_argument(
        "--debug",
        "-d",
        action="store_true",
        help="enable debug output",
    )
    parser.add_argument(
        "--quiet",
        "-q",
        action="store_true",
        help="suppress progress output",
    )
    parser.add_argument(
        "--exclude-regex",
        "-e",
        type=str,
        default=None,
        help="regex of filenames to keep",
    )
    parser.add_argument(
        "--log-file",
        default=None,
        help="also write log output to this file",
    )

    args = parser.parse_args()

    # Setup logging
    setup_logging(name="ap_empty_directory", debug=args.debug, quiet=args.quiet)
    if args.log_file:
        try:
            file_handler = logging.FileHandler(args.log_file, encoding="utf-8")
        except OSError as e:
            print(f"Error: {e}", file=sys.stderr)
            sys.exit(EXIT_ERROR)
        file_handler.setFormatter(logging.Formatter(LOG_FORMAT))
        logging.getLogger("ap_empty_directory").addHandler(file_handler)

    try:
        failed_files = empty_directory(
            directory=args.directory,
            recursive=args.recursive,
            dryrun=args.dryrun,
            exclude_regex=args.exclude_regex,
        )
    except ValueError as e:
        print(f"Error: {e}", file=sys.stderr)
        sys.exit(EXIT_ERROR)
    except Exception as e:
        logger.debug("Unexpected error", exc_info=True)
        print(f"Error: {e}", file=sys.stderr)
        sys.exit(EXIT_ERROR)

    if failed_files:
        print(
            f"Error: failed to delete {len(failed_files)} file(s):",
            file=sys.stderr,
        )
        for path in failed_files:
            print(f"  {path}", file=sys.stderr)
        sys.exit(EXIT_ERROR)

    sys.exit(EXIT_SUCCESS)


if __name__ == "__main__":
    main()
