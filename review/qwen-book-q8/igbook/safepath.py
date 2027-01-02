"""Yol guvenligi: traversal, mutlak yol, symlink, ZIP uye adi, zip bombasi."""
import os
import re
BACKSLASH = chr(92)
NUL = chr(0)
SAFE_NAME = re.compile(r"^[A-Za-z0-9][A-Za-z0-9._/-]{0,240}$")
DRIVE = re.compile(r"^[A-Za-z]:")
def normalize(rel):
    return rel.replace(BACKSLASH, "/")
def check_relative_path(rel):
    if not isinstance(rel, str) or not rel:
        return ["PATH_EMPTY"]
    n = normalize(rel)
    out = []
    if n.startswith("/") or DRIVE.match(n):
        out.append("PATH_ABSOLUTE")
    if ".." in n.split("/"):
        out.append("PATH_TRAVERSAL")
    if NUL in n:
        out.append("PATH_NULL_BYTE")
    if not SAFE_NAME.match(n):
        out.append("PATH_UNSAFE_CHARS")
    if n.endswith("/"):
        out.append("PATH_NOT_A_FILE")
    return sorted(set(out))
def resolve_inside(root, rel):
    reasons = check_relative_path(rel)
    if reasons:
        return None, reasons
    rr = os.path.realpath(root)
    joined = os.path.join(rr, normalize(rel))
    if os.path.islink(joined):
        return None, ["PATH_SYMLINK_REFUSED"]
    target = os.path.realpath(joined)
    if target != rr and not target.startswith(rr + os.sep):
        return None, ["PATH_ESCAPE_ROOT"]
    return target, []
def check_zip_member(name):
    if not isinstance(name, str) or not name:
        return ["ZIP_MEMBER_EMPTY"]
    n = normalize(name)
    out = []
    if n.startswith("/") or DRIVE.match(n):
        out.append("ZIP_PATH_ABSOLUTE")
    if ".." in n.split("/"):
        out.append("ZIP_PATH_TRAVERSAL")
    if NUL in n:
        out.append("ZIP_NULL_BYTE")
    if len(n.split("/")) > 24 or len(n) > 240:
        out.append("ZIP_PATH_TOO_DEEP")
    return sorted(set(out))
def zip_bomb_reasons(infos, max_total=64 << 20, max_entry=32 << 20, max_ratio=200, max_members=4000):
    """Arsiv ACMADAN beyan edilen boyutlardan karar verilir."""
    out = []
    if len(infos) > max_members:
        out.append("ZIP_TOO_MANY_MEMBERS")
    if sum(i.file_size for i in infos) > max_total:
        out.append("ZIP_TOTAL_UNCOMPRESSED_TOO_LARGE")
    for i in infos:
        if i.file_size > max_entry:
            out.append("ZIP_ENTRY_TOO_LARGE")
        if i.file_size / max(1, i.compress_size) > max_ratio and i.file_size > (1 << 20):
            out.append("ZIP_COMPRESSION_RATIO_SUSPECT")
    return sorted(set(out))
