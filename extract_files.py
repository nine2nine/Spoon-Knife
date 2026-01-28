#!/usr/bin/env python3
"""
extract_files.py — Extract files from all folders into a flat output directory.

Collects files from a source directory tree and copies them into a single
flat output folder, ready for indexing in a Claude Project.

Features:
  - Recursively walks all subdirectories
  - Skips hidden directories (e.g. .git) and common non-essential folders
  - Handles filename collisions by prepending the relative path
  - Supports filtering by file extension
  - Generates a manifest (file_manifest.txt) listing every extracted file
    with its original path, useful as a project-knowledge reference

Usage:
  python extract_files.py [OPTIONS]

Examples:
  # Extract all files from current directory
  python extract_files.py

  # Extract only .py and .md files from a specific directory
  python extract_files.py --source /path/to/project --extensions .py .md

  # Extract into a custom output folder, including hidden dirs
  python extract_files.py --output my_index --include-hidden
"""

import argparse
import os
import shutil
import sys

# Directories to always skip (in addition to hidden dirs)
DEFAULT_SKIP_DIRS = {
    "node_modules",
    "__pycache__",
    ".git",
    ".svn",
    ".hg",
    "venv",
    ".venv",
    "env",
    ".env",
    "dist",
    "build",
    ".tox",
    ".mypy_cache",
    ".pytest_cache",
    ".next",
    ".nuxt",
    "vendor",
    "target",
}

# Binary / non-text extensions to skip by default
DEFAULT_SKIP_EXTENSIONS = {
    ".png", ".jpg", ".jpeg", ".gif", ".bmp", ".ico", ".svg",
    ".mp3", ".mp4", ".wav", ".avi", ".mov",
    ".zip", ".tar", ".gz", ".bz2", ".7z", ".rar",
    ".exe", ".dll", ".so", ".dylib", ".o", ".a",
    ".woff", ".woff2", ".ttf", ".eot",
    ".pyc", ".pyo", ".class",
    ".pdf", ".doc", ".docx", ".xls", ".xlsx",
    ".db", ".sqlite", ".sqlite3",
}


def should_skip_dir(dirname, include_hidden):
    """Return True if a directory should be skipped during traversal."""
    if dirname in DEFAULT_SKIP_DIRS:
        return True
    if not include_hidden and dirname.startswith("."):
        return True
    return False


def should_include_file(filepath, allowed_extensions, skip_binary):
    """Return True if a file should be included in the extraction."""
    _, ext = os.path.splitext(filepath)
    ext = ext.lower()

    if skip_binary and ext in DEFAULT_SKIP_EXTENSIONS:
        return False

    if allowed_extensions:
        return ext in allowed_extensions

    return True


def make_flat_name(relpath):
    """Convert a relative path into a flat filename safe for a single directory.

    Example: 'src/utils/helpers.py' -> 'src__utils__helpers.py'
    """
    return relpath.replace(os.sep, "__")


def extract_files(source, output, extensions, include_hidden, skip_binary, dry_run):
    """Walk the source tree, copy matching files to the output directory."""
    source = os.path.abspath(source)
    output = os.path.abspath(output)

    if not os.path.isdir(source):
        print(f"Error: source directory '{source}' does not exist.", file=sys.stderr)
        sys.exit(1)

    # Normalise extensions
    allowed_extensions = None
    if extensions:
        allowed_extensions = {e if e.startswith(".") else f".{e}" for e in extensions}

    if not dry_run:
        os.makedirs(output, exist_ok=True)

    manifest_lines = []
    copied = 0
    skipped = 0

    for dirpath, dirnames, filenames in os.walk(source):
        # Filter out directories we want to skip (in-place so os.walk respects it)
        dirnames[:] = [
            d for d in dirnames
            if not should_skip_dir(d, include_hidden)
            and os.path.abspath(os.path.join(dirpath, d)) != output
        ]

        for filename in sorted(filenames):
            filepath = os.path.join(dirpath, filename)
            relpath = os.path.relpath(filepath, source)

            if not should_include_file(filepath, allowed_extensions, skip_binary):
                skipped += 1
                continue

            flat_name = make_flat_name(relpath)
            dest = os.path.join(output, flat_name)

            manifest_lines.append(f"{flat_name}  <-  {relpath}")

            if dry_run:
                print(f"[dry-run] {relpath} -> {flat_name}")
            else:
                shutil.copy2(filepath, dest)

            copied += 1

    # Write the manifest file
    if not dry_run and manifest_lines:
        manifest_path = os.path.join(output, "file_manifest.txt")
        with open(manifest_path, "w", encoding="utf-8") as f:
            f.write("# File Manifest — extracted for Claude Project indexing\n")
            f.write(f"# Source: {source}\n")
            f.write(f"# Total files: {copied}\n\n")
            for line in manifest_lines:
                f.write(line + "\n")

    return copied, skipped


def main():
    parser = argparse.ArgumentParser(
        description="Extract files from nested folders into a flat directory for Claude Project indexing."
    )
    parser.add_argument(
        "--source", "-s",
        default=".",
        help="Root directory to extract files from (default: current directory)",
    )
    parser.add_argument(
        "--output", "-o",
        default="extracted_files",
        help="Output directory for extracted files (default: ./extracted_files)",
    )
    parser.add_argument(
        "--extensions", "-e",
        nargs="+",
        default=None,
        help="Only include files with these extensions (e.g. .py .md .ts)",
    )
    parser.add_argument(
        "--include-hidden",
        action="store_true",
        help="Include hidden directories (dotfiles/dotfolders) in traversal",
    )
    parser.add_argument(
        "--include-binary",
        action="store_true",
        help="Include binary and media files (images, archives, etc.)",
    )
    parser.add_argument(
        "--dry-run", "-n",
        action="store_true",
        help="Show what would be extracted without copying files",
    )

    args = parser.parse_args()

    print(f"Source:     {os.path.abspath(args.source)}")
    print(f"Output:     {os.path.abspath(args.output)}")
    if args.extensions:
        print(f"Extensions: {', '.join(args.extensions)}")
    if args.dry_run:
        print("Mode:       DRY RUN\n")
    else:
        print()

    copied, skipped = extract_files(
        source=args.source,
        output=args.output,
        extensions=args.extensions,
        include_hidden=args.include_hidden,
        skip_binary=not args.include_binary,
        dry_run=args.dry_run,
    )

    print(f"\nDone. {copied} file(s) extracted, {skipped} skipped.")
    if not args.dry_run and copied > 0:
        print(f"Manifest written to {os.path.abspath(args.output)}/file_manifest.txt")


if __name__ == "__main__":
    main()
