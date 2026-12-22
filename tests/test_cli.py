"""Tests for the CLI module."""

import sys
from unittest.mock import patch

import pytest

from ap_empty_directory.cli import EXIT_ERROR, EXIT_SUCCESS, main


class TestCLIArgumentParsing:
    """Tests for CLI argument parsing and execution."""

    def test_cli_basic_execution(self, tmp_path, monkeypatch):
        """Test basic CLI execution with valid directory."""
        # Create a test file
        test_file = tmp_path / "test.txt"
        test_file.touch()

        monkeypatch.setattr(sys, "argv", ["ap-empty-directory", str(tmp_path)])

        with pytest.raises(SystemExit) as exc_info:
            main()

        assert exc_info.value.code == EXIT_SUCCESS
        assert not test_file.exists()

    def test_cli_recursive_flag(self, tmp_path, monkeypatch):
        """Test CLI with --recursive flag."""
        # Create nested structure
        subdir = tmp_path / "subdir"
        subdir.mkdir()
        file1 = tmp_path / "file1.txt"
        file2 = subdir / "file2.txt"
        file1.touch()
        file2.touch()

        monkeypatch.setattr(
            sys, "argv", ["ap-empty-directory", str(tmp_path), "--recursive"]
        )

        with pytest.raises(SystemExit) as exc_info:
            main()

        assert exc_info.value.code == EXIT_SUCCESS
        assert not file1.exists()
        assert not file2.exists()
        assert not subdir.exists()  # Should be removed as empty

    def test_cli_recursive_short_flag(self, tmp_path, monkeypatch):
        """Test CLI with -r short flag."""
        file1 = tmp_path / "file1.txt"
        file1.touch()

        monkeypatch.setattr(sys, "argv", ["ap-empty-directory", str(tmp_path), "-r"])

        with pytest.raises(SystemExit) as exc_info:
            main()

        assert exc_info.value.code == EXIT_SUCCESS
        assert not file1.exists()

    def test_cli_dryrun_flag(self, tmp_path, monkeypatch, capsys):
        """Test CLI with --dryrun flag doesn't delete files."""
        test_file = tmp_path / "test.txt"
        test_file.touch()

        monkeypatch.setattr(
            sys, "argv", ["ap-empty-directory", str(tmp_path), "--dryrun"]
        )

        with pytest.raises(SystemExit) as exc_info:
            main()

        assert exc_info.value.code == EXIT_SUCCESS
        assert test_file.exists()  # File should still exist
        captured = capsys.readouterr()
        assert "[DRYRUN]" in captured.out

    def test_cli_dryrun_short_flag(self, tmp_path, monkeypatch):
        """Test CLI with -n short flag."""
        test_file = tmp_path / "test.txt"
        test_file.touch()

        monkeypatch.setattr(sys, "argv", ["ap-empty-directory", str(tmp_path), "-n"])

        with pytest.raises(SystemExit) as exc_info:
            main()

        assert exc_info.value.code == EXIT_SUCCESS
        assert test_file.exists()

    def test_cli_debug_flag(self, tmp_path, monkeypatch, capsys):
        """Test CLI with --debug flag produces debug output."""
        test_file = tmp_path / "test.txt"
        test_file.touch()

        monkeypatch.setattr(
            sys, "argv", ["ap-empty-directory", str(tmp_path), "--debug"]
        )

        with pytest.raises(SystemExit) as exc_info:
            main()

        assert exc_info.value.code == EXIT_SUCCESS
        captured = capsys.readouterr()
        assert "delete_files_in_directory" in captured.err

    def test_cli_debug_short_flag(self, tmp_path, monkeypatch, capsys):
        """Test CLI with -d short flag."""
        test_file = tmp_path / "test.txt"
        test_file.touch()

        monkeypatch.setattr(sys, "argv", ["ap-empty-directory", str(tmp_path), "-d"])

        with pytest.raises(SystemExit) as exc_info:
            main()

        assert exc_info.value.code == EXIT_SUCCESS
        captured = capsys.readouterr()
        assert "delete_files_in_directory" in captured.err

    def test_cli_combined_flags(self, tmp_path, monkeypatch, capsys):
        """Test CLI with multiple flags combined."""
        subdir = tmp_path / "subdir"
        subdir.mkdir()
        file1 = tmp_path / "file1.txt"
        file2 = subdir / "file2.txt"
        file1.touch()
        file2.touch()

        monkeypatch.setattr(
            sys, "argv", ["ap-empty-directory", str(tmp_path), "-r", "-n", "-d"]
        )

        with pytest.raises(SystemExit) as exc_info:
            main()

        assert exc_info.value.code == EXIT_SUCCESS
        # Files should still exist (dryrun)
        assert file1.exists()
        assert file2.exists()
        # Should have debug output
        captured = capsys.readouterr()
        assert "delete_files_in_directory" in captured.err
        assert "[DRYRUN]" in captured.out


