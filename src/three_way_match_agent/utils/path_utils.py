from pathlib import Path
from typing import Union


class PathSecurityError(Exception):
    pass


def validate_path(path: Path, base_dir: Path) -> Path:
    try:
        resolved_path = path.resolve(strict=True)
        resolved_base = base_dir.resolve(strict=True)
    except FileNotFoundError as e:
        raise PathSecurityError(f"Path does not exist: {e}") from e
    except OSError as e:
        raise PathSecurityError(f"Error resolving path: {e}") from e

    if not is_within_directory(resolved_path, resolved_base):
        raise PathSecurityError(
            f"Path traversal detected: '{resolved_path}' is outside base directory '{resolved_base}'"
        )

    return resolved_path


def resolve_and_validate(path: Union[str, Path], base_dir: Path) -> Path:
    if isinstance(path, str):
        path_obj = Path(path)
    else:
        path_obj = path

    if path_obj.is_absolute():
        resolved_path = path_obj
    else:
        resolved_path = (base_dir / path_obj).resolve()

    return validate_path(resolved_path, base_dir)


def safe_join(base: Path, *parts: str) -> Path:
    if not parts:
        return base.resolve()

    result = base
    for part in parts:
        if not part:
            continue

        part_path = Path(part)

        if part_path.is_absolute():
            raise PathSecurityError(f"Absolute path not allowed in safe_join: '{part}'")

        dangerous_patterns = ["..", "~"]
        for pattern in dangerous_patterns:
            if pattern in part.split(Path.sep) or part.startswith(pattern):
                raise PathSecurityError(f"Potentially dangerous path component detected: '{part}'")

        result = result / part

    resolved_result = result.resolve()
    validate_path(resolved_result, base)

    return resolved_result


def is_within_directory(path: Path, base_dir: Path) -> bool:
    try:
        resolved_path = path.resolve()
        resolved_base = base_dir.resolve()
    except (FileNotFoundError, OSError):
        return False

    try:
        resolved_path.relative_to(resolved_base)
        return True
    except ValueError:
        return False


def ensure_directory_exists(path: Path) -> None:
    if not path.exists():
        raise PathSecurityError(f"Directory does not exist: {path}")

    if not path.is_dir():
        raise PathSecurityError(f"Path is not a directory: {path}")
