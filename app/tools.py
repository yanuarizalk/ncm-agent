import os
import subprocess
from typing import Any


def list_directory_files(directory_path: str) -> dict[str, Any]:
    """Recursively lists all file paths in the specified project directory.
    This helps the agent understand the directory structure of the repository.
    It ignores common noise directories like .git, .venv, __pycache__, .pytest_cache, node_modules.

    Args:
        directory_path: The absolute path of the directory to scan.

    Returns:
        A dictionary with 'status' (success/error) and 'files' (list of relative file paths).
    """
    if not os.path.exists(directory_path):
        return {"status": "error", "message": f"Directory not found: {directory_path}"}
    if not os.path.isdir(directory_path):
        return {
            "status": "error",
            "message": f"Path is not a directory: {directory_path}",
        }

    ignored_dirs = {
        ".git",
        ".venv",
        "__pycache__",
        ".pytest_cache",
        "node_modules",
        ".gemini",
        ".idea",
        "dist",
        "build",
    }
    file_list = []

    for root, dirs, files in os.walk(directory_path):
        # Filter out ignored directories in-place
        dirs[:] = [d for d in dirs if d not in ignored_dirs]

        for file in files:
            full_path = os.path.join(root, file)
            rel_path = os.path.relpath(full_path, directory_path)
            file_list.append(rel_path)

    return {"status": "success", "files": sorted(file_list)}


def read_file_content(file_path: str) -> dict[str, Any]:
    """Reads the text content of a specific file in the repository.

    Args:
        file_path: The absolute path to the file to read.

    Returns:
        A dictionary with 'status' (success/error) and 'content' of the file.
    """
    if not os.path.exists(file_path):
        return {"status": "error", "message": f"File not found: {file_path}"}
    if not os.path.isfile(file_path):
        return {"status": "error", "message": f"Path is not a file: {file_path}"}

    try:
        # Check size to avoid reading massive binary files
        size = os.path.getsize(file_path)
        if size > 10 * 1024 * 1024:  # > 10MB
            return {"status": "error", "message": "File is too large to read (>10MB)."}

        with open(file_path, encoding="utf-8", errors="ignore") as f:
            content = f.read()
        return {"status": "success", "content": content}
    except Exception as e:
        return {"status": "error", "message": f"Error reading file: {e!s}"}


def write_file_content(file_path: str, content: str) -> dict[str, Any]:
    """Writes or overwrites text content to a specific file path.
    Useful for saving generated NCM documents, SQL scripts, or schema files.

    Args:
        file_path: The absolute path to write the content to.
        content: The text content to write.

    Returns:
        A dictionary with 'status' (success/error) and 'file_path'.
    """
    try:
        os.makedirs(os.path.dirname(file_path), exist_ok=True)
        with open(file_path, "w", encoding="utf-8") as f:
            f.write(content)
        return {"status": "success", "file_path": file_path}
    except Exception as e:
        return {"status": "error", "message": f"Error writing file: {e!s}"}


def compile_dot_to_png(dot_source: str, output_path: str) -> dict[str, Any]:
    """Compiles Graphviz DOT language source code into a PNG image file.
    Use this tool to generate the Architecture Diagram and Entity Relationship Diagram (ERD).

    Args:
        dot_source: The Graphviz DOT source code to compile.
        output_path: The absolute path where the output PNG file should be saved.

    Returns:
        A dictionary with 'status' (success/error) and 'output_path' or error 'message'.
    """
    try:
        os.makedirs(os.path.dirname(output_path), exist_ok=True)
        # We can pass the dot source via stdin to the dot executable
        process = subprocess.Popen(
            ["dot", "-Tpng", "-o", output_path],
            stdin=subprocess.PIPE,
            stdout=subprocess.PIPE,
            stderr=subprocess.PIPE,
            text=True,
        )
        _, stderr = process.communicate(input=dot_source)
        if process.returncode != 0:
            return {"status": "error", "message": f"Graphviz compile error: {stderr}"}
        return {"status": "success", "output_path": output_path}
    except Exception as e:
        return {"status": "error", "message": f"Error compiling DOT to PNG: {e!s}"}
