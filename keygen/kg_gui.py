# -*- coding: utf-8 -*-
"""Snipaste 2.11.3 授权码生成器 — 图形界面版（双击即用，不闪退）

打包：
    pyinstaller --onefile --windowed --name SnipasteKeygen \
        --add-data "kg_standalone.py;." kg_gui.py
"""
import os
import sys
import traceback
import tkinter as tk
from tkinter import ttk, messagebox, scrolledtext

# 让 PyInstaller onefile 解包目录也能 import
try:
    BASE = os.path.dirname(os.path.abspath(__file__))
except NameError:
    BASE = os.getcwd()
if BASE not in sys.path:
    sys.path.insert(0, BASE)

import kg_standalone as KG


def out_dir() -> str:
    """license_code.txt 写到 exe 所在目录（打包后是 exe 旁边）"""
    if getattr(sys, "frozen", False):
        return os.path.dirname(sys.executable)
    return os.path.dirname(os.path.abspath(__file__))


class App:
    def __init__(self, root: tk.Tk):
        self.root = root
        root.title("Snipaste 2.11.3 授权码生成器")
        root.geometry("760x620")
        root.minsize(700, 560)

        style = ttk.Style()
        try:
            style.theme_use("vista")
        except tk.TclError:
            pass

        pad = {"padx": 10, "pady": 6}

        head = ttk.Label(
            root,
            text="点击【生成授权码】→ 点【复制】→ 去 Snipaste 托盘菜单「解锁专业版」→「离线激活」粘贴",
            font=("Microsoft YaHei UI", 10),
            wraplength=720,
            justify="left",
        )
        head.pack(anchor="w", **pad)

        form = ttk.LabelFrame(root, text="授权信息（不改就用默认值）")
        form.pack(fill="x", **pad)

        self.var_name = tk.StringVar(value="YG")
        self.var_email = tk.StringVar(value="yg@local.test")
        self.var_dev = tk.StringVar(value="3")
        self.var_years = tk.StringVar(value="10")

        rows = [
            ("姓名 / 昵称", self.var_name),
            ("邮箱", self.var_email),
            ("设备数", self.var_dev),
            ("有效年数", self.var_years),
        ]
        for i, (label, var) in enumerate(rows):
            ttk.Label(form, text=label).grid(row=i, column=0, sticky="w", padx=8, pady=4)
            ttk.Entry(form, textvariable=var, width=42).grid(
                row=i, column=1, sticky="w", padx=8, pady=4
            )
        form.columnconfigure(1, weight=1)

        btns = ttk.Frame(root)
        btns.pack(fill="x", **pad)

        self.btn_gen = ttk.Button(btns, text="① 生成授权码", command=self.generate)
        self.btn_gen.pack(side="left", padx=(0, 8))

        self.btn_copy = ttk.Button(
            btns, text="② 复制到剪贴板", command=self.copy_code, state="disabled"
        )
        self.btn_copy.pack(side="left", padx=(0, 8))

        self.btn_open = ttk.Button(
            btns, text="③ 打开 license_code.txt", command=self.open_file, state="disabled"
        )
        self.btn_open.pack(side="left")

        self.status = ttk.Label(root, text="等待生成…", font=("Microsoft YaHei UI", 10, "bold"))
        self.status.pack(anchor="w", **pad)

        self.txt = scrolledtext.ScrolledText(root, height=17, font=("Consolas", 9), wrap="char")
        self.txt.pack(fill="both", expand=True, **pad)

        self.code = ""
        self.license_path = ""

        foot = ttk.Label(
            root,
            text="授权码绑定本机（MachineGuid + 工作组）。换电脑后在新机器上重新生成即可。",
            font=("Microsoft YaHei UI", 9),
            foreground="#666666",
            wraplength=720,
            justify="left",
        )
        foot.pack(anchor="w", padx=10, pady=(0, 10))

    def generate(self):
        try:
            name = self.var_name.get().strip() or "YG"
            email = self.var_email.get().strip() or "yg@local.test"
            try:
                dev = int(self.var_dev.get().strip() or "3")
            except ValueError:
                dev = 3
            try:
                years = int(self.var_years.get().strip() or "10")
            except ValueError:
                years = 10

            code, js = KG.make_code(name, email, "SNIPASTE-KG-0001", dev, "Personal", years)
            rc = KG.emulate_client(code)

            self.code = code
            self.license_path = os.path.join(out_dir(), "license_code.txt")
            try:
                with open(self.license_path, "w", encoding="utf-8") as f:
                    f.write(code + "\n")
                wrote = True
            except Exception:
                wrote = False

            import json as _json
            self.txt.delete("1.0", "end")
            self.txt.insert("end", _json.dumps(js, ensure_ascii=False, indent=2))
            self.txt.insert("end", "\n\n===== 授权码（复制这一整段）=====\n")
            self.txt.insert("end", code)
            self.txt.insert("end", "\n\n")
            self.txt.insert("end", f"[模拟客户端 validate] = {rc} ({'OK' if rc == 0 else 'FAIL'})\n")
            if wrote:
                self.txt.insert("end", f"[*] 已保存到: {self.license_path}\n")

            if rc == 0:
                self.status.config(text="✅ 生成成功（validate = 0 OK），点【复制到剪贴板】", foreground="#1a7f37")
                self.btn_copy.config(state="normal")
                self.btn_open.config(state="normal" if wrote else "disabled")
            else:
                self.status.config(
                    text=f"⚠️ 生成失败：validate = {rc}（设备信息读取异常）", foreground="#b35900"
                )
                self.btn_copy.config(state="normal" if code else "disabled")
                self.btn_open.config(state="disabled")

        except Exception:
            self.status.config(text="❌ 生成出错", foreground="#c00000")
            messagebox.showerror("出错", traceback.format_exc())

    def copy_code(self):
        if not self.code:
            return
        try:
            self.root.clipboard_clear()
            self.root.clipboard_append(self.code)
            self.root.update()
            self.status.config(text="📋 已复制！去 Snipaste 粘贴激活", foreground="#1a7f37")
        except Exception:
            messagebox.showwarning("复制失败", "请手动在下方文本框里选中授权码后 Ctrl+C")

    def open_file(self):
        if self.license_path and os.path.exists(self.license_path):
            try:
                os.startfile(self.license_path)
            except Exception:
                messagebox.showinfo("文件位置", self.license_path)