class TestCLIQuietOption:
    """Tests for CLI --quiet option."""

    def test_cli_quiet_flag(self, tmp_path, monkeypatch, capsys):
        """Test CLI with --quiet flag suppresses progress output."""
        test_file = tmp_path / "test.txt"
        test_file.touch()

        monkeypatch.setattr(
            sys, "argv", ["ap-empty-directory", str(tmp_path), "--quiet"]
        )

        with pytest.raises(SystemExit) as exc_info:
            main()

        assert exc_info.value.code == EXIT_SUCCESS
        assert not test_file.exists()
        captured = capsys.readouterr()
        # No progress output should be produced when quiet
        assert captured.out == ""
        assert captured.err == ""

    def test_cli_quiet_short_flag(self, tmp_path, monkeypatch, capsys):
        """Test CLI with -q short flag."""
        test_file = tmp_path / "test.txt"
        test_file.touch()

        monkeypatch.setattr(sys, "argv", ["ap-empty-directory", str(tmp_path), "-q"])

        with pytest.raises(SystemExit) as exc_info:
            main()

        assert exc_info.value.code == EXIT_SUCCESS
        assert not test_file.exists()
        captured = capsys.readouterr()
        assert captured.out == ""
        assert captured.err == ""

    def test_cli_quiet_with_dryrun(self, tmp_path, monkeypatch, capsys):
        """Test CLI with --quiet and --dryrun flags suppresses dryrun output."""
        test_file = tmp_path / "test.txt"
        test_file.touch()

        monkeypatch.setattr(
            sys, "argv", ["ap-empty-directory", str(tmp_path), "--dryrun", "--quiet"]
        )

        with pytest.raises(SystemExit) as exc_info:
            main()

        assert exc_info.value.code == EXIT_SUCCESS
        assert test_file.exists()  # File should still exist (dryrun)
        captured = capsys.readouterr()
        # Dry-run output is the requested result, so --quiet does not hide it
        assert "[DRYRUN]" in captured.out
        assert captured.err == ""

    def test_cli_quiet_still_reports_failures(self, tmp_path, monkeypatch, capsys):
        """--quiet hides progress but not deletion failures."""
        (tmp_path / "locked.txt").touch()
        monkeypatch.setattr(
            sys, "argv", ["ap-empty-directory", str(tmp_path), "--quiet"]
        )

        with patch("os.remove", side_effect=PermissionError("denied")):
            with pytest.raises(SystemExit) as exc_info:
                main()

        assert exc_info.value.code == EXIT_ERROR
        assert "locked.txt" in capsys.readouterr().err

    def test_cli_quiet_with_debug(self, tmp_path, monkeypatch, caplog):
        """Test CLI with --quiet and --debug flags - debug takes precedence."""
        import logging

        test_file = tmp_path / "test.txt"
        test_file.touch()

        monkeypatch.setattr(
            sys, "argv", ["ap-empty-directory", str(tmp_path), "--debug", "--quiet"]
        )

        with caplog.at_level(logging.DEBUG):
            with pytest.raises(SystemExit) as exc_info:
                main()

        assert exc_info.value.code == EXIT_SUCCESS
        assert not test_file.exists()
        # Debug takes precedence over quiet - debug output should be present
        assert "delete_files_in_directory" in caplog.text


