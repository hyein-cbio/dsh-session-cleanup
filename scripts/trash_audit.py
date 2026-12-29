"""Evidence for the opt-in macOS PTY audit. No desktop APIs or mutations."""

import os
from pathlib import Path
import stat


def snapshot(paths: list[Path]) -> dict[Path, tuple[int, int]]:
    result = {}
    for path in paths:
        st = path.lstat()
        if not stat.S_ISDIR(st.st_mode) or path.resolve() != path:
            raise ValueError(f"not a canonical directory: {path}")
        result[path] = (st.st_dev, st.st_ino)
    if not paths or len(set(result.values())) != len(paths):
        raise ValueError("expected nonempty distinct session directories")
    return result


def receipt(before: dict, roots: list[Path]) -> tuple[str, str]:
    """Only a missing source AND the same directory in Trash count as a move."""
    if not before:
        return "FAIL", "no source identities"
    pending = set(before.values())
    found = []
    errors = []
    for path in before:
        try:
            path.lstat()
        except FileNotFoundError:
            continue
        except OSError as exc:
            return "BLOCKED", str(exc)
        return "FAIL", f"source still present: {path}"
    for root in roots:
        try:
            st = root.lstat()
        except FileNotFoundError:
            continue
        except OSError as exc:
            errors.append(str(exc))
            continue
        if not stat.S_ISDIR(st.st_mode):
            return "FAIL", f"unsafe Trash root: {root}"
        try:
            for entry in root.iterdir():
                st = entry.lstat()
                key = (st.st_dev, st.st_ino)
                if key in pending and stat.S_ISDIR(st.st_mode):
                    pending.remove(key)
                    found.append(f"{key} in {root}")
                    if not pending:
                        return "PASS", "; ".join(found)
        except OSError as exc:
            errors.append(str(exc))
    if errors:
        return "BLOCKED", "; ".join(errors)
    return "FAIL", f"missing identities: {sorted(pending)}"


def vm_roots(home: str, account: Path) -> list[Path]:
    """Require explicit disposable-VM consent; HOME alone cannot isolate Finder."""
    live = Path(home)
    vm = account / ".Trash"
    if not (
        os.environ.get("DSH_COMPAT_DISPOSABLE_VM") == "YES"
        and os.environ.get("DSH_COMPAT_VM_TRASH") == str(vm)
        and live == Path(os.environ["HOME"]).resolve()
        and live.parent.parent == Path("/private/tmp")
        and live.parent.name.startswith("dsh-audit.")
        and live.name == "live" and live != account
        and live.stat().st_dev == account.stat().st_dev
        and not (live / ".Trash").is_symlink() and not vm.is_symlink()
    ):
        raise SystemExit("refuse audit outside disposable VM layout")
    return [live / ".Trash", vm]
