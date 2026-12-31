# Everything 1.7.1 Responsive UI Patch

**原作者 / Original author: alinco**  
**自适应优化 / Responsive UI patch: Tengye（藤业）**

这是一个针对已合法安装的 Everything 1.7.1 的非官方界面自适应补丁，**不是 Everything 的重新发布版**。Everything 的原始设计、功能、代码和相关权利归原作者所有。此仓库只保存少量界面修改数据和补丁工具，不含原插件本体、授权文件或修改后的完整插件，也不涉及授权绕过。

## 修复内容

- 根据曲线全部控制点（含超出 0–1 的过冲点）与面板实际尺寸自动计算可视范围，防止曲线或控制点被面板边界裁切。
- 拖动控制点时暂时固定显示尺度，松开鼠标后重新适配。
- 降低原先较大的最小绘图区高度限制，小尺寸停靠窗口也能显示操作区域。
- 不修改原有曲线算法、曲线数值、预设、关键帧应用逻辑、授权或 AE 工程。

已在 Windows、AE 2025（CEP 12）及 Everything 1.7.1 上测试。实际 AE 面板中测试 220×180、300×260、385×357、580×520 四种大小，原曲线数值不变，控制点与 APPLY 按钮在视口范围内。补丁同时涵盖对应的现代和兼容版前端 JS 文件，均验证过原始与修复版 SHA-256；其他版本未测试，未知哈希会被拒绝。

## 使用方法（Windows）

1. 确保已合法安装 Everything 1.7.1，关闭 AE。
2. 下载本仓库的 patch.py 和 patch.json，放在同一目录。需要 Python 3.8 或更高版本。
3. 打开 PowerShell。若 Everything 安装在默认的 Program Files 目录，执行：

       py -3 patch.py check
       py -3 patch.py apply

   如遇文件写入权限错误，关闭该 PowerShell 并使用管理员身份重新打开后执行。此工具不会自动提权。若安装在其他目录，指定包含 assets 的扩展文件夹，例如：

       py -3 patch.py apply --root "D:\Adobe\CEP\extensions\com.everything"

4. 再次启动 AE，打开 Everything。此工具仅替换经过哈希验证的两个前端 JS 文件，安装前会在扩展根目录的 .tengye-responsive-1.7.1-backup 中保存原文件；不覆盖已有的备份。

如需恢复（关闭 AE 后）：

    py -3 patch.py restore

如果使用非默认目录，恢复时也添加同样的 --root 参数。补丁不会改变插件签名或授权设置；如果您的 CEP 环境拒绝加载修改过的扩展，请恢复原版，不要禁用安全机制。插件更新可能覆盖此修改，不要把本补丁强行用于其他版本。

---

## English

An **unofficial UI-responsiveness patch** for a legitimately installed copy of Everything 1.7.1. Everything was created by **alinco**; this patch is by **Tengye**. All rights in the original product belong to its original rights holders. This repository includes only small byte-splice edits and the patch utility, not the original extension, its full modified bundles, or any licensing files. It does not bypass licensing checks.

The fix automatically fits all Bézier control points, including overshoot, to the available panel height; freezes the scale during a drag to avoid jumping; then refits after release. It also reduces the unnecessarily large minimum drawing height. Curve values, presets, algorithms and keyframe application are unchanged.

Tested in the actual Windows AE 2025 CEP panel at 220×180, 300×260, 385×357 and 580×520. Both original and patched bundles are verified by SHA-256, including the compatible/legacy frontend; unsupported hashes are rejected before any file is modified.

Install with the original Everything 1.7.1 already installed. Close AE, then run with Python 3.8+:

    py -3 patch.py check
    py -3 patch.py apply

For a non-default path, append --root "D:\Adobe\CEP\extensions\com.everything". If writing to Program Files fails, rerun from an administrator PowerShell. Open AE again. To revert, close AE and run py -3 patch.py restore (append the same custom root if needed). Original verified files are saved under .tengye-responsive-1.7.1-backup. If a CEP environment rejects the modified extension's signature, restore the original and do not disable security mechanisms. This patch does not change any license or signature checks.