class TestCLIExcludeRegex:
    """Tests for CLI --exclude-regex option."""

    def test_cli_exclude_regex_long_flag(self, tmp_path, monkeypatch):
        """Test CLI with --exclude-regex flag."""
        file1 = tmp_path / "file1.txt"
        keep_file = tmp_path / ".keep"
        file1.touch()
        keep_file.touch()

        monkeypatch.setattr(
            sys,
            "argv",
            ["ap-empty-directory", str(tmp_path), "--exclude-regex", r"\.keep$"],
        )

        with pytest.raises(SystemExit) as exc_info:
            main()

        assert exc_info.value.code == EXIT_SUCCESS
        assert not file1.exists()
        assert keep_file.exists()

    def test_cli_exclude_regex_short_flag(self, tmp_path, monkeypatch):
        """Test CLI with -e short flag."""
        file1 = tmp_path / "file1.txt"
        keep_file = tmp_path / ".keep"
        file1.touch()
        keep_file.touch()

        monkeypatch.setattr(
            sys, "argv", ["ap-empty-directory", str(tmp_path), "-e", r"\.keep$"]
        )

        with pytest.raises(SystemExit) as exc_info:
            main()

        assert exc_info.value.code == EXIT_SUCCESS
        assert not file1.exists()
        assert keep_file.exists()

    def test_cli_exclude_regex_with_recursive(self, tmp_path, monkeypatch):
        """Test CLI with --exclude-regex and --recursive flags."""
        subdir = tmp_path / "subdir"
        subdir.mkdir()
        file1 = tmp_path / "file1.txt"
        file2 = subdir / "file2.txt"
        keep1 = tmp_path / ".keep"
        keep2 = subdir / ".keep"
        file1.touch()
        file2.touch()
        keep1.touch()
        keep2.touch()

        monkeypatch.setattr(
            sys,
            "argv",
            [
                "ap-empty-directory",
                str(tmp_path),
                "--recursive",
                "--exclude-regex",
                r"\.keep$",
            ],
        )

        with pytest.raises(SystemExit) as exc_info:
            main()

        assert exc_info.value.code == EXIT_SUCCESS
        assert not file1.exists()
        assert not file2.exists()
        assert keep1.exists()
        assert keep2.exists()
        # Subdirectory should still exist because it has .keep file
        assert subdir.exists()

    def test_cli_exclude_regex_with_dryrun(self, tmp_path, monkeypatch, capsys):
        """Test CLI with --exclude-regex and --dryrun flags."""
        file1 = tmp_path / "file1.txt"
        keep_file = tmp_path / ".keep"
        file1.touch()
        keep_file.touch()

        monkeypatch.setattr(
            sys,
            "argv",
            [
                "ap-empty-directory",
                str(tmp_path),
                "--exclude-regex",
                r"\.keep$",
                "--dryrun",
            ],
        )

        with pytest.raises(SystemExit) as exc_info:
            main()

        assert exc_info.value.code == EXIT_SUCCESS
        # Both files should still exist
        assert file1.exists()
        assert keep_file.exists()
        captured = capsys.readouterr()
        assert "[DRYRUN]" in captured.out
        assert "file1.txt" in captured.out


