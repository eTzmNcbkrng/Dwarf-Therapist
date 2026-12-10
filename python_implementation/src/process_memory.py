"""
Cross-platform process memory access for Dwarf Fortress.

Windows: kernel32 (OpenProcess / ReadProcessMemory), PE header for the base address.
Linux:   process_vm_readv (falls back to /proc/<pid>/mem), ELF header for pointer size.

This mirrors what the C++ Dwarf Therapist does (see src/dfinstancelinux.cpp):
  * the Linux process is called "dwarfort" (the kernel's `comm` name)
  * the Linux executable is not relocated, so layout addresses are used as-is (base 0)
  * the pointer size comes from the ELF class of /proc/<pid>/exe

Linux permissions: reading another process needs ptrace permission. If reads fail
with EPERM, either run as root, or lower kernel.yama.ptrace_scope
(see dist/ptrace_scope/README.md in the repository root).
"""

import ctypes
import hashlib
import logging
import os
import struct
import sys
from pathlib import Path
from typing import List, Optional, Tuple

import psutil

logger = logging.getLogger(__name__)

IS_WINDOWS = sys.platform.startswith("win")
IS_LINUX = sys.platform.startswith("linux")

# Windows access rights
PROCESS_VM_READ = 0x0010
PROCESS_VM_WRITE = 0x0020
PROCESS_VM_OPERATION = 0x0008
PROCESS_QUERY_INFORMATION = 0x0400


# --------------------------------------------------------------------------- #
# Process discovery
# --------------------------------------------------------------------------- #
def _is_df_process(name: str) -> bool:
    name = (name or "").lower()
    if IS_LINUX:
        # `comm` is truncated to 15 chars; DF's binary is "dwarfort".
        return name in ("dwarfort", "dwarffortress", "dwarf fortress")
    return "dwarf fortress" in name or name == "dwarffortress.exe"


def find_df_pids() -> List[int]:
    """Return PIDs of running Dwarf Fortress processes."""
    pids = []
    for proc in psutil.process_iter(["pid", "name"]):
        try:
            if _is_df_process(proc.info["name"]):
                pids.append(proc.info["pid"])
        except (psutil.NoSuchProcess, psutil.AccessDenied):
            continue
    return pids


def find_df_pid() -> Optional[int]:
    pids = find_df_pids()
    return pids[0] if pids else None


# --------------------------------------------------------------------------- #
# Memory reader
# --------------------------------------------------------------------------- #
class _IOVec(ctypes.Structure):
    _fields_ = [("iov_base", ctypes.c_void_p), ("iov_len", ctypes.c_size_t)]


class ProcessMemory:
    """Read memory of another process on Windows or Linux."""

    def __init__(self):
        self.pid: Optional[int] = None
        self.process_handle = None  # Windows handle, or the PID on Linux once open
        self._mem_file = None
        self._libc = None
        self._kernel32 = None
        if IS_WINDOWS:
            self._kernel32 = ctypes.windll.kernel32  # type: ignore[attr-defined]
        elif IS_LINUX:
            self._libc = ctypes.CDLL("libc.so.6", use_errno=True)
            self._libc.process_vm_readv.argtypes = [
                ctypes.c_int, ctypes.POINTER(_IOVec), ctypes.c_ulong,
                ctypes.POINTER(_IOVec), ctypes.c_ulong, ctypes.c_ulong,
            ]
            self._libc.process_vm_readv.restype = ctypes.c_ssize_t
        else:
            raise OSError(f"Unsupported platform: {sys.platform}")

    # -- lifecycle ---------------------------------------------------------- #
    def open(self, pid: int) -> bool:
        self.pid = pid
        if IS_WINDOWS:
            access = (PROCESS_VM_READ | PROCESS_VM_WRITE |
                      PROCESS_VM_OPERATION | PROCESS_QUERY_INFORMATION)
            self.process_handle = self._kernel32.OpenProcess(access, False, pid)
            if not self.process_handle:
                logger.error("OpenProcess failed, error %s", self._kernel32.GetLastError())
                return False
            return True

        # Linux: probe with a read of the ELF header so permission problems show up now.
        self.process_handle = pid
        try:
            self._mem_file = open(f"/proc/{pid}/mem", "rb", buffering=0)
        except OSError as e:
            logger.warning("Could not open /proc/%d/mem (%s); using process_vm_readv only", pid, e)
            self._mem_file = None
        if not os.path.exists(f"/proc/{pid}"):
            return False
        if not self._probe():
            logger.error(
                "Cannot read memory of PID %d. Run as root or lower kernel.yama.ptrace_scope "
                "(see dist/ptrace_scope/README.md).", pid)
            return False
        return True

    def _probe(self) -> bool:
        try:
            with open(f"/proc/{self.pid}/maps") as f:
                first = f.readline()
            start = int(first.split("-")[0], 16)
        except (OSError, ValueError):
            return False
        return len(self.read(start, 4)) == 4

    def close(self):
        if IS_WINDOWS and self.process_handle:
            self._kernel32.CloseHandle(self.process_handle)
        if self._mem_file:
            self._mem_file.close()
            self._mem_file = None
        self.process_handle = None

    # -- reading ------------------------------------------------------------ #
    def read(self, address: int, size: int) -> bytes:
        if not self.process_handle or size <= 0:
            return b""
        if IS_WINDOWS:
            buf = ctypes.create_string_buffer(size)
            n = ctypes.c_size_t()
            ok = self._kernel32.ReadProcessMemory(
                self.process_handle, ctypes.c_void_p(address), buf, size, ctypes.byref(n))
            return buf.raw[:n.value] if ok else b""

        buf = ctypes.create_string_buffer(size)
        local = _IOVec(ctypes.cast(buf, ctypes.c_void_p), size)
        remote = _IOVec(ctypes.c_void_p(address), size)
        n = self._libc.process_vm_readv(self.pid, ctypes.byref(local), 1,
                                        ctypes.byref(remote), 1, 0)
        if n > 0:
            return buf.raw[:n]
        if self._mem_file:  # fallback
            try:
                self._mem_file.seek(address)
                return self._mem_file.read(size) or b""
            except (OSError, OverflowError, ValueError):
                return b""
        return b""

    # -- executable info ---------------------------------------------------- #
    def get_executable_info(self) -> Optional[Tuple[int, int]]:
        """Return (base_addr_correction, pointer_size) for the open process.

        base_addr_correction is the value to ADD to layout-file addresses.
        """
        return _windows_pe_info(self) if IS_WINDOWS else _linux_elf_info(self.pid)


