## 📦 只有一个文件，下载它就行

**`Snipaste-2.11.3-Pro-Portable-v2.zip`**（32.6 MB）

> 早期版本曾单独发布 `SnipasteKeygen.exe`（命令行版，双击闪退）和
> `Snipaste-2.11.3-x64-patched.exe`（单文件，脱离依赖目录报找不到 quazip.dll / HOEDOWN.dll）。
> **这两个文件已下架** —— 它们正是 issue #1 里所有报错的根源。

---

## 三步用上（2 分钟）

### ① 解压

下载 zip → **右键 → 解压到当前文件夹**。

得到文件夹 `Snipaste-2.11.3-Pro-OneClick`，内含 96 个文件：
主程序 + 23 个根目录依赖 DLL + 17 个插件 DLL + GUI 注册机 + 一键脚本 + 说明。

> ⚠️ **不要只把 `Snipaste.exe` 拷出来单独运行** —— 它依赖同目录 23 个 DLL 和 `plugins` 子目录
> （`quazip.dll`、`hoedown.dll`、`Qt6*.dll`…），单独拷走必然报「找不到 xxx.dll」。

### ② 生成授权码

双击 **`一键激活.bat`**，它会拉起图形版注册机。

在注册机窗口里：

1. 点【**① 生成授权码**】→ 出现绿色 `✅ 生成成功（validate = 0 OK）`
2. 点【**② 复制到剪贴板**】
3. 关掉窗口

> 新版注册机是 **GUI 窗口**，不会像旧版那样黑窗一闪就没。

### ③ 激活

1. 屏幕**右下角托盘区**找 Snipaste 图标（蓝色小方块，可能藏在 `^` 里）
2. **右键** → 【**解锁专业版**】
3. 弹窗**左下角** → 【**离线激活**】
4. 大输入框里 **Ctrl+V** 粘贴 → 点右下【**激活**】

成功显示：

```
Snipaste 2 专业版已激活 ❤
授权给: YG
个人版 (3 设备)
```

5. 右键托盘 → 退出 → 再打开一次。托盘显示「**专业版**」即完成。

---

## issue #1 两个报错，现在怎么样了

| 报错 | 原因 | 现状 |
|---|---|---|
| `找不到 quzip.dll` / `HOEDOWN.dll` | 单独下载并运行了 `patched.exe` 单文件，缺同目录依赖 DLL | ✅ 单文件已下架。整包解压后所有 DLL 在位，实测启动 0 报错 |
| `SnipasteKeygen.exe` 双击闪退 | 旧版是命令行程序，跑完自动关窗（授权码其实已生成） | ✅ 换成 GUI 版，窗口常驻，点按钮操作，实测 `validate = 0` |

详细图文说明见包内 **`使用说明-必读.md`**。

---

## 包里有什么

```
Snipaste-2.11.3-Pro-OneClick/
├── 一键激活.bat            ← 双击这个（推荐）
├── 使用说明-必读.md         ← 两个坑的对照表 + FAQ
├── 用户使用手册.md          ← 完整图文流程
├── Snipaste.exe            ← 已打补丁的主程序
├── Snipaste.exe.orig       ← 官方原版备份（改回即还原）
├── SnipasteKeygen.exe      ← GUI 图形版注册机
├── (23 个根目录 DLL: Qt6*.dll / quazip.dll / hoedown.dll / ...)
└── (plugins 子目录: iconengines / imageformats / platforms / styles 等 17 个 DLL)
```

---

## 本版质量验证（逐项实测）

- 解压后 96 个文件，12 个关键 DLL 全部在位
- 全新环境启动 `Snipaste.exe`：进程存活，**0 个错误弹窗**
- GUI 注册机 `--selftest`：`validate = 0`、379 字符、base64 可解码、结构 `0X-` 正确
- `patch/patch_2113.py` 产出与发布版 `Snipaste.exe` **逐字节一致（0 字节差异）**
- `一键激活.bat` 纯 ASCII，cmd 下无中文乱码/命令粘连

---

## 技术要点

- 补丁点：VA `0x14024B880`（file off `0x24AC80`），`0F B6 D8` → `B3 01 90`（验签恒真）
- 授权码结构：`0` + 校验字符 + `-` + Base64(sig + XOR(gzip(JSON), sig))
- Ed25519 纯 Python 实现，通过 RFC 8032 测试向量校验
- 授权码绑定本机（MachineGuid + 工作组），换机器重跑注册机即可
- 注册机源码：`keygen/kg_gui.py`（GUI 外壳）、`keygen/kg_standalone.py`（算法本体）
- 补丁器：`patch/patch_2113.py`（特征码定位，自动备份，幂等）

---

仅供本地授权环境下的兼容性研究，商用请购买正版：https://zh.snipaste.com