class TestCLIErrorHandling:
    """Tests for CLI error handling."""

    def test_cli_invalid_directory(self, monkeypatch, capsys):
        """Test CLI with non-existent directory exits with error."""
        monkeypatch.setattr(
            sys, "argv", ["ap-empty-directory", "/nonexistent/path/xyz"]
        )

        with pytest.raises(SystemExit) as exc_info:
            main()

        assert exc_info.value.code == EXIT_ERROR
        captured = capsys.readouterr()
        assert "Error:" in captured.err
        assert "Not a directory" in captured.err

    def test_cli_file_instead_of_directory(self, tmp_path, monkeypatch, capsys):
        """Test CLI with file path instead of directory."""
        test_file = tmp_path / "test.txt"
        test_file.touch()

        monkeypatch.setattr(sys, "argv", ["ap-empty-directory", str(test_file)])

        with pytest.raises(SystemExit) as exc_info:
            main()

        assert exc_info.value.code == EXIT_ERROR
        captured = capsys.readouterr()
        assert "Error:" in captured.err
        assert "Not a directory" in captured.err

    def test_cli_unexpected_error_handling(self, tmp_path, monkeypatch, capsys):
        """Test CLI handles unexpected errors gracefully."""
        # Patch empty_directory to raise an unexpected exception
        from ap_empty_directory import cli

        def mock_empty_directory(*args, **kwargs):
            raise RuntimeError("Unexpected error for testing")

        monkeypatch.setattr(cli, "empty_directory", mock_empty_directory)
        monkeypatch.setattr(sys, "argv", ["ap-empty-directory", str(tmp_path)])

        with pytest.raises(SystemExit) as exc_info:
            main()

        assert exc_info.value.code == EXIT_ERROR
        captured = capsys.readouterr()
        assert "Error:" in captured.err
        assert "Unexpected error for testing" in captured.err

    def test_cli_unexpected_error_traceback_in_debug(
        self, tmp_path, monkeypatch, capsys
    ):
        """--debug records the traceback of an unexpected error."""
        from ap_empty_directory import cli

        def boom(*args, **kwargs):
            raise RuntimeError("boom for testing")

        monkeypatch.setattr(cli, "empty_directory", boom)
        monkeypatch.setattr(sys, "argv", ["ap-empty-directory", str(tmp_path), "-d"])

        with pytest.raises(SystemExit):
            main()

        assert "Traceback" in capsys.readouterr().err

    def test_cli_exits_error_when_deletion_fails(self, tmp_path, monkeypatch, capsys):
        """A file that cannot be deleted yields EXIT_ERROR and is listed."""
        (tmp_path / "locked.txt").touch()
        monkeypatch.setattr(sys, "argv", ["ap-empty-directory", str(tmp_path)])

        with patch("os.remove", side_effect=PermissionError("denied")):
            with pytest.raises(SystemExit) as exc_info:
                main()

        assert exc_info.value.code == EXIT_ERROR
        assert "locked.txt" in capsys.readouterr().err

    def test_cli_invalid_regex(self, tmp_path, monkeypatch, capsys):
        """An invalid --exclude-regex exits with an error."""
        monkeypatch.setattr(
            sys, "argv", ["ap-empty-directory", str(tmp_path), "-e", "["]
        )

        with pytest.raises(SystemExit) as exc_info:
            main()

        assert exc_info.value.code == EXIT_ERROR
        assert "Error:" in capsys.readouterr().err

    def test_cli_missing_directory_argument(self, monkeypatch):
        """No positional directory is an argparse usage error."""
        monkeypatch.setattr(sys, "argv", ["ap-empty-directory"])

        with pytest.raises(SystemExit) as exc_info:
            main()

        assert exc_info.value.code == 2

    def test_cli_log_file(self, tmp_path, monkeypatch):
        """--log-file writes log output to the file."""
        target = tmp_path / "work"
        target.mkdir()
        log_file = tmp_path / "out.log"
        monkeypatch.setattr(
            sys,
            "argv",
            ["ap-empty-directory", str(target), "-d", "--log-file", str(log_file)],
        )

        with pytest.raises(SystemExit):
            main()

        import logging

        for h in list(logging.getLogger("ap_empty_directory").handlers):
            h.close()
        assert "delete_files_in_directory" in log_file.read_text(encoding="utf-8")

    def test_cli_log_file_unwritable(self, tmp_path, monkeypatch, capsys):
        """--log-file in a missing directory exits with Error:, no traceback."""
        target = tmp_path / "work"
        target.mkdir()
        bad = tmp_path / "missing" / "out.log"
        monkeypatch.setattr(
            sys, "argv", ["ap-empty-directory", str(target), "--log-file", str(bad)]
        )

        with pytest.raises(SystemExit) as exc_info:
            main()

        assert exc_info.value.code == EXIT_ERROR
        assert "Error:" in capsys.readouterr().err