def selftest():
    """命令行自检：生成授权码 + 校验 + 写文件，结果写到 selftest_result.txt（windowed 版无 stdout）"""
    report = []
    code = 1
    try:
        code_str, js = KG.make_code("YG", "yg@local.test", "SNIPASTE-KG-0001", 3, "Personal", 10)
        rc = KG.emulate_client(code_str)
        path = os.path.join(out_dir(), "license_code.txt")
        with open(path, "w", encoding="utf-8") as f:
            f.write(code_str + "\n")
        report.append("validate = %d" % rc)
        report.append("code_len = %d" % len(code_str))
        report.append("code_head = %s" % code_str[:28])
        report.append("structure_ok = %s" % (code_str.startswith("0") and code_str[2] == "-"))
        report.append("written = %s" % path)
        code = 0 if rc == 0 else 2
    except Exception:
        report.append(traceback.format_exc())
        code = 3
    try:
        with open(os.path.join(out_dir(), "selftest_result.txt"), "w", encoding="utf-8") as f:
            f.write("\n".join(report) + "\n")
    except Exception:
        pass
    return code


def main():
    if "--selftest" in sys.argv:
        raise SystemExit(selftest())
    try:
        root = tk.Tk()
        App(root)
        root.mainloop()
    except Exception:
        # 极端情况下弹个框，绝不静默退出
        try:
            import ctypes
            ctypes.windll.user32.MessageBoxW(0, traceback.format_exc(), "启动失败", 0x10)
        except Exception:
            pass
        raise


if __name__ == "__main__":
    main()
