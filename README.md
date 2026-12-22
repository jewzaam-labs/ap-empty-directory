# ap-empty-directory

[![test](https://github.com/jewzaam/ap-empty-directory/actions/workflows/test.yml/badge.svg)](https://github.com/jewzaam/ap-empty-directory/actions/workflows/test.yml) [![quality](https://github.com/jewzaam/ap-empty-directory/actions/workflows/quality.yml/badge.svg)](https://github.com/jewzaam/ap-empty-directory/actions/workflows/quality.yml)
[![Python 3.10+](https://img.shields.io/badge/python-3.10+-blue.svg)](https://www.python.org/downloads/) [![Code style: black](https://img.shields.io/badge/code%20style-black-000000.svg)](https://github.com/psf/black)

Remove files from a directory and clean up empty subdirectories.

## Documentation

This tool is part of the astrophotography pipeline. For comprehensive documentation, see:

- [Pipeline Overview](https://github.com/jewzaam/ap-base/blob/main/docs/index.md) - Introduction to the pipeline architecture
- [Workflow Guide](https://github.com/jewzaam/ap-base/blob/main/docs/workflow.md) - Step-by-step processing workflows
- [Tool API Reference](https://github.com/jewzaam/ap-base/blob/main/docs/tools/ap-empty-directory.md) - Detailed documentation for this tool

## Overview

A tool for clearing out directories by removing all files and optionally cleaning up empty subdirectories. Useful in astrophotography pipelines for resetting working directories between processing runs.

Key features:
- Delete files in a directory (non-recursive by default)
- Optionally recurse into subdirectories with `--recursive`
- With `--recursive`, remove empty directories after file deletion
- Dry-run mode to preview changes

## Installation

### Development

```bash
git clone https://github.com/jewzaam/ap-empty-directory.git
cd ap-empty-directory
make install-dev
```

### From Git

```bash
pip install git+https://github.com/jewzaam/ap-empty-directory.git
```

## Development

Run the full quality gate (format, lint, typecheck, tests, coverage) with:

```bash
make check
```

The testing strategy is in [TEST_PLAN.md](TEST_PLAN.md).

## Usage

```bash
# Remove files in top-level directory only
python -m ap_empty_directory /path/to/blink

# Remove all files recursively and clean up empty directories
python -m ap_empty_directory /path/to/blink --recursive

# Preview what would be deleted
python -m ap_empty_directory /path/to/blink --recursive --dryrun

# Remove all files except those matching a pattern
python -m ap_empty_directory /path/to/blink --recursive --exclude-regex '\.keep$'
```

### Options

| Option | Short | Description |
|--------|-------|-------------|
| `--recursive` | `-r` | recursively delete files in subdirectories |
| `--dryrun` | `-n` | show what would be deleted without deleting |
| `--debug` | `-d` | enable debug output |
| `--quiet` | `-q` | suppress progress output |
| `--exclude-regex` | `-e` | regex pattern to exclude files from deletion (matched against filename) |
| `--log-file` | | also write log output to this file |

### Exit codes

| Code | Meaning |
|------|---------|
| 0 | success: every file was deleted (or kept by `--exclude-regex`) |
| 1 | any failure: invalid arguments or directory, unreadable `--log-file`, or one or more files or subdirectories could not be processed |

Earlier versions exited 0 when some deletions failed; scripts must now handle exit 1.
