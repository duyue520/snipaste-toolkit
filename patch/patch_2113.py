# -*- coding: utf-8 -*-
r"""Snipaste 2.11.3 x64 验签补丁（特征码定位, 唯一命中, 自动备份）

用法:
    python patch_2113.py <path\to\Snipaste.exe>
    python patch_2113.py            (自动在同目录/上级目录找 Snipaste.exe)

依赖: pip install pefile

定位目标(按官方 2.11.3 x64 逆向定位, 见 docs/analysis.md):
  VA 0x14024B880
  0F B6 D8          movzx ebx, al      ; call sub_140250020 (Ed25519 verify) 返回值
  4C 89 6C 24 48    mov [rsp+48], r13  ; 注意: 官方包存 r13, 帖子样本存 rbp
  48 8D 05          lea rax, ...
改写: B3 01 90  (mov bl,1 ; nop) -> 验签恒真
"""
import os
import shutil
import sys

try:
    import pefile
except ImportError:
    sys.exit("[-] 缺少 pefile，请先运行: pip install pefile")

PATTERN = bytes.fromhex("0FB6D84C896C2448488D05")
REPL = b"\xB3\x01\x90"
# 已打过补丁后的字节形态（用于幂等检测）
PATCHED_SIG = bytes.fromhex("B30190" + "4C896C2448488D05")
PATCH_OFFSET = 0x24AC80  # 已知固定偏移，作为兜底校验

CANDIDATES = [
    r"Snipaste.exe",
    r"Snipaste-2.11.3-x64\Snipaste.exe",
    r"Snipaste-2.11.3-Pro\Snipaste.exe",
    r"Snipaste-2.11.3-Pro-OneClick\Snipaste.exe",
]


def resolve_exe(argv):
    if len(argv) > 1:
        p = argv[1]
        if not os.path.isfile(p):
            sys.exit("[-] 文件不存在: %s" % p)
        return os.path.abspath(p)
    here = os.path.dirname(os.path.abspath(__file__))
    for rel in CANDIDATES:
        for base in (here, os.path.dirname(here)):
            p = os.path.join(base, rel)
            if os.path.isfile(p):
                return p
    sys.exit('[-] 未找到 Snipaste.exe。请显式传入路径:\n'
             '    python patch_2113.py "D:\\path\\to\\Snipaste.exe"')


def safe_replace(tmp, target):
    """替换目标文件。

    策略：先尝试原地替换；失败则把结果留在 *.patched 并提示用户手动改名。
    这样在任何环境（文件锁 / 沙箱 / 只读卷）下都不会抛栈。
    """
    try:
        os.replace(tmp, target)
        print("[+] 已原地替换: %s" % target)
        return True
    except Exception as e:
        print("[!] 原地替换失败(%s: %s)" % (type(e).__name__, e))

    alt = target + ".patched"
    try:
        if os.path.exists(alt):
            os.remove(alt)
        shutil.move(tmp, alt)
        print("[+] 补丁结果已写出: %s" % alt)
        print("[*] 使用方法（二选一）：")
        print("      a) 关闭 Snipaste 后，把 %s 改名为 Snipaste.exe"
              % os.path.basename(alt))
        print("      b) 或直接运行该文件（它已是补丁版）")
        return False
    except Exception as e:
        print("[!] 连副本都写不出: %s" % e)
        print("[!] 请关闭 Snipaste / 检查权限后重试")
        return False


def main():
    exe = resolve_exe(sys.argv)
    print("[*] target: %s" % exe)

    with open(exe, "rb") as f:
        data = f.read()

    # 1) 幂等检测：已经是补丁态就直接退出
    if PATCHED_SIG in data:
        print("[=] 已经是补丁状态（检测到 B3 01 90），无需重复处理。")
        return 0

    pe = pefile.PE(exe, fast_load=True)
    base = pe.OPTIONAL_HEADER.ImageBase
    secs = [(base + s.VirtualAddress, s.Misc_VirtualSize,
             s.PointerToRawData, s.SizeOfRawData) for s in pe.sections]

    def off2va(off):
        for va, vs, pr, sr in secs:
            if pr <= off < pr + sr:
                return va + (off - pr)
        return 0

    hits, i = [], data.find(PATTERN)
    while i != -1:
        hits.append(i)
        i = data.find(PATTERN, i + 1)

    print("[*] pattern hits: %d" % len(hits))

    if not hits:
        # 兜底：按已知偏移核对
        if len(data) > PATCH_OFFSET + 8:
            cur = data[PATCH_OFFSET:PATCH_OFFSET + 3]
            print("[*] known offset 0x%X bytes: %s" % (PATCH_OFFSET, cur.hex()))
        sys.exit("[-] 特征码未命中: 样本不是官方 2.11.3 x64, 或该版本指令布局有变。\n"
                 "    重新定位方法见 docs/analysis.md")

    if len(hits) > 1:
        print("[!] 多处命中，将逐一补丁:")
        for o in hits:
            print("    off 0x%X  VA 0x%X" % (o, off2va(o)))

    bak = exe + ".orig"
    if not os.path.exists(bak):
        try:
            shutil.copy2(exe, bak)
            print("[*] backup -> %s" % bak)
        except Exception as e:
            print("[!] 备份失败（继续）: %s" % e)
    else:
        print("[*] backup already exists -> %s" % bak)

    buf = bytearray(data)
    for o in hits:
        buf[o:o + 3] = REPL
        print("[+] patched off 0x%X  VA 0x%X: 0FB6D8 -> B30190" % (o, off2va(o)))

    tmp = exe + ".new"
    try:
        with open(tmp, "wb") as f:
            f.write(bytes(buf))
    except OSError as e:
        sys.exit("[-] 无法写出临时文件: %s" % e)

    ok = safe_replace(tmp, exe)
    print("[+] done" if ok else "[!] 未完成原地替换（见上方提示）")
    return 0 if ok else 2


if __name__ == "__main__":
    sys.exit(main())