def _windows_pe_info(mem: "ProcessMemory") -> Optional[Tuple[int, int]]:
    from ctypes import wintypes
    psapi = ctypes.windll.psapi  # type: ignore[attr-defined]
    modules = (wintypes.HMODULE * 1024)()
    cb = wintypes.DWORD()
    if not psapi.EnumProcessModules(mem.process_handle, modules, ctypes.sizeof(modules), ctypes.byref(cb)):
        return None
    base = modules[0]
    dos = mem.read(base, 64)
    if len(dos) < 64 or dos[:2] != b"MZ":
        return None
    pe_off = struct.unpack("<I", dos[60:64])[0]
    pe = mem.read(base + pe_off, 24)
    if len(pe) < 24 or pe[:4] != b"PE\x00\x00":
        return None
    machine = struct.unpack("<H", pe[4:6])[0]
    if machine == 0x14C:
        return base - 0x400000, 4
    return base - 0x140000000, 8


def _linux_elf_info(pid: int) -> Optional[Tuple[int, int]]:
    """Pointer size from the ELF class; layout addresses are absolute, so correction is 0."""
    try:
        with open(f"/proc/{pid}/exe", "rb") as f:
            header = f.read(5)
    except OSError as e:
        logger.error("Cannot read /proc/%d/exe: %s", pid, e)
        return None
    if header[:4] != b"\x7fELF":
        return None
    return 0, (4 if header[4] == 1 else 8)


def executable_md5(pid: int) -> Optional[str]:
    """Checksum of the running executable as Dwarf Therapist's Linux layouts use it:
    the first 4 bytes (8 hex chars) of the MD5 of the executable."""
    try:
        h = hashlib.md5()
        with open(f"/proc/{pid}/exe", "rb") as f:
            for chunk in iter(lambda: f.read(1 << 20), b""):
                h.update(chunk)
        return h.hexdigest()[:8]
    except OSError:
        return None


# --------------------------------------------------------------------------- #
# Layouts
# --------------------------------------------------------------------------- #
def platform_layout_dir(repo_root: Path) -> Path:
    return repo_root / "share" / "memory_layouts" / ("windows" if IS_WINDOWS else "linux")


def default_layout_file(repo_root: Path, pid: Optional[int] = None) -> Optional[Path]:
    """Pick a memory layout .ini for the current platform.

    On Linux, if a PID is given, the layout whose checksum matches the running executable
    is preferred. Otherwise the newest layout (by file name) is returned.
    """
    layouts = sorted(platform_layout_dir(repo_root).glob("*.ini"), key=lambda p: p.name)
    if not layouts:
        return None
    if IS_LINUX and pid:
        md5 = executable_md5(pid)
        if md5:
            for ini in layouts:
                try:
                    text = ini.read_text(encoding="utf-8", errors="ignore").lower()
                except OSError:
                    continue
                if f"checksum=0x{md5}" in text:
                    logger.info("Layout matched by checksum: %s", ini.name)
                    return ini
            logger.warning("No layout matches executable checksum %s; using newest (%s)", md5, layouts[-1].name)
    return layouts[-1]
