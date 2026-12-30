# -*- coding: utf-8 -*-
"""BananaFileManager 3.5 bilingual engine (zh / en).
Pure-Chinese source strings from BFM 3.0 are translated at the final HTML / JSON
boundary in English mode, so data fields, file names, paths and JS logic stay intact.
"""
import re
import threading
import html as _htmlmod

_STATE = threading.local()

def system_lang():
    """Startup default language: BFM_LANG > settings.conf > LANG > zh."""
    v = (os.environ.get("BFM_LANG") or "").strip().lower() if "os" in globals() else ""
    if v.startswith("zh"):
        return "zh"
    if v.startswith("en"):
        return "en"
    v = ""
    try:
        with open("/data/banana/settings.conf", encoding="utf-8", errors="replace") as f:
            for line in f:
                line = line.strip()
                if line.startswith("language") and "=" in line:
                    v = line.split("=", 1)[1].strip().strip('"').lower()
    except OSError:
        pass
    if not v:
        import os as _os
        v = (_os.environ.get("LC_ALL") or _os.environ.get("LANG") or "").strip().lower()
    return "en" if v and not v.startswith("zh") else "zh"

import os
SYS_LANG = system_lang()

def set_lang(lang):
    _STATE.lang = "en" if lang == "en" else "zh"

def get_lang():
    return getattr(_STATE, "lang", SYS_LANG)

def has_cjk(s):
    if not s:
        return False
    for ch in s:
        if "\u4e00" <= ch <= "\u9fff":
            return True
    return False

EXACT = {
 "② 机内刮削": "② On-Device Scrape",
 "机内 banana-scrape 联网刮封面：已合并 SFC/PS 等别名目录，只刮所选范围并跳过已有封面": "On-device banana-scrape cover download: merges alias folders like SFC/PS, scrapes only the selected scope and skips existing covers",
 "提示：机内刮削只处理所选平台/游戏（自动合并 SFC、PS 等别名目录），跳过已有封面且不碰另一张卡；本地 Imgs 扁平封面由①匹配。": "Tip: on-device scrape only processes selected platforms/games (merges alias folders like SFC/PS), skips existing covers and never touches the other card; local flat Imgs covers are matched by stage 1.",
 "本地素材 ": "Local assets ",
 "机内刮削新增 ": "On-device scrape added ",
 "机内刮削不可用，已自动跳过。": "On-device scrape unavailable; skipped automatically.",
 "至少选择一个刮削阶段（本地匹配 / 机内刮削）": "Select at least one scrape stage (Local match / On-device scrape)",
 "机内刮削：所选范围没有机内原生平台可刮削的 ROM，已跳过": "On-device scrape: no native-platform ROMs in selected scope, skipped",
 "机内刮削：已启用 SFC/PS 等别名目录合并与所选范围精确暂存刮削，跳过已有封面": "On-device scrape: merged alias folders (SFC/PS etc.) and scoped staging enabled; existing covers skipped",
 "机内刮削封面已按所选范围写回（跳过已有封面与标题画面）": "On-device scrape covers written back within selected scope (existing covers & title screens skipped)",
 "机内刮削只产出封面；未选择「封面」类型或无 banana-scrape，跳过机内刮削": "On-device scrape only produces covers; cover slot not selected or banana-scrape missing, skipped",
 "机内刮削：已合并别名目录并限定在所选范围…": "On-device scrape: alias folders merged and scope limited to selection…",
 "正在停止机内刮削…": "Stopping on-device scrape…",
 '⚡ 智能调速：开': '⚡ Smart Pace: On',
  '⚡ 智能调速：关': '⚡ Smart Pace: Off',
 '智能调速：开启时按 TF 卡甜点位自动控速，防缓存打满掉速；关闭则不限速直接写入（便于对比测速）': 'Smart speed pacing: adapts to TF card sweet spot to avoid cache stalls; turn off for unthrottled writes',
 'USB 状态检测中…': 'Checking USB status...',
 '支持 Wi-Fi + USB 有线高速传输': 'Wi-Fi + USB wired high-speed transfer',
 'USB 切换中': 'Switching USB',
 '正在': '',
 '开启': 'Enable ',
 '关闭': 'Disable ',
 'USB 有线连接，请稍候（约 3~6 秒）…': ' USB network, please wait...',
 'USB 有线连接…': ' USB network...',
 'USB 有线已连接': 'USB Wired Connected',
 'USB 已开启': 'USB Enabled',
 '正在跳转到 USB 有线高速地址…': 'Switching to USB wired address...',
 'USB 已关闭': 'USB Disabled',
 'USB 有线已关闭，正在切回 Wi-Fi 无线地址…': 'USB disabled, switching back to Wi-Fi...',
 '正在关闭': 'Disabling ',
 '正在开启': 'Enabling ',
 'USB 有线已就绪（双轨同时在线）': 'USB wired ready (online alongside Wi-Fi)',
 'USB 有线未开启': 'USB wired is off',
 '⚡ USB 有线已连接': '⚡ USB Wired Connected',
 '📶 Wi-Fi 无线连接': '📶 Wi-Fi Connection',
 '高速有线直连模式（免 Wi-Fi · 电脑端零程序）': 'High-speed wired direct link (no Wi-Fi, no PC app)',
 '⚡ 一键切到 USB 有线高速通道': '⚡ Switch to USB wired',
 '开启 USB 有线直连': 'Enable USB wired direct',
 '关闭 USB（切回 Wi-Fi）': 'Turn off USB (back to Wi-Fi)',
 '关闭 USB': 'Turn off USB',
 '已复制 ✓': 'Copied ✓',
 '复制命令': 'Copy command',
 '复制地址': 'Copy IP',
 '复制端口': 'Copy port',
 '已开启': 'ON',
 '未监听': 'OFF',
 " 个": " items",
 " 张": "",
 " 秒": " sec",
 " 项": " items",
 "下载": "Download",
 "作者": "Author",
 "全选": "Select All",
 "全部": "All",
 "关闭": "Close",
 "删除": "Delete",
 "剪切": "Cut",
 "卡1": "Card 1",
 "卸载": "Uninstall",
 "反选": "Invert",
 "取消": "Cancel",
 "名称": "Name",
 "固定": "Fixed",
 "复制": "Copy",
 "大小": "Size",
 "字标": "Logo",
 "安装": "Install",
 "完成": "Done",
 "封面": "Cover",
 "就绪": "Ready",
 "布局": "Layout",
 "平台": "Platform",
 "底色": "Background",
 "恢复": "Restore",
 "打开": "Open",
 "搜索": "Search",
 "操作": "Actions",
 "暂无": "None",
 "替换": "Replace",
 "未知": "Unknown",
 "来源": "Source",
 "浅色": "Light",
 "深色": "Dark",
 "清除": "Clear",
 "游戏": "Games",
 "版本": "Version",
 "确定": "OK",
 "移动": "Move",
 "空闲": "Idle",
 "类型": "Type",
 "粘贴": "Paste",
 "编辑": "Edit",
 "配色": "Colors",
 "隐藏": "Hide",
 "魔改": "Mod",
 " 个。": " items.",
 " 个（": " items (",
 " 个）": " items)",
 " 个：": " items: ",
 " 但 ": ", but ",
 " 张图": " images",
 " 张）": " images)",
 " 等 ": " etc. ",
 " 项（": " items (",
 " 项）": " items)",
 "上传中": "Uploading",
 "不限时": "Unlimited",
 "个文件": " files",
 "全不选": "Deselect All",
 "删除 ": "Delete ",
 "卸载 ": "Uninstall ",
 "可安装": "Available",
 "可更新": "Updatable",
 "可补 ": "Can fetch ",
 "复制 ": "Copy ",
 "失败 ": " failed ",
 "将把 ": "Will move ",
 "已为 ": "Done for ",
 "已保存": "Saved",
 "已关闭": "Closed",
 "已创建": "Created",
 "已删除": "Deleted",
 "已取消": "Canceled",
 "已安装": "Installed",
 "已完整": "Complete",
 "已暂停": "Paused",
 "已结束": "Finished",
 "已继续": "Resumed",
 "已装 ": "Installed ",
 "已选 ": "Selected ",
 "异常：": "Error: ",
 "强调色": "Accent Color",
 "待传输": "Pending",
 "成功 ": "Success ",
 "排队中": "Queued",
 "整张卡": "Whole card",
 "无封面": "No Cover",
 "无预览": "No Preview",
 "最新 ": "Latest ",
 "有封面": "Has Cover",
 "未刷新": "Not Refreshed",
 "未勾选": "Unchecked",
 "未匹配": "Unmatched",
 "根目录": "Root",
 "正方形": "Square",
 "移动 ": "Move ",
 "缺封面": "Missing Cover",
 "耗时 ": "Elapsed ",
 "还有 ": "Remaining ",
 "进行中": "In Progress",
 "重命名": "Rename",
 "金手指": "Cheats",
 "长方形": "Rectangular",
 "（缺 ": " (missing ",
 "，图 ": ", images ",
 " 个主题": " themes",
 " 个文件": " files",
 " 个游戏": " games",
 " 个目录": " folders",
 " 整张卡": " whole card",
 " 项失败": " failed",
 " 项已选": " selected",
 "<1 秒": "<1 sec",
 "FC官方": "FC Official",
 "GB官方": "GB Official",
 "⇄ 反选": "⇄ Invert",
 "⏸ 暂停": "⏸ Pause",
 "▶ 继续": "▶ Resume",
 "☀ 浅色": "☀ Light",
 "☰ 列表": "☰ List",
 "✎ 编辑": "✎ Edit",
 "✕ 关闭": "✕ Close",
 "✕ 取消": "✕ Cancel",
 "⬇ 下载": "⬇ Download",
 "上传中 ": "Uploading ",
 "上传到：": "Upload to: ",
 "上传失败": "Upload Failed",
 "上传封面": "Upload Cover",
 "上传文件": "Upload Files",
 "上屏预览": "Top Screen Preview",
 "下屏预览": "Bottom Screen Preview",
 "下载文件": "Download File",
 "不用解压": "No Extract Needed",
 "不能删除": "Cannot Delete",
 "主题管理": "Theme Manager",
 "仅删封面": "Delete Cover Only",
 "修改时间": "Modified Time",
 "停止中…": "Stopping…",
 "停止失败": "Stop Failed",
 "入口文件": "Entry File",
 "全选当前": "Select Current",
 "全部完成": "All Done",
 "全部导入": "Import All",
 "全部平台": "All Platforms",
 "全部类型": "All Types",
 "内置默认": "Built-in Default",
 "写入中…": "Writing…",
 "写入失败": "Write Failed",
 "准备传输": "Preparing Transfer",
 "删掉了 ": "Deleted ",
 "删除失败": "Delete Failed",
 "刮削中…": "Scraping…",
 "刮削类型": "Scrape Types",
 "刮削阶段": "Scrape Stages",
 "刷新列表": "Refresh List",
 "剩余约 ": "Remaining ~",
 "剪贴板：": "Clipboard: ",
 "匹配封面": "Match Covers",
 "卡带标签": "Cartridge Label",
 "卸载失败": "Uninstall Failed",
 "卸载应用": "Uninstall App",
 "取消勾选": "Uncheck",
 "取消失败": "Cancel Failed",
 "取消选择": "Deselect",
 "只补封面": "Covers Only",
 "可补素材": "Assets to Fetch",
 "同名冲突": "Name Conflict",
 "启动失败": "Launch Failed",
 "商店任务": "Store Task",
 "商店管理": "Store Manager",
 "在线下载": "Online Download",
 "安装应用": "Install App",
 "实体卡带": "Cartridge Shell",
 "导入到：": "Import to: ",
 "导入失败": "Import Failed",
 "封面大小": "Cover Size",
 "尚未扫描": "Not Scanned Yet",
 "已保存 ": "Saved ",
 "已保存：": "Saved: ",
 "已删除 ": "Deleted ",
 "已剪切：": "Cut: ",
 "已勾选 ": "Checked ",
 "已卸载 ": "Uninstalled ",
 "已处理 ": "Processed ",
 "已复制 ": "Copied ",
 "已复制：": "Copied: ",
 "已完成 ": "Done ",
 "已完整 ": "Complete ",
 "已应用：": "Applied: ",
 "已开启（": "On (",
 "已用时 ": "Elapsed ",
 "已移动 ": "Moved ",
 "已索引 ": "Indexed ",
 "已跳过 ": "Skipped ",
 "已选中 ": "Selected ",
 "已重命名": "Renamed",
 "布局主题": "Layout Theme",
 "平均约 ": "Avg ~",
 "应用中…": "Applying…",
 "应用主题": "Apply Theme",
 "应用失败": "Apply Failed",
 "开始刮削": "Start Scraping",
 "恢复失败": "Restore Failed",
 "手动关闭": "Manual Off",
 "手动封面": "Manual Cover",
 "扫描失败": "Scan Failed",
 "搜索中…": "Searching…",
 "搜索失败": "Search Failed",
 "操作失败": "Operation Failed",
 "操作成功": "Operation Succeeded",
 "新名称:": "New name:",
 "更新应用": "Update App",
 "有封面 ": "Has Cover ",
 "服务器 ": "Server ",
 "未知错误": "Unknown Error",
 "本地导入": "Local Import",
 "本地应用": "Local Apps",
 "来源卡：": "Source Card: ",
 "检测中…": "Checking…",
 "模糊匹配": "Fuzzy Match",
 "正在复制": "Copying",
 "正在移动": "Moving",
 "清空当前": "Clear Current",
 "清除素材": "Clear Assets",
 "游戏管理": "Game Library",
 "稍后再说": "Later",
 "精确匹配": "Exact Match",
 "继续传输": "Resume Transfer",
 "缺封面 ": "Missing Cover ",
 "网络中断": "Network Disconnected",
 "读取中…": "Loading…",
 "读取失败": "Read Failed",
 "跳过这个": "Skip This",
 "选择导入": "Choose Import",
 "配色主题": "Color Theme",
 "重试完成": "Retry Done",
 "（去尾数": "(strip numbers",
 "（受限）": " (limited)",
 "（成功 ": " (succeeded ",
 "（搜索：": " (search: ",
 "（移除 ": " (removed ",
 "（解压 ": " (extracted ",
 "，保持 ": ", keep ",
 "，剩余 ": ", remaining ",
 "，失败 ": ", failed ",
 "，排队 ": ", queued ",
 "，跳过 ": ", skipped ",
 "；目标：": "; target: ",
 "🌙 深色": "🌙 Dark",
 "👁 预览": "👁 Preview",
 "💾 保存": "💾 Save",
 "📋 粘贴": "📋 Paste",
 " / 包含": " / contains",
 " · 游戏": " · Games",
 " … 等 ": " … etc. ",
 " 与天马 ": " and Pegasus ",
 " 个失败）": " failed)",
 " 个已暂停": " paused",
 " 个文件）": " files)",
 " 个（共 ": " items (total ",
 " 为候选，": " candidates, ",
 " 张素材图": " asset images",
 "(文件夹)": "(Folder)",
 "0.0 秒": "0.0 sec",
 "10 分钟": "10 min",
 "20 分钟": "20 min",
 "30 分钟": "30 min",
 "FC非官方": "FC Unofficial",
 "GBA官方": "GBA Official",
 "GBC官方": "GBC Official",
 "GB非官方": "GB Unofficial",
 "T1 精确": "T1 Exact",
 "T3 包含": "T3 Contains",
 "▦ 封面墙": "▦ Cover Wall",
 "✕ 失败：": "✕ Failed: ",
 "上传出错：": "Upload Error: ",
 "上传解析 ": "Upload Parsing ",
 "与文件一致": "Same as file",
 "仅列出前 ": "Only showing first ",
 "从掌机删除": "Delete from Handheld",
 "从菜单隐藏": "Hide from Menu",
 "传输完成：": "Transfer complete: ",
 "传输进行中": "Transfer in progress",
 "保存失败：": "Save failed: ",
 "候选待确认": "Candidate (confirm)",
 "停止失败：": "Stop failed: ",
 "全部平台 ": "All Platforms ",
 "关闭防休眠": "Turn Off Sleep Guard",
 "准备写入…": "Preparing…",
 "删除失败：": "Delete failed: ",
 "勾上这一项": "Check this item",
 "卡上已有 ": "Already on card ",
 "卸载失败：": "Uninstall failed: ",
 "取消失败：": "Cancel failed: ",
 "同名冲突 ": "Conflicts ",
 "启动失败：": "Launch failed: ",
 "导入失败：": "Import failed: ",
 "导入选中（": "Import Selected (",
 "已取消传输": "Transfer canceled",
 "已取消复制": "Copy canceled",
 "已取消移动": "Move canceled",
 "已经暂停了": "Already paused",
 "已选文件夹": "Folders Selected",
 "应用主题「": "Apply theme “",
 "应用失败：": "Apply failed: ",
 "恢复到菜单": "Restore to Menu",
 "恢复失败：": "Restore failed: ",
 "成功导入 ": "Imported ",
 "打开失败：": "Open failed: ",
 "打开文件夹": "Open Folder",
 "扫描失败：": "Scan failed: ",
 "掌机已有 ": "Already on handheld ",
 "掌机端关闭": "Turn Off on Handheld",
 "文件内容…": "File contents…",
 "新建文件夹": "New Folder",
 "新文件夹名": "New folder name",
 "无可补槽位": "No Missing Slots",
 "最大的在前": "Largest first",
 "最小的在前": "Smallest first",
 "最新的在前": "Newest first",
 "最旧的在前": "Oldest first",
 "未全部完成": "Not all completed",
 "未匹配封面": "Unmatched cover",
 "本页可补 ": "Missing on this page ",
 "检测失败：": "Check failed: ",
 "正在下载 ": "Downloading ",
 "正在保存…": "Saving…",
 "正在停止…": "Stopping…",
 "正在删除 ": "Deleting ",
 "正在取消…": "Canceling…",
 "正在处理…": "Processing…",
 "正在复制 ": "Copying ",
 "正在打包 ": "Packing ",
 "正在暂停…": "Pausing…",
 "正在移动 ": "Moving ",
 "正在读取…": "Reading…",
 "确定删除 ": "Confirm delete ",
 "确认取消？": "Confirm cancel?",
 "缺 ROM": "Missing ROM",
 "网页端关闭": "Turn Off on Web",
 "请求失败：": "Request failed: ",
 "读取失败：": "Read failed: ",
 "重试完成：": "Retry result: ",
 "需人工确认": "Needs Confirmation",
 "预览模式（": "Preview mode (",
 "（两卡的 ": " (both cards'",
 "，未识别 ": ", unrecognized ",
 "📁 文件夹": "📁 Folder",
 " + 封面 ": " + Cover ",
 " / 总计 ": " / Total ",
 " · 上传 ": " · Upload ",
 " · 可用 ": " · Free ",
 " · 失败 ": " · Failed ",
 " · 已应用": " · Applied",
 " · 文件 ": " · Files ",
 " · 最新 ": " · Latest ",
 " · 来源：": " · Source: ",
 " · 跳过 ": " · Skipped ",
 " → 最新 ": " → Latest ",
 " 个 ROM": " ROMs",
 " 个任务等着": " tasks queued",
 " 个文件到 ": " files to ",
 " 个文件失败": " files failed",
 " 个，可补 ": " items, can fetch ",
 " 个，失败 ": " items, failed ",
 " 原样即可，": " as-is,",
 " 张封面图。": " cover images.",
 " 张，失败 ": " images, failed ",
 " 张，跳过 ": " images, skipped ",
 " 项没做成（": " items failed (",
 " 项，失败：": " items, failed: ",
 " 项，用时 ": " items, took ",
 "%），还差 ": "%), still missing ",
 "</b> 个": "</b> items",
 "GBA非官方": "GBA Unofficial",
 "GBC非官方": "GBC Unofficial",
 "GB媒体资源": "GB Media",
 "T2 去尾数": "T2 Strip Numbers",
 "ZIP 下载": "ZIP Download",
 "⏳ 刮削中…": "⏳ Scraping…",
 "⏳ 排队中…": "⏳ Queued…",
 "⏸ 暂停上传": "⏸ Pause Upload",
 "⏹ 停止刮削": "⏹ Stop Scraping",
 "② 机内刮削": "② On-Device Scrape",
 "▶ 继续上传": "▶ Resume Upload",
 "☕ 防休眠 ": "☕ Sleep Guard ",
 "♻ 恢复默认": "♻ Restore Default",
 "⚠ 未能导入": "⚠ Failed to Import",
 "⚡ 自动刮削": "⚡ Auto Scrape",
 "✓ 已下载 ": "✓ Downloaded ",
 "✕ 取消上传": "✕ Cancel Upload",
 "✕ 取消下载": "✕ Cancel Download",
 "✕ 取消刷新": "✕ Cancel Refresh",
 "✕ 取消复制": "✕ Cancel Copy",
 "✕ 取消移动": "✕ Cancel Move",
 "⬆ 上传文件": "⬆ Upload Files",
 "⬆ 开始导入": "⬆ Start Import",
 "⬇ 下载安装": "⬇ Download & Install",
 "⬇ 安装中…": "⬇ Installing…",
 "　·　扫描 ": "　·　Scanned ",
 "上传中 0/": "Uploading 0/",
 "上传解析中…": "Uploading and parsing…",
 "主题已安装：": "Theme installed: ",
 "从菜单隐藏 ": "Hide from menu ",
 "倒计时结束（": "Countdown finished (",
 "删除本地目录": "Delete Local Folder",
 "刷新商店目录": "Refresh Store Catalog",
 "勾选当前筛选": "Check Current Filter",
 "取消手动封面": "Clear Manual Cover",
 "取消整个上传": "Cancel Entire Upload",
 "取消本页勾选": "Uncheck This Page",
 "同名冲突提示": "Name Conflict Notice",
 "名称 A→Z": "Name A→Z",
 "名称 Z→A": "Name Z→A",
 "启动上传失败": "Failed to start upload",
 "完成，但有 ": "Done, but ",
 "完成：成功 ": "Done: ",
 "已删除主题：": "Theme deleted: ",
 "已删除封面 ": "Cover deleted ",
 "已完成复制 ": "Copied ",
 "已完成移动 ": "Moved ",
 "已直接导入 ": "Imported directly ",
 "已经在进行中": "Already in progress",
 "应用 ID：": "App ID: ",
 "批量导入失败": "Batch import failed",
 "搜索游戏名…": "Search game name…",
 "操作没有生效": "Operation had no effect",
 "断点已保存（": "Progress saved (",
 "无法开始上传": "Cannot start upload",
 "无法开始操作": "Cannot start operation",
 "显示全部平台": "Show All Platforms",
 "显示全部游戏": "Show All Games",
 "未匹配封面 ": "Unmatched cover ",
 "未找到素材源": "No asset source found",
 "没有同名冲突": "No name conflicts",
 "清空 ROM": "Clear ROMs",
 "粘贴（移动）": "Paste (Move)",
 "素材源可用：": "Asset source available: ",
 "缺 ROM ": "Missing ROM ",
 "自动刮削完成": "Auto scrape finished",
 "自动改名并存": "Auto-rename & keep both",
 "要怎么处理？": "How to handle?",
 "读取状态失败": "Failed to read status",
 "跳过已存在的": "Skip existing",
 "队列里还有 ": "Still in queue: ",
 "默认封面形状": "Default Cover Shape",
 "（前面还有 ": " (",
 "（或其中的 ": " (or the ",
 "（队列还剩 ": " (remaining in queue: ",
 "；已安装到 ": "; installed to ",
 "🎨 主题管理": "🎨 Themes",
 "🎮 游戏管理": "🎮 Games",
 "💾 备份配置": "💾 Backup Config",
 "📁 文件管理": "📁 Files",
 "📡 分享地址": "📡 Share URL",
 "📥 导入配置": "📥 Import Config",
 "🔁 重试失败": "🔁 Retry Failed",
 "🔄 刷新状态": "🔄 Refresh Status",
 "🖼 匹配封面": "🖼 Match Covers",
 "🖼 素材刮削": "🖼 Scrape Assets",
 "🗑 删除所选": "🗑 Delete Selected",
 "🚀 开始刮削": "🚀 Start Scraping",
 "🛒 商店管理": "🛒 Store",
 " · 剩余约 ": " · Remaining ~",
 " · 来自缓存": " · from cache",
 " · 默认主题": " · Default theme",
 " 个 ROM、": " ROMs, ",
 " 个 ROM（": " ROMs (",
 " 个任务 · ": " tasks · ",
 " 个平台 / ": " platforms / ",
 " 个，请稍候）": " items, please wait)",
 "\">在线刮削：": "\">Online scrape: ",
 "2. 掌机目标": "2. Handheld Target",
 "GBA媒体资源": "GBA Media",
 "GBC媒体资源": "GBC Media",
 "NDS媒体资源": "NDS Media",
 "☕ 防休眠：关": "☕ Sleep Guard: Off",
 "⬆ 传输选中项": "⬆ Transfer Selected",
 "下载中 1 个": "Downloading 1 item",
 "下载安装失败「": "Download & install failed “",
 "中断传输并离开": "Interrupt Transfer & Leave",
 "全选当前文件夹": "Select All in Folder",
 "关闭（Esc）": "Close (Esc)",
 "删除选中的全部": "Delete all selected",
 "卡内素材目录 ": "Card asset folders ",
 "可用 · 源 ": "Available · Source ",
 "备份时间 %s": "Backup time %s",
 "存档与即时存档": "Save States & Instant Saves",
 "完成（有失败）": "Done (with errors)",
 "封面（box）": "Cover (box)",
 "已导入并安装：": "Imported and installed: ",
 "已换成浅色主题": "Switched to Light theme",
 "已换成深色主题": "Switched to Dark theme",
 "平台（可多选）": "Platforms (multi-select)",
 "开始下载安装：": "Starting download & install: ",
 "批量导入中…（": "Batch importing… (",
 "批量导入失败：": "Batch import failed: ",
 "无法创建目录：": "Cannot create folder: ",
 "无法开始上传：": "Cannot start upload: ",
 "暂无在线主题。": "No online themes available.",
 "未选择任何内容": "Nothing selected",
 "正在上传备份…": "Uploading backup…",
 "正在删除封面…": "Deleting cover…",
 "正在计算速度…": "Measuring speed…",
 "正在读取文件…": "Reading files…",
 "移除这个文件夹": "Remove this folder",
 "立即刷新主菜单": "Refresh Main Menu Now",
 "素材源不可用：": "Asset source unavailable: ",
 "自动刮削出错：": "Auto scrape error: ",
 "自动刮削已停止": "Auto scrape stopped",
 "自动刮削已开始": "Auto scrape started",
 "该候选不可补 ": "Candidate cannot fill ",
 "读取主题库失败": "Failed to read theme library",
 "读取状态失败：": "Failed to read status: ",
 "防休眠已关闭（": "Sleep guard turned off (",
 "防休眠已开启：": "Sleep guard turned on: ",
 "预置 / 迁移": "Preset / Migrate",
 "预览图加载失败": "Failed to load preview image",
 "香蕉全能管理器": "BananaFileManager",
 "，下次启动生效": ", takes effect on next launch",
 "，继续下一个…": ", moving to next…",
 "🌐 在线主题 ": "🌐 Online Themes ",
 "🌐 在线商店 ": "🌐 Online Store ",
 "📁 上传文件夹": "📁 Upload Folder",
 "📂 所在文件夹": "📂 Containing Folder",
 "📦 本地应用 ": "📦 Local Apps ",
 "🔄 扫描并匹配": "🔄 Scan & Match",
 "🔎 检测素材源": "🔎 Check Asset Source",
 " / 当前平台 ": " / Current platform ",
 " · 下载队列：": " · Download queue: ",
 " · 准备上传…": " · Preparing upload…",
 " · 已覆盖更新": " · Updated (overwritten)",
 " · 未找到图标": " · Icon not found",
 " 个主题，显示 ": " themes, showing ",
 " 个文件夹 · ": " folders · ",
 " 个游戏匹配到 ": " games matched to ",
 " 项 · 待传 ": " items · Pending ",
 " 项</div>": " items</div>",
 "\">最新 <b>": "\">Latest <b>",
 "(未检测到网络)": "(No network detected)",
 "☑ 全选本页可补": "☑ Select All Missing on Page",
 "☕ 防休眠倒计时": "☕ Sleep Guard Timer",
 "⚠️ 文件已存在": "⚠️ File Already Exists",
 "⬇ 写入选中素材": "⬇ Write Selected Assets",
 "、写入主题设置并": ", write theme settings and",
 "」不是 .zip": "” is not a .zip",
 "写入完成：成功 ": "Write complete: succeeded ",
 "卡1 /data": "Card 1 /data",
 "取消选择（已选 ": "Deselect (",
 "只保留它补的封面": "Keep only its covers",
 "只导入勾选的机种": "Import checked systems only",
 "只看已完整的游戏": "Only complete games",
 "只看缺封面的游戏": "Only missing-cover games",
 "已处理 ROM ": "Processed ROMs ",
 "已设置手动封面：": "Manual cover set: ",
 "并存（自动改名）": "Keep Both (Auto-rename)",
 "当前没有传输任务": "No active transfer tasks",
 "打包下载 ZIP": "Pack and Download ZIP",
 "掌机已有 ROM": "ROMs on Handheld",
 "新建文件夹名称：": "New folder name:",
 "无法读取主题文件": "Cannot read theme file",
 "显示全部 ROM": "Show All ROMs",
 "本地素材 ": "Local assets ",
 "正在读取主题库…": "Reading theme library…",
 "没有匹配的主题。": "No matching themes.",
 "没有可上传的文件": "No files to upload",
 "没有可删除的文件": "No files to delete",
 "没有可导入的内容": "Nothing to import",
 "测试游戏.gba": "Test Game.gba",
 "点击查看冲突详情": "Click to view conflict details",
 "留在本页继续传输": "Stay on This Page",
 "自动刮削已开始：": "Auto scrape started: ",
 "至少选择一个平台": "Select at least one platform",
 "至少选择一个游戏": "Select at least one game",
 "读取主题库失败：": "Failed to read theme library: ",
 "读取刮削状态失败": "Failed to read scrape status",
 "（太多，只列前 ": " (too many, showing first ",
 "，跳过 %d 项": ", skipped %d items",
 "；设置写入失败：": "; failed to write settings: ",
 "💾 一键备份配置": "💾 One-Click Backup",
 "📋 粘贴（移动）": "📋 Paste (Move)",
 "📥 一键导入配置": "📥 One-Click Restore",
 "📥 导入本地主题": "📥 Import Local Theme",
 "📥 导入本地应用": "📥 Import Local App",
 "📥 松开即可上传": "📥 Drop Files Here to Upload",
 "📦 本地主题库 ": "📦 Local Themes ",
 "🔄 刷新商店目录": "🔄 Refresh Store Catalog",
 "🔄 刷新在线列表": "🔄 Refresh Online List",
 "🔄 刷新掌机现状": "🔄 Refresh Handheld Status",
 "🚀 开始自动刮削": "🚀 Start Auto Scrape",
 " ms　·　范围：": " ms　·　Scope: ",
 " 个 ROM / ": " ROMs / ",
 " 个 ROM · ": " ROMs · ",
 " 个 ROM 的 ": " ROMs of ",
 " 个</span>": "</span>",
 " 个任务的断点缓存": " tasks' resume cache",
 " 个文件，识别到 ": " files, recognized ",
 " 张</span>": " images</span>",
 " 有图时会复制到 ": " will be copied to ",
 "\">可更新 <b>": "\">Updatable <b>",
 "SFC hack版": "SFC Hack",
 "T3 包含·待确认": "T3 Contains · Confirm",
 "● 已修改，未保存": "● Modified (unsaved)",
 "⬇ 写入选中素材（": "⬇ Write Selected Assets (",
 "」超过 64 MB": "” exceeds 64 MB",
 "上传中断或网络错误": "Upload interrupted or network error",
 "下载安装队列完成：": "Download queue finished: ",
 "仅删除封面：<b>": "Delete covers only: <b>",
 "先勾选要传输的游戏": "Check the games you want to transfer first",
 "先勾选要删除的游戏": "Check the games you want to delete first",
 "全都不要，删掉缓存": "Discard all and clear cache",
 "删 ROM 与封面": "Delete ROMs & Covers",
 "后勾选。写入位置 ": "then check. Write location ",
 "已下载安装并应用：": "Downloaded, installed and applied: ",
 "当前筛选下没有游戏": "No games match the current filter",
 "打包下载 ZIP（": "Pack and Download ZIP (",
 "扫描完成：ROM ": "Scan complete: ROMs ",
 "按卡上素材匹配封面": "Match covers from card assets",
 "本地 ROM 对比": "Local ROM Comparison",
 "正在导入，请稍候…": "Importing, please wait…",
 "正在读取备份内容…": "Reading backup contents…",
 "网络错误或连接中断": "Network error or connection lost",
 "读取刮削状态失败：": "Failed to read scrape status: ",
 "读取商店信息失败：": "Failed to read store info: ",
 "读取在线主题失败：": "Failed to read online themes: ",
 "读取掌机现状失败（": "Failed to read handheld status (",
 "读取掌机现状失败：": "Failed to read handheld status: ",
 "防休眠倒计时改为 ": "Sleep guard timer changed to ",
 "🍌 香蕉全能管理器": "🍌 BananaFileManager",
 "💾 配置备份与导入": "💾 Config Backup & Restore",
 " — 调用掌机自带 ": " — calls the handheld's built-in ",
 " 张图</span>": " images</span>",
 " 默认勾选可补槽位；": " missing slots checked by default; ",
 "3. 游戏列表与操作": "3. Game List & Actions",
 "T2 去尾数·待确认": "T2 Strip Numbers · Confirm",
 "⏸ 有上传任务没传完": "⏸ An upload is still in progress",
 "✅ 导入完成：成功 ": "✅ Import complete: succeeded ",
 "主题 JSON 文件": "Theme JSON file",
 "保存（Ctrl+S）": "Save (Ctrl+S)",
 "压缩包不会保存到掌机": "Zip archives are not saved on the handheld",
 "只看有封面的 ROM": "Only ROMs with cover",
 "只看未匹配封面的游戏": "Only games with unmatched cover",
 "只看缺封面的 ROM": "Only ROMs missing cover",
 "导入失败，请查看原因": "Import failed; please check the reason",
 "已加入下载安装队列：": "Added to download queue: ",
 "已暂停 · 进度保留": "Paused · progress kept",
 "当前没有运行中的任务": "No running tasks right now",
 "打包成 zip 下载": "Pack into a zip and download",
 "批量导入完成：成功 ": "Batch import complete: succeeded ",
 "没有勾选任何子文件夹": "No subfolders checked",
 "自动刮削正在进行中…": "Auto scrape is running…",
 "至少选择一个刮削类型": "Select at least one scrape type",
 "至少选择一个刮削阶段": "Select at least one scrape stage",
 "请先勾选要备份的内容": "Check what you want to back up first",
 "请先勾选要导入的主题": "Check the themes you want to import first",
 "，断点续传），校验后": ", resumable), after verifying ",
 "🧩 导入 Ports": "🧩 Import Ports",
 " · 未收录在商店目录": " · not listed in store catalog",
 " 个不支持的平台已跳过": " unsupported platforms skipped",
 " 个（可重新上传重试）": " items (you can re-upload to retry)",
 " 张图（全库当前可补 ": " images (library currently can fill ",
 " 张封面素材，匹配到 ": " cover images, matched to ",
 "\\')\">⬆ 更新到 ": "')\">⬆ Update to ",
 "内容没有变化，无需保存": "No changes to save",
 "卡2 /run/sd2": "Card 2 /run/sd2",
 "卸载 Ports 游戏": "Uninstall Ports Game",
 "只看缺 ROM 的游戏": "Only games missing ROMs",
 "启用胖头鱼魔改主题包「": "Enable Pangtouyu Mod Theme Pack “",
 "批量导入完成：已安装 ": "Batch import complete: installed ",
 "拖入的文件夹里没有文件": "The dropped folder contains no files",
 "未选择 ROM 文件夹": "No ROM folder selected",
 "正在扫描可备份的目录…": "Scanning folders available for backup…",
 "没有匹配到可用的封面图": "No matching cover images found",
 "深色 / 浅色主题切换": "Switch between Dark / Light theme",
 "清除 ROM 传输列表": "Clear ROM transfer list",
 "状态尚未读取，稍等再试": "Status not loaded yet, try again in a moment",
 "画布导出 PNG 失败": "Failed to export PNG from canvas",
 "着色器（Shader）": "Shader Settings",
 "读取 ROM 列表失败": "Failed to read ROM list",
 "还没有勾选要写入的素材": "No assets checked to write yet",
 "选中这个文件夹里的全部": "Select all in this folder",
 "金手指数据库 / 配置": "Cheats Database / Config",
 "（不限时，需手动关闭）": "(Unlimited — turn off manually)",
 "（显示上次缓存的列表）": "(Showing cached list from last time)",
 "（点游戏名勾选/取消）": "(Click a game name to check/uncheck)",
 "，掌机主菜单已立即刷新": ", handheld main menu refreshed immediately",
 "；但写入主题设置失败：": "; but failed to write theme settings: ",
 "；另有合集包待勾选导入": "; plus collection packs pending import",
 "；导入的主题未自动切换": "; imported theme not switched automatically",
 "；无操作或传输自动关闭": "; turns off after inactivity or transfers",
 "🎮 本地 Ports ": "🎮 Local Ports ",
 " 项？删掉就找不回来了。": " items? They cannot be recovered once deleted.",
 "<p>确定要卸载 <b>": "<p>Uninstall <b>",
 "」</b> 找到 <b>": "”</b> found <b>",
 "上传完成，正在解压导入…": "Upload complete, extracting and importing…",
 "下载安装队列结束：成功 ": "Download queue ended: succeeded ",
 "从主题库卸载并删除主题「": "Uninstall and delete theme “",
 "全部内容（不读取压缩包）": "All contents (do not read zip)",
 "商店与应用（store）": "Store & Apps (store)",
 "存档、即时存档及相关目录": "Save states, instant saves and related folders",
 "导入不会自动切换当前主题": "Importing does not switch the current theme automatically",
 "已删除这个任务的断点缓存": "Resume cache for this task deleted",
 "已启用胖头鱼魔改主题包：": "Enabled Pangtouyu mod theme pack: ",
 "已导入胖头鱼魔改主题包：": "Imported Pangtouyu mod theme pack: ",
 "已选 %d 项 · %s": "Selected %d items · %s",
 "当前平台/搜索下没有游戏": "No games under current platform/search",
 "掌机与网页联动的防休眠：": "Sleep guard (synced between handheld and web): ",
 "搜索游戏名（当前平台内）": "Search game names (within current platform)",
 "服务返回异常 HTTP ": "Unexpected server response HTTP ",
 "本地/掌机/服务器都可补": "Available locally / on handheld / on server",
 "正在读取主题与接口状态…": "Reading themes and API status…",
 "画面滤镜 / 着色器配置": "Video filter / Shader settings",
 "读取 ROM 列表失败：": "Failed to read ROM list: ",
 "（本文件夹下的 ROM）": "(ROMs in this folder)",
 "（来自 ROM 文件夹）": "(from ROM folders)",
 "（这个主题没有填写描述）": "(This theme has no description)",
 "，不限时（需要手动关闭）": ", unlimited (must turn off manually)",
 "；掌机主菜单下次启动生效": "; handheld main menu applies it on next launch",
 "\n  先在电脑上把素材包 ": "\n  First copy the asset pack ",
 " · 已上传，解压识别中…": " · Uploaded, extracting…",
 " — 在两卡里找引擎格式 ": " — find engine formats across both cards ",
 " 个主题已解压安装到主题库": " themes extracted into theme library",
 " 个，有封面 / 字标的 ": " items; with cover/logo: ",
 " 也是封面）、ES-DE ": " are also covers), ES-DE ",
 "\">卸载</button>": "\">Uninstall</button>",
 "\">系统组件</span>": "\">Built-in</span>",
 "</b> 个</span>": "</b> items</span>",
 "</b> 个文件（ROM ": "</b> files (ROM ",
 "</code> · 已装 ": "</code> · Installed ",
 "</code> · 版本 ": "</code> · Version ",
 "GB媒体资源/封面.zip": "GB Media/Covers.zip",
 "⬇ 打包并下载备份 ZIP": "⬇ Pack & Download Backup ZIP",
 "匹配到的封面掌机上已经有了": "The matched cover is already on the handheld",
 "已从 ROM 文件夹找到 ": "Found from ROM folder ",
 "已取消上传，断点缓存清掉了": "Upload canceled; resume cache cleared",
 "应用、目录、图标与商店数据": "App, folders, icons and store data",
 "服务器返回异常（HTTP ": "Unexpected server response (HTTP ",
 "正在删除 ROM 与封面…": "Deleting ROMs and covers…",
 "游戏 ROM（可按机种选）": "Game ROMs (selectable by system)",
 "点击查看完整说明与双屏预览": "Click to view full description and dual-screen preview",
 "照片/2024/a.jpg": "Photos/2024/a.jpg",
 "请先选择备份 zip 文件": "Please choose a backup zip file first",
 "请至少勾选一项要导入的内容": "Check at least one item to import",
 "还没读到掌机现状，稍等一下": "Handheld status not loaded yet, please wait",
 "选中当前文件夹里的全部项目": "Select all items in current folder",
 "；掌机主菜单已立即刷新主题": "; handheld main menu refreshed theme immediately",
 "🗂 本地素材包刮削（封面）": "🗂 Local Asset Pack Scraping (Covers)",
 "🗑 清除 ROM 传输列表": "🗑 Clear ROM Transfer List",
 " 随应用预置并自动解压安装，": " is bundled with the app and auto-extracted on first run. ",
 "WebP 转 PNG 失败：": "WebP to PNG conversion failed: ",
 "① 卡1/卡2 本地素材匹配": "① Local asset match on Card 1 / Card 2",
 "⚠️ 目标文件夹里已有同名项": "⚠️ Same-name item already exists in target folder",
 "下载文件（点名称可直接编辑）": "Download file (click name to edit directly)",
 "删除 ROM 与封面：<b>": "Delete ROMs and covers: <b>",
 "卡1 /data (未插入)": "Card 1 /data (not inserted)",
 "商店管理 · 香蕉全能管理器": "Store Manager · BananaFileManager",
 "机内刮削不可用，已自动跳过。": "On-device scrape unavailable; skipped automatically.",
 "恢复后会重新出现在掌机菜单里": "Restored items will appear on the handheld menu again",
 "正在从主题网站读取在线列表…": "Fetching online theme list from theme website…",
 "正在传输中，等传输结束再刮削": "A transfer is in progress; wait for it to finish before scraping",
 "清空所有已选 ROM 文件夹": "Clear all selected ROM folders",
 "游戏管理 · 香蕉全能管理器": "Game Library · BananaFileManager",
 "素材刮削 · 香蕉全能管理器": "Asset Scraper · BananaFileManager",
 "编辑中（Ctrl+S 保存）": "Editing (Ctrl+S to save)",
 "这张卡上没有找到可备份的目录": "No folders available for backup found on this card",
 "防休眠已开启（已与掌机联动，": "Sleep guard on (synced with handheld, ",
 "（解压成同名文件夹也支持）。": " (extracting into a same-name folder is also supported)).",
 "🔍 搜索文件名…（含子目录）": "🔍 Search filenames… (includes subfolders)",
 " 个已安装主题）</span>": " installed themes)</span>",
 " 个文件失败，可点「重试失败」": " files failed; click “Retry Failed”",
 " 个（失败的可以再点一次重试）": " items (failed ones can be clicked to retry)",
 "roms/&lt;平台&gt;": "roms/&lt;Platform&gt;",
 "　目标里已有同名，自动加了序号": "　Target already has same name; added a suffix automatically",
 "以下同名游戏在同一平台下重名：": "Duplicate names for games under the same platform:",
 "导入完成：%d 个文件（%s）": "Import complete: %d files (%s)",
 "已取消上传，正在清理断点缓存…": "Upload canceled; cleaning up resume cache…",
 "搜索主题名 / 作者 / 说明": "Search theme name / author / description",
 "显示的是当前编辑内容，记得保存": "Showing current unsaved edits; remember to save",
 "点上方「🔄 扫描并匹配」开始。": "Click “🔄 Scan & Match” above to begin.",
 "管理掌机上的商店应用；在线目录": "Manage apps from the handheld store; online catalog",
 "选中的游戏在掌机上都已经完整了": "The selected games are already complete on the handheld",
 "选择要管理的 ROM 子文件夹": "Choose a ROM subfolder to manage",
 "（Edge 3D 已保持启用）": "(Edge 3D kept enabled)",
 "（搜索 / 全选 / 清空）、": " (search / select all / clear), ",
 " 个游戏：掌机上有 ROM 的 ": " games: with ROM on handheld ",
 " 对后续所有冲突文件都用这个选择": " Use this choice for all subsequent conflicting files",
 " 并生成磁贴，Ports 放到 ": " and generate tile; Ports placed into ",
 "1. 本地 ROM 文件夹与素材": "1. Local ROM Folders & Assets",
 "<br>点「继续传输」会直接打开": "<br>Click “Resume Transfer” to open",
 "<p>确定要删除本地目录 <b>": "<p>Delete local folder <b>",
 "<span>无预览</span>": "<span>No Preview</span>",
 "先点某个文件的「复制」或「移动」": "Click “Copy” or “Move” on a file first",
 "先输入要搜索的名字（打一半也行）": "Enter part of a name to search first",
 "已取消复制，未完成的半成品已清理": "Copy canceled; unfinished partial files cleaned up",
 "已取消移动，未完成的半成品已清理": "Move canceled; unfinished partial files cleaned up",
 "已恢复默认主题（theme = ": "Default theme restored (theme = ",
 "已有商店任务正在进行，请等它结束": "Another store task is running; please wait for it to finish",
 "把选中的都打成一个 zip 下载": "Pack all selected into a single zip and download",
 "搜索 ROM 名 / 匹配条目…": "Search ROM name / matched entry…",
 "），打开目标文件夹点「📋 粘贴」": "), then open the target folder and click “📋 Paste”",
 " 失败或停滞时改走索引里的备用源 ": " fails or stalls, falls back to alternate source in index ",
 "「选择文件」框（上次传的是散文件）": " file picker (last time you uploaded loose files)",
 "」是系统内置应用。</p><p>“": "” is a built-in system app.</p><p>“",
 "」还有改动没保存，确定放弃并关闭？": "” has unsaved changes. Discard and close?",
 "为 BananaLinux 仓库 ": " for BananaLinux repository ",
 "卡2 /run/sd2 (未插入)": "Card 2 /run/sd2 (not inserted)",
 "取消这次复制 / 移动并清空剪贴板": "Cancel this copy / move and clear clipboard",
 "未找到 banana-scrape": "banana-scrape not found",
 "这个文件夹怎么排（文件夹总在前面）": "How to sort this folder (folders always first)",
 "都跳过了：目标文件夹里已经有同名项": " All skipped: target folder already has same-name items",
 "（点地址即复制，发给别人即可访问）": " (click an address to copy and share on the same Wi-Fi)",
 "📁 选择 ROM 文件夹（可多选）": "📁 Choose ROM Folders (multi-select)",
 " 个未显示，用搜索 / 筛选缩小范围": " items hidden; narrow down with search / filters",
 " 文件夹）拷到卡里，例如卡根目录的 ": " folder) onto the card, e.g. in card root ",
 ")\">🔄 继续传输</button>": ")\" style=\"\">🔄 Resume Transfer</button>",
 "Markdown 预览 / 回到编辑": "Markdown Preview / Back to Edit",
 "　→　打开目标文件夹后点「📋 粘贴」": "　→　Open the target folder and click “📋 Paste”",
 "「选择文件夹」框（上次传的是文件夹）": " folder picker (last time you uploaded folders)",
 "复制，然后到目标文件夹点「📋 粘贴」": "Copy, then go to the target folder and click “📋 Paste”",
 "手动封面（PNG/JPG/WebP）": "Manual Cover (PNG/JPG/WebP)",
 "打开编辑（可预览 Markdown）": "Open in Editor (supports Markdown preview)",
 "（无操作或传输自动关闭，与掌机联动）": "(Turns off after inactivity or transfers, synced with handheld)",
 "（设置 → 盒子封面 同一工具，按 ": " (Settings → Box Covers, same tool, by ",
 "🖼 选择素材 / 封面文件夹（可选）": "🖼 Choose Asset / Cover Folder (optional)",
 "先点某个文件（夹）的「复制」或「移动」": "Click “Copy” or “Move” on a file or folder first",
 "打开编辑，支持 Markdown 预览": "Open in Editor (supports Markdown preview)",
 "没有找到 BananaOS 商店管理器": "BananaOS Store Manager not found",
 "；浏览器拒绝了本机 Wake Lock": "; browser refused Wake Lock",
 " 张，精确匹配默认全选、候选需手动勾选）": " images; T1 exact matches checked by default, candidates need manual check)",
 " 项 …（在掌机上生成，下载会自动开始）": " items … (generated on the handheld; download will start automatically)",
 "roms/&lt;平台&gt;/Imgs": "roms/&lt;Platform&gt;/Imgs",
 "主题预览图（点击查看完整说明与双屏预览）": "Theme preview image (click for full description & dual-screen preview)",
 "删除会直接从掌机卡上移除文件，不可恢复。": "Deleting removes files directly from the card; this cannot be undone.",
 "同一个目录下已经有同名文件，要怎么处理？": "Same-name items already exist in the target folder. How to handle?",
 "防休眠已开启，但同步掌机失败，请检查连接": "Sleep guard is on, but syncing with handheld failed; check connection",
 "（本地匹配 / 机内刮削）。按顺序执行：": " (local match / on-device scraping), executed in order:",
 "，选好后从断开的位置接着传。</div>": ", pick files to resume from where it stopped.</div>",
 "<p>确定要卸载 Ports 游戏 <b>": "<p>Uninstall Ports game <b>",
 "roms/&lt;平台&gt;/media": "roms/&lt;Platform&gt;/media",
 "」（入口 JSON 及它安装的主题文件）？": "” (its entry JSON and installed theme files)?",
 "勾选要扫描的子文件夹，确定后只处理选中的：": "Check subfolders to scan; only checked ones are processed:",
 "自动刮削 · 选择平台 / 游戏 / 类型": "Auto Scrape · Select Platforms / Games / Types",
 "请选择图片文件（PNG/JPG/WebP）": "Please choose an image file (PNG/JPG/WebP)",
 "\n  点「扫描并匹配」后，BFM 读取卡上 ": "\n  After clicking “Scan & Match”, BFM reads the card's ",
 " <span class=\"sub\">依据：": " <span class=\"sub\">Based on: ",
 "<span class=\"chip\">可补 ": "<span class=\"chip\">Can fetch ",
 "\\',event)\">卸载</button>": "',event)\">Uninstall</button>",
 "\\',event)\">详情</button>": "',event)\">Details</button>",
 "一键导入配置：选择备份 zip 并恢复到卡里": "One-click restore: choose a backup zip and restore it to a card",
 "不读取压缩包，直接上传并恢复备份里的全部内容": "Skip reading zip; upload directly and restore all backed-up contents",
 "卸载只是从掌机菜单里隐藏，随时可以再「恢复」": "Uninstall only hides it from the menu; click “Restore” anytime to bring it back",
 "所选内容约 %s，打包下载会比较慢，继续吗？": "Selected items total ~%s; packing may take a while. Continue?",
 "移动（剪切），然后到目标文件夹点「📋 粘贴」": "Move (cut), then go to target folder and click “📋 Paste”",
 "选择自动关闭的倒计时（开启后与掌机端联动）：": "Choose auto-off timer (synced with handheld once enabled):",
 "（已有 / 素材库缺图 / 素材源缺该槽位）": "(already present / missing in asset library / slot absent in source)",
 "，未自动启用，请到本地主题列表点「应用主题」": ", not enabled automatically; click “Apply Theme” in Local Themes",
 " 个文件没选中，先把选中的续上，剩下的下次再续": " files were not selected; resume those first and the rest next time",
 " 项在目标文件夹里已经有同名的了，要怎么处理？": " items already have same-name items in target folder. How to handle?",
 "<div class=\"rlinfo\">已传 ": "<div class=\"rlinfo\">Sent ",
 "<span class=\"chip\">主题库：": "<span class=\"chip\">Theme library: ",
 "<span class=\"chip\">未匹配 ": "<span class=\"chip\">Unmatched ",
 "先读取压缩包目录，可勾选要恢复的分组 / 条目": "Read zip contents first; choose groups / entries to restore",
 "复制选中的这些：打开目标文件夹再点「📋 粘贴」": "Copy selected: open target folder and click “📋 Paste”",
 "当前已开启，可改倒计时或关闭（与掌机端联动）：": "Currently on; change timer or turn off (synced with handheld):",
 "没选文件，任务还留着，随时可以再点「继续传输」": "No files picked yet; task kept — click “Resume Transfer” anytime",
 "移动选中的这些：打开目标文件夹再点「📋 粘贴」": "Move selected: open target folder and click “📋 Paste”",
 "选中的游戏在掌机上没有可删除的 ROM 或封面": "Selected games have no removable ROMs or covers on the handheld",
 "<span class=\"chip\">主题目录：": "<span class=\"chip\">Theme folder: ",
 "\\',event)\">⬆ 更新</button>": "',event)\">⬆ Update</button>",
 "一键备份配置：选择卡和内容，打包成 zip 下载": "One-click backup: choose card and contents, pack into a zip to download",
 "主题管理 · BananaFileManager": "Theme Manager · BananaFileManager",
 "只能导入不超过 64 MB 的 .zip 主题包": "Only .zip theme packs up to 64 MB can be imported",
 "在线主题来自 BananaThemes 主题库 ": "Online themes come from the BananaThemes library ",
 "没识别到 ROM：确认选的是 ROM 所在文件夹": "No ROMs recognized: make sure you selected the ROM folder",
 "素材已就绪，点「匹配封面」给掌机缺封面的游戏补图": "Assets ready. Click “Match Covers” to fill missing covers on the handheld",
 "队列已暂停（有任务被暂停），点「继续上传」接着传": "Queue paused (some tasks paused); click “Resume Upload” to continue",
 "（按平台/游戏筛选时会丢弃范围外的新封面）。\n ": " (covers outside the filtered range are dropped when filtering by platform/game).\n ",
 "；未自动切换主题，可在本地主题列表点「应用主题」": "; theme not switched automatically — click “Apply Theme” in Local Themes",
 "🔍 搜索应用名 / 开发者 / 分类 / 简介…": "🔍 Search app name / developer / category / summary…",
 "<span class=\"chip\">ROM 共 ": "<span class=\"chip\">ROMs: ",
 "<span class=\"chip\">人数 <b>": "<span class=\"chip\">Players <b>",
 "<span class=\"chip\">分类 <b>": "<span class=\"chip\">Genre <b>",
 "<span class=\"chip\">大小 <b>": "<span class=\"chip\">Size <b>",
 "media/&lt;游戏&gt;/boxfront": "media/&lt;Game&gt;/boxfront",
 "导入本地应用 ZIP（支持多级目录与嵌套 ZIP）": "Import local app ZIP (supports multi-level folders and nested ZIPs)",
 "）· 点「继续上传」接着传，关了页面下次打开也会问": ") · Click “Resume Upload” to continue; you will be asked next time too",
 "）；未自动切换主题，可在本地主题列表点「应用主题」": "); theme not switched automatically — click “Apply Theme” in Local Themes",
 "<div class=\"ct\">文件管理</div>": "<div class=\"ct\">Files</div>",
 "<div class=\"sec\">已安装的商店应用（": "<div class=\"sec\">Installed Store Apps (",
 "<div class=\"sec\">本地 Ports（": "<div class=\"sec\">Local Ports (",
 "<div class=\"sres-hd\">搜索失败：": "<div class=\"sres-hd\">Search failed: ",
 "<div class=\"sres-hd\">正在搜索「": "<div class=\"sres-hd\">Searching “",
 "<span class=\"tag mute\">支持：": "<span class=\"tag mute\">Supported: ",
 "GB GBC GBA NDS封面+实体卡带+卡带贴纸": "GB / GBC / GBA / NDS cover + cartridge shell + cartridge sticker",
 "已开始打包下载 … 保存好浏览器下载的 zip 即可": "Backup packing started … keep the zip downloaded by your browser",
 " …（可切目录浏览，进度弹窗会保留；刷新后可自动接上）": " … (browse folders freely; progress dialog stays; auto-resumes after refresh)",
 ")\">不要了</button></div></div>": ")\" style=\"\">Discard</button></div></div>",
 "<span class=\"chip\">目录应用 <b>": "<span class=\"chip\">Catalog apps <b>",
 "<span class=\"chip\">目录时间 <b>": "<span class=\"chip\">Catalog time <b>",
 "掌机没有 /usr/bin/banana-scrape": "/usr/bin/banana-scrape not found on handheld",
 "自动解压覆盖到 /data/banana/themes": "Auto-extracted and overwritten into /data/banana/themes",
 "还没有识别到 ROM。选一个本地 ROM 文件夹开始。": "No ROMs recognized yet. Choose a local ROM folder to start.",
 "<span class=\"chip ok\">已装 <b>": "<span class=\"chip ok\">Installed <b>",
 "<span class=\"chip ok\">当前已应用：": "<span class=\"chip ok\">Currently applied: ",
 "合集包（内含主题 ZIP，可多级嵌套，如「合集套合集」）": "Collection packs (nested theme ZIPs, e.g. collections inside collections)",
 "将把备份写入 %s 的根目录，同名文件会被覆盖，继续吗？": "Backup will be written to the root of %s, overwriting same-name files. Continue?",
 "明文 HTTP 端口（省掉证书加密开销），点地址即复制。": "Plain HTTP port (no TLS overhead); click an address to copy.",
 "这张卡上没有扫描到 ROM（roms/<平台> 为空）。": "No ROMs scanned on this card (roms/<platform> is empty).",
 "<span class=\"chip ok\">已安装 <b>": "<span class=\"chip ok\">Installed <b>",
 "编辑中 · 可点右上角「预览」看排版（Ctrl+S 保存）": "Editing · click “Preview” at top-right for layout (Ctrl+S to save)",
 "<span class=\"chip ok\">T1 精确匹配 ": "<span class=\"chip ok\">T1 Exact Match ",
 "<span class=\"chip warn\">候选待确认 ": "<span class=\"chip warn\">Candidate (confirm) ",
 "① 本地素材匹配（卡1/卡2 天马 · ES · Imgs）": "① Local asset match (Card 1 / Card 2 Pegasus · ES · Imgs)",
 "只上传封面 / 字标，不改动 ROM；已有封面的项目会跳过。": "Only upload covers / logos; ROMs untouched. Items that already have covers are skipped.",
 "导入 Ports 游戏 ZIP（支持多级目录与嵌套 ZIP）": "Import Ports game ZIP (supports multi-level folders and nested ZIPs)",
 "</b> 个图片文件（保留 ROM，可稍后用本地素材重新补传）": "</b> image files (ROMs kept; you can refill covers later from local assets)",
 "<span class=\"chip warn\">未找到素材源：": "<span class=\"chip warn\">Asset source not found: ",
 "勾上后从这张卡的最外层开始找，不勾只搜当前目录和它下面的子目录": "Check to search from the card's outermost root; uncheck to search only current folder and its subfolders",
 "/</code>、导入的图标与菜单条目，不留下残留文件。</p>": "/</code>, imported icons and menu entries — leaving no leftover files.</p>",
 "<span class=\"chip ok\">素材源：/data/": "<span class=\"chip ok\">Asset source: /data/",
 "<span class=\"tag mute\">内置</span>": "<span class=\"tag mute\">Built-in</span>",
 "<span class=\"tag ok\">本地导入</span>": "<span class=\"tag ok\">Local Import</span>",
 "。本地主题库只读取 /data/banana/themes 里的": ". Local theme library only reads /data/banana/themes",
 "点击选择倒计时开启（10 / 20 / 30 分钟 / 不限时）": "Click to choose timer and turn on (10 / 20 / 30 min / Unlimited)",
 " <span class=\"chip ok\">已应用</span>": " <span class=\"chip ok\">Applied</span>",
 " 个），可用搜索缩小范围；全选/清空作用于当前平台+搜索的全部结果": " items), narrow with search; Select All / Clear act on all results of current platform + search",
 "已设置手动封面；掌机已有封面，不会自动覆盖（如需替换请先删除封面）": "Manual cover set; handheld already has a cover and it will not be overwritten (delete cover first to replace)",
 "选中的文件和上次对不上（要同名、同大小），这次没有继续；任务还留着": "Selected files don't match last time (must be same name and size); resume not continued. Task is still kept",
 " 个 ROM 的槽位已全选（写入前请留意 T2/T3 候选是否正确）": " slots across ROMs all checked (verify T2/T3 candidates before writing)",
 "<p style=\"color:#8b9aab\">（空文件）</p>": "<p style=\"color:#8b9aab\">(Empty file)</p>",
 "<span class=\"tag mute\">本地目录</span>": "<span class=\"tag mute\">Local Folder</span>",
 "<span class=\"tag mute\">系统内置</span>": "<span class=\"tag mute\">Built-in</span>",
 "任务的源文件已经不在内存里了（页面刷新过），点「继续传输」重新选文件": "The task's source files are no longer in browser memory (page was refreshed). Click “Resume Transfer” to pick them again",
 "提示：机内刮削只处理所选平台/游戏（自动合并 SFC、PS 等别名目录），跳过已有封面且不碰另一张卡；本地 Imgs 扁平封面由①匹配。": "Tip: on-device scrape only processes selected platforms/games (merges alias folders like SFC/PS), skips existing covers and never touches the other card; local flat Imgs covers are matched by stage 1.",
 "<div class=\"sec\">其他本地目录（未收录在商店目录 · ": "<div class=\"sec\">Other local folders (not in store catalog · ",
 "<div class=\"warnbox\">当前系统版本偏低，安装需要 ": "<div class=\"warnbox\">Current system version is too low; installation requires ",
 "<span class=\"tag need\">当前管理器</span>": "<span class=\"tag need\">Current manager</span>",
 "<span class=\"tag warn\">需要 BananaOS ": "<span class=\"tag warn\">Requires BananaOS ",
 "将把选中的 %d 项导入到 %s 的根目录，同名文件会被覆盖，继续吗？": "Selected %d items will be imported into the root of %s, overwriting same-name files. Continue?",
 "已选「全部导入」：不会读取压缩包，点「开始导入」直接上传并恢复全部内容": "“Import All” chosen: zip contents are not read; click “Start Import” to upload and restore everything directly",
 "<div class=\"mmeta\">素材库里没有匹配到条目</div>": "<div class=\"mmeta\">No matching entry in asset library</div>",
 "\\\"\\\"…\\\"\\\"\\\" 多行块（description）整块跳过。 */": "\\\"\\\"…\\\"\\\"\\\" multi-line block (description) is skipped as a whole. */",
 "可切目录浏览 · 上传不中断 · 多批自动排队 · 暂停后点「继续上传」": "Browse folders freely · upload continues uninterrupted · batches auto-queue · click “Resume Upload” after pausing",
 "：上传后先列出包里找到的主题，勾选后批量解压覆盖安装（不保留 ZIP）；": ": after upload, themes found in the archive are listed for selection and batch-extracted into place (ZIPs are not kept); ",
 "<div class=\"empty\">当前筛选下没有 ROM。</div>": "<div class=\"empty\">No ROMs under current filter.</div>",
 "<div class=\"jstep dim\">处理中，请稍候…</div>": "<div class=\"jstep dim\">Working, please wait…</div>",
 "。点「⬇ 下载安装」会把主题 ZIP 下载到临时目录（自动多源切换：主源 ": ". Click “⬇ Download & Install” to download the theme ZIP to a temporary folder (auto multi-source fallback: primary ",
 "会清空已选的 ROM 文件夹和本地 ROM 列表（不会删除电脑上的文件）。": "Clears selected ROM folders and local ROM list (does not delete files on your computer).",
 "商店目录还是空的：点右上角「🔄 刷新商店目录」联网获取应用列表与最新版本。": "Store catalog is still empty: click “🔄 Refresh Store Catalog” at top-right to fetch apps and latest versions online.",
 "<div class=\"mmeta\">匹配：<select data-k=\"": "<div class=\"mmeta\">Match: <select data-k=\"",
 "；当前 http 明文地址浏览器不允许阻止本机息屏（换 https 可生效）": "; plain HTTP in browser does not allow Wake Lock (switch to https to enable)",
 " 个），可用搜索缩小范围；全选/清空作用于当前平台+搜索的全部结果</div>": " items), narrow with search; Select All / Clear act on all results of current platform + search</div>",
 " 并自动识别图标，导入后在「📦 本地应用」「🎮 本地 Ports」里查看和卸载。": " and auto-detect icons. After import, view and uninstall them under “📦 Local Apps” or “🎮 Local Ports”.",
 ".sh</code>、同名文件夹 <code>/data/roms/ports/": ".sh</code>, and same-name folder <code>/data/roms/ports/",
 "<div class=\"empty\">点上方「🔄 扫描并匹配」开始。</div>": "<div class=\"empty\">Click “🔄 Scan & Match” above to begin.</div>",
 "」？\\n\\n将把当前主题切换为它（写入 theme 设置）并立即刷新掌机主菜单。": "”?\\n\\nThis switches the current theme to it (writes theme setting) and immediately refreshes the handheld main menu.",
 "掌机与网页联动的防休眠开关：可选 10 / 20 / 30 分钟或 不限时倒计时": "Sleep guard switch shared between handheld and web: choose 10 / 20 / 30 min or Unlimited timer",
 " 走 libretro-thumbnails / TwilightBoxart），": " use libretro-thumbnails / TwilightBoxart), ",
 "</b> 吗？</p><p>会删除 <code>/data/roms/ports/": "</b>? </p><p>This deletes <code>/data/roms/ports/",
 "<div class=\"ct\" style=\"padding-top:0\">已选 ": "<div class=\"ct\" style=\"padding-top:0\">Selected ",
 "同名项目共用一个目标路径，只会上传一次、不会互相覆盖；掌机上已有的文件会自动跳过。": "Duplicate names share one target path and are uploaded only once without overwriting each other; files already on the card are skipped automatically.",
 " <span class=\"chip def\">已安装·重新导入将覆盖</span>": " <span class=\"chip def\">Installed · Re-import overwrites</span>",
 "<div class=\"sub\" style=\"padding:4px\">仅列出前 ": "<div class=\"sub\" style=\"padding:4px\">Only listing first ",
 "<span class=\"chip\">当前：未应用本页主题（系统默认）</span>": "<span class=\"chip\">Current: no theme from this page applied (system default)</span>",
 "⚡ 自动刮削（① 卡1/卡2 天马·ES·Imgs 匹配 → ② 机内刮削，仅封面）": "⚡ Auto Scrape (① Card 1/Card 2 Pegasus·ES·Imgs match → ② On-device scrape, covers only)",
 "请拖入 ROM 文件夹（可在资源管理器里框选 / Ctrl 多选多个文件夹一起拖入）": "Drag a ROM folder here (select multiple folders in File Explorer with marquee or Ctrl and drop them together)",
 "正在上传文件，切到「游戏管理 / 商店管理」会中断当前传输。\\n确定中断传输并离开吗？": "Files are uploading. Switching to “Games / Store” interrupts the current transfer.\\nLeave and interrupt transfer?",
 "<div class=\"warnbox\">这是 BananaOS 系统自带的内置应用：「": "<div class=\"warnbox\">This is a built-in app that ships with BananaOS: “",
 "”只是把它从掌机菜单里去掉，不会删除系统文件，之后随时可以在商店里重新「恢复」。</p>": "” only removes it from the menu and does not delete system files. You can always “Restore” it in the store later.</p>",
 "<div class=\"warnbox\">这个应用没有为当前掌机机型提供版本（支持的机型：": "<div class=\"warnbox\">This app does not provide a build for the current handheld model (supported models: ",
 "<span class=\"sp\"></span><span class=\"sub\">可补 ": "<span class=\"sp\"></span><span class=\"sub\">Can fetch ",
 "正在上传游戏文件，离开本页会中断当前传输（当前未传完的文件会取消，已经传完的不会受影响）。": "Game files are uploading. Leaving this page interrupts the current transfer (unfinished files cancel; completed ones are unaffected).",
 "<a class=\"btn\" href=\"#\" data-act=\"dl\">⬇ 下载</a>": "<a class=\"btn\" href=\"#\" data-act=\"dl\">⬇ Download</a>",
 "<button class=\"btn sm\" disabled>✓ 已安装</button>": "<button class=\"btn sm\" disabled>✓ Installed</button>",
 "<div class=\"block\"><h4>简介</h4><div class=\"text\">": "<div class=\"block\"><h4>Summary</h4><div class=\"text\">",
 "<div class=\"asd-t\">刮削类型</div><div class=\"asd-opt\">": "<div class=\"asd-t\">Scrape Types</div><div class=\"asd-opt\">",
 "<div class=\"asd-t\">刮削阶段</div><div class=\"asd-opt\">": "<div class=\"asd-t\">Scrape Stages</div><div class=\"asd-opt\">",
 "<div class=\"block\"><h4>详细说明</h4><div class=\"text\">": "<div class=\"block\"><h4>Description</h4><div class=\"text\">",
 " 的 ROM，按随包索引（由素材汇总表 xlsx 生成，中文名 / 英文名 / 别名）匹配素材库条目：": " ROMs against the bundled index (generated from asset spreadsheet; Chinese / English / aliases) to match asset library entries:",
 "<div class=\"block\"><h4>应用截图</h4><div class=\"shots\">": "<div class=\"block\"><h4>Screenshots</h4><div class=\"shots\">",
 "未选择素材（Imgs / 天马 media / ES-DE downloaded_media / SaveDeck）": "No assets selected (Imgs / Pegasus media / ES-DE downloaded_media / SaveDeck)",
 " 张图写入卡上 roms/<平台>/media/（只写缺的槽位，已有同名图会被覆盖为素材库原图）。继续？": " images will be written to roms/<platform>/media/ on the card (only fills chosen slots; existing same-name images are overwritten with library originals). Continue?",
 "\"></span><span style=\"opacity:.7\">主题强调色</span></div>": "\"></span><span style=\"opacity:.7\">Theme accent color</span></div>",
 "<div class=\"block\"><h4>版本更新说明</h4><div class=\"text\">": "<div class=\"block\"><h4>Release Notes</h4><div class=\"text\">",
 "<div class=\"sres-hd\">没找到。换个关键词，或者勾上「整张卡」从最外层找。</div>": "<div class=\"sres-hd\">Not found. Try another keyword, or check “Whole card” to search from the outermost root.</div>",
 "」？\\n\\n将把掌机主菜单切换到 Edge 3D 界面并立即重载（点「恢复默认主题」或重启掌机回原版）。": "”?\\n\\nThis switches the main menu to the Edge 3D interface and reloads immediately (click “Restore Default Theme” or reboot the handheld to return to stock).",
 "可一次选择多个主题 ZIP；也支持内含多级 ZIP 的合集包（上传后勾选批量导入；导入不会自动应用主题）": "You can select multiple theme ZIPs at once; collection packs with multi-level nested ZIPs are also supported (check items after upload for batch import; importing does not auto-apply themes)",
 "<div class=\"card impcard\"><div class=\"imphead\">⏳ 正在导入": "<div class=\"card impcard\"><div class=\"imphead\">⏳ Importing",
 "<div class=\"empty\" style=\"grid-column:1/-1\">没有符合条件的应用": "<div class=\"empty\" style=\"grid-column:1/-1\">No apps match",
 "<div class=\"empty\">卡上没有扫描到 GB/GBC/GBA/NDS 的 ROM。</div>": "<div class=\"empty\">No GB/GBC/GBA/NDS ROMs scanned on the card.</div>",
 "roms/&lt;平台&gt;/media/box/&lt;ROM名&gt;.&lt;png|jpg&gt;": "roms/&lt;Platform&gt;/media/box/&lt;ROMName&gt;.&lt;png|jpg&gt;",
 "将依次执行：① 卡1/卡2 天马/ES/Imgs 素材匹配（只补封面）→ ② 机内刮削（只保留封面）。继续？": "Will run in order: ① Card 1/Card 2 Pegasus/ES/Imgs asset match (covers only) → ② On-device scrape (covers only). Continue?",
 "恢复默认主题？\\n\\n将把主题设置还原为默认（dark）并立即刷新主菜单；已经安装到主题库的主题文件会保留。": "Restore default theme?\\n\\nResets theme setting to default (dark) and refreshes main menu immediately. Theme files already installed in the library are kept.",
 "\" alt=\"\" onerror=\"this.parentNode.textContent=\\'无预览\\'\">": "\" alt=\"\" onerror=\"this.parentNode.textContent='No Preview'\">",
 "<button class=\"btn\" onclick=\"closeDetail()\">关闭</button>": "<button class=\"btn\" onclick=\"closeDetail()\">Close</button>",
 "）吗？</p><p>应用本体及其磁贴会从掌机移除；应用保存的数据（如存档、缓存、设置）按商店规则保留。</p>": ") ?</p><p>The app and its tile are removed from the handheld. App data (such as saves, cache, settings) is kept per store rules.</p>",
 "</code>）吗？</p><p>目录里所有文件以及对应的磁贴 / 菜单条目都会被一起删除，且无法恢复。</p>": "</code>)? </p><p>All files in this folder plus its tile / menu entry will be deleted and cannot be recovered.</p>",
 "<th style=\"text-align:right\">操作</th></tr></thead><tbody>": "<th style=\"text-align:right\">Actions</th></tr></thead><tbody>",
 "<div class=\"empty\" style=\"padding:6px\">当前平台/搜索下没有游戏</div>": "<div class=\"empty\" style=\"padding:6px\">No games under current platform/search</div>",
 "<div class=\"empty\">还没有安装任何商店应用。去「🌐 在线商店」看看有什么可以装的吧。</div>": "<div class=\"empty\">No store apps installed yet. Visit “🌐 Online Store” to see what you can install.</div>",
 "请选择本地封面素材文件夹（天马 media / ES-DE downloaded_media / SaveDeck）": "Please choose a local cover asset folder (Pegasus media / ES-DE downloaded_media / SaveDeck)",
 "<a class=\"x\" href=\"#\" data-act=\"close\">✕ 关闭，回到文件列表</a></div>": "<a class=\"x\" href=\"#\" data-act=\"close\">✕ Close and back to file list</a></div>",
 " <span class=\"chip def\" title=\"随应用预置的默认主题，不能删除\">🔒 默认主题</span>": " <span class=\"chip def\" title=\"Default theme bundled with app; cannot be deleted\">🔒 Default Theme</span>",
 "这个文件夹里没找到可用的封面素材（Imgs / 天马 media / ES-DE downloaded_media / SaveDeck）": "No usable cover assets in this folder (Imgs / Pegasus media / ES-DE downloaded_media / SaveDeck)",
 "，导入后在本地主题列表点「应用主题」才会生效。「恢复默认」把主题设置还原为默认并立即生效（保留已安装的主题文件）。默认主题 ": ", and becomes active only after you click “Apply Theme” in Local Themes after import. “Restore Default” resets theme settings to default immediately (keeps installed theme files). Default theme ",
 "\" onclick=\"delTheme(this.getAttribute(\\'data-f\\'))\">删除</button>": "\" onclick=\"delTheme(this.getAttribute('data-f'))\">Delete</button>",
 "<table><thead><tr><th>名称</th><th>位置</th><th>大小</th><th>修改时间</th>": "<table><thead><tr><th>Name</th><th>Location</th><th>Size</th><th>Modified</th>",
 "在线目录：BananaLinux 仓库 china-edition 分支（zjz1012/BananaLinux）的商店应用目录": "Online catalog: BananaLinux repository upstream store catalog (Bananalinux/BananaLinux, main branch)",
 "没有找到 BananaOS 商店管理器（rocknixds-store）：当前环境无法在线安装商店应用，只能查看与清理本地目录。": "BananaOS Store Manager (rocknixds-store) not found: online store installs are unavailable in this environment; you can only view and clean local folders.",
 "<div class=\"asd-t\">游戏 <span class=\"sub\" id=\"asdCnt\"></span></div>": "<div class=\"asd-t\">Games <span class=\"sub\" id=\"asdCnt\"></span></div>",
 "HTTPS 自签证书首次访问请点「高级 → 继续访问」· 单次上传上限 4G · 根目录：卡1=/data，卡2=/run/sd2": "For first visit to self-signed HTTPS, click “Advanced → Proceed” · Single upload limit 4 GB · Root dirs: Card 1=/data, Card 2=/run/sd2",
 "选择之前用「一键备份配置」生成的 zip（或相同结构的 zip）。按 zip 里的相对路径解压写入所选卡根目录，同名文件会被覆盖。": "Choose a zip previously generated by “One-Click Backup” (or a zip with the same structure). Extracts and writes to the chosen card's root by relative path inside the zip; same-name files are overwritten.",
 "\" onclick=\"themeDetail(this.getAttribute(\\'data-f\\'))\">详情</button>": "\" onclick=\"themeDetail(this.getAttribute('data-f'))\">Details</button>",
 "<div class=\"asd-t\">平台（可多选）</div><div class=\"asd-chips\" id=\"asdSys\">": "<div class=\"asd-t\">Platforms (multi-select)</div><div class=\"asd-chips\" id=\"asdSys\">",
 "\n  游戏管理页「3. 游戏列表与操作」右上角也有同款「⚡ 自动刮削」按钮（写入当前选中的卡）。点「开始自动刮削」会先弹出二次菜单：可选择": "\n  There is also an identical “⚡ Auto Scrape” button at the top-right of “3. Game List & Actions” on the Game Library page (writes to the currently selected card). Clicking “Start Auto Scrape” opens a sub-menu where you can choose",
 "<button class=\"btn sm\" disabled title=\"默认主题随应用预置，不能删除\">🔒 不可删除</button>": "<button class=\"btn sm\" disabled title=\"Default theme is bundled with app and cannot be deleted\">🔒 Cannot Delete</button>",
 "弹出二次菜单选择平台 / 游戏 / 刮削阶段；顺序：① 卡1/卡2 天马·ES·Imgs 素材匹配 → ② 机内刮削，只补封面，已有图不覆盖": "Opens a sub-menu to choose platforms / games / scrape stages. Order: ① Card 1/Card 2 Pegasus·ES·Imgs match → ② On-device scrape. Covers only; existing images are never overwritten",
 "） · 位于 /data/roms/ports，图标自动识别自 images/ 与同名图片</div><div class=\"lwrap\">": ") · Located in /data/roms/ports; icon auto-detected from images/ and same-name pictures</div><div class=\"lwrap\">",
 "<button class=\"btn sm\" type=\"button\" onclick=\"asdAll(true)\">全选当前</button>": "<button class=\"btn sm\" type=\"button\" onclick=\"asdAll(true)\">Select Current</button>",
 "选择框一次只能点一个目录：可多次点按钮累加；或选上级目录后勾选多个子文件夹；也可在资源管理器里框选 / Ctrl 多选多个文件夹，直接拖到本卡片。": "The folder picker selects one folder per click: click the button multiple times to add more; or pick a parent folder and check multiple subfolders; or marquee-select / Ctrl-select multiple folders in File Explorer and drop them directly onto this card.",
 "<button class=\"opc\" data-act=\"copy\" title=\"复制，然后到目标文件夹点「📋 粘贴」\">复制</button>": "<button class=\"opc\" data-act=\"copy\" title=\"Copy, then go to the target folder and click “📋 Paste”\">Copy</button>",
 "<button type=\"button\" class=\"btn\" onclick=\"closeThemeDetail()\">关闭</button>": "<button type=\"button\" class=\"btn\" onclick=\"closeThemeDetail()\">Close</button>",
 "，已有同名图不覆盖；只写缺的封面；每个文件 fsync + 原子替换，整批 os.sync 落盘。只接受 PNG/JPG（WebP 需先在电脑转换）。\n ": ", existing same-name images are not overwritten; only missing covers are written; each file is fsynced + atomically replaced, with os.sync at the end of batch. Only PNG/JPG accepted (convert WebP on PC first).\n ",
 "<button class=\"opc\" data-act=\"move\" title=\"移动（剪切），然后到目标文件夹点「📋 粘贴」\">移动</button>": "<button class=\"opc\" data-act=\"move\" title=\"Move (cut), then go to the target folder and click “📋 Paste”\">Move</button>",
 "<div class=\"empty\" style=\"grid-column:1/-1\">还没有商店目录数据。点右上角「🔄 刷新商店目录」联网获取。</div>": "<div class=\"empty\" style=\"grid-column:1/-1\">No store catalog data yet. Click “🔄 Refresh Store Catalog” at top-right to fetch online.</div>",
 "<button class=\"btn sm\" type=\"button\" onclick=\"asdAll(false)\">清空当前</button></div>": "<button class=\"btn sm\" type=\"button\" onclick=\"asdAll(false)\">Clear Current</button></div>",
 "<button type=\"button\" class=\"btn pri\" onclick=\"themeDetailApply()\">应用主题</button>": "<button type=\"button\" class=\"btn pri\" onclick=\"themeDetailApply()\">Apply Theme</button>",
 "</span> <span class=\"sub\">仍可查看匹配结果；把素材包放到 /data/media_src/ 后再点「扫描并匹配」即可写入。</span>": "</span> <span class=\"sub\">You can still view match results; put asset packs in /data/media_src/ and click “Scan & Match” to write them.</span>",
 "<button class=\"btn sm\" disabled title=\"不能卸载正在运行的 BananaFileManager 自身\">卸载</button>": "<button class=\"btn sm\" disabled title=\"Cannot uninstall the running BananaFileManager itself\">Uninstall</button>",
 "<button type=\"button\" class=\"btn danger\" onclick=\"themeDetailDelete()\">删除</button>": "<button type=\"button\" class=\"btn danger\" onclick=\"themeDetailDelete()\">Delete</button>",
 "设备上的断点缓存还留着。点「继续传输」会直接打开系统文件框（上次是文件夹就开文件夹框，\n    是散文件就开多选框），按上次的目标目录接着传；已经传上去的部分不会重传。": "Resume cache on this device is still kept. Clicking “Resume Transfer” opens the system file picker directly (folder picker if it was folders last time, multi-select picker for loose files) and continues to the same target folder; files already uploaded are not re-sent.",
 "没有发现可用的封面图（Imgs 同名图、天马 boxfront / logo、ES-DE covers / marquees 或 SaveDeck savedeck.toml + cover）": "No usable cover images found (Imgs same-name covers, Pegasus boxfront / logo, ES-DE covers / marquees, or SaveDeck savedeck.toml + cover)",
 "</div></div><button type=\"button\" class=\"btn sm\" onclick=\"closeThemeDetail()\">关闭</button>": "</div></div><button type=\"button\" class=\"btn sm\" onclick=\"closeThemeDetail()\">Close</button>",
 "<div class=\"empty\">主题库还是空的：到「🌐 在线主题」点「下载安装」，或点上方「📥 导入本地主题」，主题会自动解压安装到 /data/banana/themes。</div>": "<div class=\"empty\">Theme library is empty: click “Download & Install” in “🌐 Online Themes”, or click “📥 Import Local Theme” above; themes auto-extract into /data/banana/themes.</div>",
 "</b> 个主题（已自动识别多级嵌套 ZIP）。勾选后点「导入选中」：逐个解压覆盖到主题目录并登记（不保留 ZIP）；<b>导入不会自动切换当前主题</b>，完成后再到本地主题列表点「应用主题」。</div>": "</b> themes found (multi-level nested ZIPs auto-recognized). Check items and click “Import Selected”: extracts into theme folder and registers one by one (ZIPs not kept); <b>importing does not switch the current theme</b>. After completion, click “Apply Theme” in Local Themes.</div>",
 "<div style=\"text-align:right;margin-top:8px\"><button class=\"btn sm\" onclick=\"$(\\'impRes\\').innerHTML=\\'\\'\">关闭</button></div></div>": "<div style=\"text-align:right;margin-top:8px\"><button class=\"btn sm\" onclick=\"$('impRes').innerHTML=''\">Close</button></div></div>",
 "<div style=\"font-weight:700;font-size:15px\">📦 批量选择导入</div><div style=\"font-size:12.5px;opacity:.78;margin-top:4px;line-height:1.55\">在压缩包里找到 <b>": "<div style=\"font-weight:700;font-size:15px\">📦 Batch Select & Import</div><div style=\"font-size:12.5px;opacity:.78;margin-top:4px;line-height:1.55\">Found in archive <b>",
 "<div class=\"row\" style=\"gap:6px;margin-bottom:4px\"><input id=\"asdQ\" type=\"search\" placeholder=\"搜索游戏名（当前平台内）\" oninput=\"asdSearch(this.value)\" value=\"": "<div class=\"row\" style=\"gap:6px;margin-bottom:4px\"><input id=\"asdQ\" type=\"search\" placeholder=\"Search game name (within current platform)\" oninput=\"asdSearch(this.value)\" value=\"",
 "<div class=\"empty\">还没有本地 Ports 游戏。<br>点上方「🧩 导入 Ports」选择 Ports 压缩包（.zip，支持多级目录与嵌套 ZIP），导入后会自动放到 <code>/data/roms/ports/</code> 并生成图标，在掌机 Ports 栏显示。</div>": "<div class=\"empty\">No local Ports games yet.<br>Click “🧩 Import Ports” above to choose a Ports archive (.zip, multi-level folders and nested ZIPs supported). After import it is placed in <code>/data/roms/ports/</code> with an icon and shown in the handheld Ports tab.</div>",
 "<div style=\"font-size:12px;opacity:.65;margin-bottom:4px\">主题说明</div><div style=\"font-size:13.5px;line-height:1.7;white-space:pre-wrap;word-break:break-word\">": "<div style=\"font-size:12px;opacity:.65;margin-bottom:4px\">Theme Description</div><div style=\"font-size:13.5px;line-height:1.7;white-space:pre-wrap;word-break:break-word\">",
 "（每个 JSON 即一个已安装主题），排版与在线主题一致（卡片 + 预览图）：先在在线索引里匹配预览截图，没有就在已解压的主题文件里找图（主界面截图 / 背景图 / logo）。「应用主题」切换 theme 设置并立即刷新主菜单；「删除」移除该主题的 JSON 与它安装的文件；「📥 导入本地主题」可一次选择多个主题 ZIP 批量导入，也支持": " (each JSON is one installed theme), laid out like Online Themes (cards + preview image): preview screenshots are matched from the online index first, then images inside extracted theme files (home screenshot / background / logo) are used if not found. “Apply Theme” switches the theme setting and refreshes the main menu immediately; “Delete” removes the theme's JSON and its installed files; “📥 Import Local Theme” imports multiple theme ZIPs at once and also supports",
 " 的国区商店目录（catalog.json），并自动叠加中文汉化（catalog.zh-CN.json），不受系统内置商店刷新影响。刷新走 GitHub 镜像加速（gh-proxy / jsDelivr / ghfast），几秒内完成；网络不通时用随应用发布的国区目录副本。安装包优先走 GitHub 镜像（gh-proxy.com → ghfast.top），不通再走直连；校验与安装交给掌机自带的商店管理器完成。「📥 导入本地应用」「🧩 导入 Ports」可导入 ZIP 压缩包：自动识别多级目录，支持压缩包里再套压缩包（最多 4 层）；应用放到 ": " upstream catalog (catalog.json) directly from BananaLinux/BananaLinux (main branch) without mirrors and without affecting the built-in store's catalog. Catalog and packages connect directly to raw.githubusercontent.com, api.github.com and github.com; when offline, a bundled upstream catalog snapshot is used as fallback. “📥 Import Local App” and “🧩 Import Ports” import ZIP archives: multi-level folders and nested ZIPs (up to 4 levels) are auto-recognized; apps go to ",
 "<button type=\"button\" class=\"btn sm\" onclick=\"impPickAll(true)\">全选</button><button type=\"button\" class=\"btn sm\" onclick=\"impPickAll(false)\">全不选</button><button type=\"button\" class=\"btn sm\" onclick=\"impPickNew()\">仅未安装</button><span id=\"impPickCnt\" style=\"opacity:.7;margin-left:auto\"></span>": "<button type=\"button\" class=\"btn sm\" onclick=\"impPickAll(true)\">All</button><button type=\"button\" class=\"btn sm\" onclick=\"impPickAll(false)\">None</button><button type=\"button\" class=\"btn sm\" onclick=\"impPickNew()\">Not Installed Only</button><span id=\"impPickCnt\" style=\"opacity:.7;margin-left:auto\"></span>",
 "选电脑上的 ROM 文件夹和素材 / 封面文件夹，页面里识别平台、匹配封面，再和掌机 roms 对比；选 ROM 文件夹时会自动寻找并匹配其中的封面素材，也可另选素材文件夹；素材支持 Imgs 同名封面（&lt;平台&gt;/Imgs）、天马 media、ES-DE downloaded_media、SaveDeck（savedeck.toml + media/&lt;游戏&gt;/cover）。支持列表 / 封面墙、搜索与平台筛选、多选 / 反选、手动封面、WebP 转 PNG、失败重试；缺的项目勾上后传输（复用 4MB 分片上传，掌机下屏看进度，可暂停 / 取消）；勾选已有游戏后点「删除所选」可从掌机删 ROM 或仅删封面；也可切到「掌机已有 ROM」不选本地目录，直接查看 / 清理卡上已有 ROM 与封面，点「匹配封面」时也可直接选择本地素材文件夹，给卡上缺封面的游戏补图。": "Choose local ROM folders and asset/cover folders on your computer; the page detects platforms, matches covers, and compares with the handheld's roms. Choosing a ROM folder auto-finds cover assets inside it, or pick an asset folder separately; assets support Imgs same-name covers (&lt;platform&gt;/Imgs), Pegasus media, ES-DE downloaded_media, and SaveDeck (savedeck.toml + media/<game>/cover). Supports list / cover wall view, search & platform filters, multi-select / invert, manual covers, WebP to PNG, and retrying failures. Missing items can be checked and transferred (reuses 4 MB chunked upload, shows progress on bottom screen, supports pause / cancel). Check existing games and click “Delete Selected” to remove ROMs or only covers from the handheld. Switch to “ROMs on Handheld” without choosing local folders to view / clean existing ROMs & covers on the card directly; clicking “Match Covers” also lets you pick a local asset folder to fill missing covers on the card.",
 "封面目标路径：roms/&lt;平台&gt;/media/box/&lt;名字&gt;.&lt;png|jpg&gt;（字标在 media/label）。掌机上已有同名 ROM 时跳过 ROM，只补缺的封面 / 字标；WebP 会在浏览器里转成 PNG。右上角「⚡ 自动刮削」会先弹出二次菜单选择平台 / 游戏 / 刮削阶段，依次执行：① 卡1/卡2 内部天马 · ES-DE · Imgs 素材匹配 → ② 机内刮削，只补缺失的封面；两卡 roms/&lt;平台&gt;/Imgs 也是封面。手动封面只影响本次上传；要从掌机清理，先勾选游戏再点「删除所选」（可选仅删封面或删 ROM 与封面）。切到「掌机已有 ROM」可不选本地目录，直接列出卡上已有游戏与封面并清理；点「匹配封面」可单独选择本地素材文件夹匹配封面（也可用第 1 段已选素材），不动 ROM 与已有封面。": "Cover target path: roms/<platform>/media/box/<name>.<png|jpg> (logos in media/label). If the handheld already has a same-name ROM, the ROM is skipped and only missing covers / logos are filled; WebP is converted to PNG in the browser. “⚡ Auto Scrape” at top-right first opens a sub-menu to choose platforms / games / scrape stages, then runs: ① Card 1/Card 2 internal Pegasus · ES-DE · Imgs asset match → ② On-device scrape, filling only missing covers; Imgs in roms/<platform>/Imgs on both cards also counts as covers. Manual covers only affect this upload; to clean from the handheld, check games first and click “Delete Selected” (choose covers only or ROMs & covers). Switching to “ROMs on Handheld” lists existing games and covers on the card without local folders so you can clean directly; clicking “Match Covers” matches a local asset folder separately (or uses assets from section 1) without touching ROMs or existing covers.",
 "/g,'<code>$1</code>');\n s=s.replace(/!\\[([^\\]]*)\\]\\(([^)\\s]+)\\)/g,function(m,a,u){return '<span style=\"color:#8b9aab\">[图片：'+a+']</span>'});\n s=s.replace(/\\[([^\\]]+)\\]\\(([^)\\s]+)\\)/g,function(m,t,u){\n  return /^(https?:|\\/|#|\\.)/i.test(u)?'<a href=\"'+u+'\" target=\"_blank\" rel=\"noopener\">'+t+'</a>':t});\n s=s.replace(/\\*\\*([^*]+)\\*\\*/g,'<strong>$1</strong>').replace(/__([^_]+)__/g,'<strong>$1</strong>');\n s=s.replace(/~~([^~]+)~~/g,'<del>$1</del>');\n s=s.replace(/(^|[^*])\\*([^*\\n]+)\\*/g,'$1<em>$2</em>');\n return s;\n}\nfunction mdToHtml(src){\n let lines=String(src||'').replace(/\\r\\n?/g,'\\n').split('\\n'),out=[],i,list=null,inCode=false,code=[];\n function closeList(){if(list){out.push('</'+list+'>');list=null}}\n for(i=0;i<lines.length;i++){\n  let ln=lines[i];\n  if(/^\\s*": "[image: ",
 "已卸载": "Uninstalled",
 "名称无效": "Invalid name",
 "文件过大": "File too large",
 "未知平台": "Unknown platform",
 "未知接口": "Unknown API",
 "未知操作": "Unknown action",
 "未知槽位": "Unknown slot",
 "路径无效": "Invalid path",
 "路径非法": "Invalid path",
 "分片未收全": "Chunks incomplete",
 "已取消下载": "Download canceled",
 "已取消任务": "Task canceled",
 "文件不存在": "File not found",
 "文件名无效": "Invalid filename",
 "目录不存在": "Folder not found",
 "目录名无效": "Invalid folder name",
 "请求体为空": "Request body is empty",
 "上传内容为空": "Upload content is empty",
 "保存内容为空": "Content to save is empty",
 "分片参数无效": "Invalid chunk parameters",
 "文件大小无效": "Invalid file size",
 "无效的选择项": "Invalid selection",
 "源文件不存在": "Source file does not exist",
 "ROM 名非法": "Invalid ROM name",
 "不能写入文件夹": "Cannot write to a folder",
 "不能操作根目录": "Cannot operate on root directory",
 "同名文件已存在": "A file with the same name already exists",
 "商店目录已刷新": "Store catalog refreshed",
 "未知的导入类型": "Unknown import type",
 "素材库缺这张图": "Missing this image in asset library",
 "这张卡没有插入": "This card is not inserted",
 "上传中断，请重试": "Upload interrupted; please retry",
 "主题 ID 无效": "Invalid theme ID",
 "名称无效或已存在": "Invalid name or already exists",
 "应用 ID 无效": "Invalid app ID",
 "没有收到备份文件": "No backup file received",
 "没有收到文件内容": "No file content received",
 "没有要写入的项目": "Nothing to write",
 "没有选中任何东西": "Nothing selected",
 "目标文件夹不存在": "Target folder does not exist",
 "Ports 名称无效": "Invalid Ports name",
 "一次最多 200 个": "Up to 200 at a time",
 "无 boundary": "Missing boundary",
 "没有自动找到素材目录": "Asset directory not found automatically",
 "没有选择要备份的内容": "No content selected to back up",
 "没有选择要导入的主题": "No themes selected to import",
 "没有选择要导入的内容": "Nothing selected to import",
 "素材源缺该平台/槽位": "Slot/platform missing in asset source",
 "缺少 content": "Missing content field",
 "请输入要搜索的关键词": "Please enter a search keyword",
 "商店目录里没有这个应用": "App not found in store catalog",
 "它已经在这个文件夹里了": "It is already in this folder",
 "没有正在进行的商店任务": "No store task currently running",
 "目录不在商店应用目录内": "Folder is outside store apps directory",
 "不是有效的 ZIP 文件": "Not a valid ZIP file",
 "不能复制 / 移动根目录": "Cannot copy / move the root directory",
 "主题包缺少入口 JSON": "Theme pack is missing entry JSON",
 "应用名无法生成合法目录名": "Cannot generate a valid folder name from app name",
 "当前没有运行中的刮削任务": "No running scrape task",
 "请求体不是合法 JSON": "Request body is not valid JSON",
 "需要 multipart": "Requires multipart",
 "不是有效的 ZIP 压缩包": "Not a valid ZIP archive",
 "不能把文件夹放进它自己里面": "Cannot move a folder into itself",
 "已有刮削任务在运行，请稍候": "Another scrape task is running; please wait",
 "这张卡没有插入或目录不存在": "Card is not inserted or directory does not exist",
 "这是文件夹，不能当文本编辑": "This is a folder and cannot be edited as text",
 "下载失败：无法准备本地安装包": "Download failed: could not prepare local install package",
 "不是有效的 zip 备份文件": "Not a valid zip backup file",
 "提交内容不是有效的 JSON": "Submitted content is not valid JSON",
 "请求体太大（上限 1 MB）": "Request body too large (limit 1 MB)",
 "这个 Ports 游戏不存在": "This Ports game does not exist",
 "选中的目录里没有可备份的文件": "No files to back up in selected folders",
 "主题包太大（上限 64 MB）": "Theme pack too large (limit 64 MB)",
 "压缩包无法解压，或里面没有任何文件": "Archive cannot be extracted or contains no files",
 "掌机临时空间不足，无法接收这个备份": "Not enough temporary space on handheld to receive this backup",
 "胖头鱼魔改主题包缺少入口 JSON": "Pangtouyu mod theme pack is missing entry JSON",
 "文件名无效（需要 .zip 主题包）": "Invalid filename (requires a .zip theme pack)",
 "正在检查各应用最新版本（并行加速）…": "Checking latest version of each app (parallel acceleration)…",
 "部分仓库版本信息不可用，保留原有缓存": "Version info for some repositories unavailable; keeping existing cache",
 "在线目录暂不可用，已使用随包国区目录副本": "Online catalog unavailable; using bundled upstream catalog snapshot",
 "备份文件已过期，请重新选择 zip 文件": "Backup file expired; please choose the zip file again",
 "所选平台/游戏范围内没有可刮削的 ROM": "No ROMs available to scrape within selected platform/game range",
 "至少选择一个刮削阶段（本地匹配 / 机内刮削）": "Select at least one scrape stage (Local match / On-device scrape)",
 "这是商店目录里的应用，请用「卸载」交给商店管理器处理": "This app is listed in the store catalog; use “Uninstall” so the store manager handles it",
 "主题已过期或不存在（临时文件已清理），请重新上传压缩包": "Theme pack expired or no longer exists (temporary files cleaned); please upload the archive again",
 "至少选择一个刮削类型（封面 / 实体卡带 / 卡带标签）": "Select at least one scrape type (Cover / Cartridge shell / Cartridge label)",
 "默认主题不能删除（默认主题随应用预置，始终保留在主题库里）": "Default theme cannot be deleted (bundled default theme is always kept in theme library)",
 "不能卸载正在运行的 BananaFileManager 自身": "Cannot uninstall the running BananaFileManager itself",
 "掌机上没有找到 /usr/bin/banana-scrape": "/usr/bin/banana-scrape not found on handheld",
 "这个主题正在使用中，请先应用其他主题或点「恢复默认」后再删除": "This theme is currently in use; apply another theme or click “Restore Default” before deleting it",
 "正在从国区 china-edition 拉取商店目录（镜像加速）…": "Fetching store catalog directly from upstream BananaLinux (main)…",
 "没有找到启动脚本（需要 launch.sh / <名称>.sh 等）": "Launch script not found (needs launch.sh / <name>.sh etc.)",
 "无法连接商店目录（网络离线或 GitHub 访问超时），已保留本地缓存": "Cannot reach store catalog (offline or GitHub access timeout); local cache kept",
 "没有找到 BananaOS 商店管理器（rocknixds-store）": "BananaOS Store Manager (rocknixds-store) not found",
 "还没有安装 Edge 3D 应用：请先「导入本地主题」上传胖头鱼魔改主题包 ZIP": "Edge 3D app is not installed yet: click “Import Local Theme” and upload the Pangtouyu mod theme pack ZIP first",
 "已": "",
 "正在": "",
 "张": "",
 "共 ": "Total ",
 "有 ": "Found ",
 "第 ": "#",
 "约 ": "~",
 "这 ": "this ",
 " 分 ": " min ",
 "： ": ": ",
 "移动中": "Moving",
 "复制中": "Copying",
 "卡1 (未插入)": "Card 1 (not inserted)",
 "卡2 (未插入)": "Card 2 (not inserted)",
 "<span style=\"color:#8b9aab\">[图片: ": "<span style=\"color:#8b9aab\">[Image: ",
 "上传文件, 切到“游戏管理 / 商店管理”会中断当前传输。\n确定中断传输并离开吗？": "Files are uploading. Switching to \"Games / Store\" interrupts the current transfer.\nLeave and interrupt transfer?",
 "')\">⬆ 更新到 ": "')\">⬆ Update to ",
 "',event)\">⬆ 更新</button>": "',event)\">⬆ Update</button>",
 "',event)\">卸载</button>": "',event)\">Uninstall</button>",
 "',event)\">详情</button>": "',event)\">Details</button>",
 "\" alt=\"\" onerror=\"this.parentNode.textContent='无预览'\">": "\" alt=\"\" onerror=\"this.parentNode.textContent='No Preview'\">",
 "\" onclick=\"delTheme(this.getAttribute('data-f'))\">删除</button>": "\" onclick=\"delTheme(this.getAttribute('data-f'))\">Delete</button>",
 "\" onclick=\"themeDetail(this.getAttribute('data-f'))\">详情</button>": "\" onclick=\"themeDetail(this.getAttribute('data-f'))\">Details</button>",
 "」？\n\n将把当前主题切换为它 (写入 theme 设置)并立即刷新掌机主菜单。": "”?\n\nThis switches the current theme to it (writes theme setting) and immediately refreshes the handheld main menu.",
 "」？\n\n将把掌机主菜单切换到 Edge 3D 界面并立即重载 (点“恢复默认主题”或重启掌机回原版)。": "”?\n\nThis switches the main menu to the Edge 3D interface and reloads immediately (click “Restore Default Theme” or reboot to return to stock).",
 "恢复默认主题？\n\n将把主题设置还原为默认 (dark)并立即刷新主菜单; 经安装到主题库的主题文件会保留。": "Restore default theme?\n\nResets theme setting to default (dark) and refreshes main menu immediately. Installed theme files in the library are kept.",
 "代码 %d": "Code %d",
 "镜像 %s": "Mirror %s",
 "已安装 %s": "Installed %s",
 "退出码 %s": "Exit code %s",
 "任务出错：%s": "Task error: %s",
 "内部错误：%s": "Internal error: %s",
 "写入失败：%s": "Write failed: %s",
 "删除失败：%s": "Delete failed: %s",
 "备用源（%s）": "Fallback source (%s)",
 "导入失败：%s": "Import failed: %s",
 "已更新到 %s": "Updated to %s",
 "已选 %d 个": "Selected %d items",
 "扫描失败：%s": "Scan failed: %s",
 "收尾失败：%s": "Finalize failed: %s",
 "无法写入：%s": "Cannot write: %s",
 "索引完成：%s": "Index complete: %s",
 "解压失败：%s": "Extract failed: %s",
 "读取失败：%s": "Read failed: %s",
 "需要系统 %s": "Requires OS %s",
 "%s（校验不一致）": "%s (checksum mismatch)",
 "主源（代理 %s）": "Primary (proxy %s)",
 "主源（直连 %s）": "Primary (direct %s)",
 "主题安装失败：%s": "Theme install failed: %s",
 "读取备份失败：%s": "Failed to read backup: %s",
 "%d 个主题导入失败": "%d themes failed to import",
 "主题包下载失败：%s": "Theme pack download failed: %s",
 "压缩包路径越界：%s": "Archive path traversal: %s",
 "找到 %s / %s": "Found %s / %s",
 "素材目录不存在：%s": "Asset folder does not exist: %s",
 "curl 退出码 %d": "curl exit code %d",
 "内容太大（上限 %s）": "Content too large (limit %s)",
 "写入临时文件失败：%s": "Failed to write temp file: %s",
 "写入临时清单失败：%s": "Failed to write temp manifest: %s",
 "写入应用目录失败：%s": "Failed to write app folder: %s",
 "写入磁贴脚本失败：%s": "Failed to write tile script: %s",
 "创建临时目录失败：%s": "Failed to create temp folder: %s",
 "商店任务执行出错：%s": "Store task error: %s",
 "在线索引解析失败：%s": "Failed to parse online index: %s",
 "素材库条目不存在：%s": "Asset library entry does not exist: %s",
 "解压 %s 失败：%s": "Failed to extract %s: %s",
 "账号: %s / %s": "Account: %s / %s",
 "使用卡上缓存索引（%s）": "Using cached index on card (%s)",
 "刷新失败（退出码 %s）": "Refresh failed (exit code %s)",
 "压缩包里有符号链接：%s": "Archive contains a symlink: %s",
 "压缩包里有绝对路径：%s": "Archive contains an absolute path: %s",
 "压缩包里有非法路径：%s": "Archive contains an invalid path: %s",
 "商店管理器无法运行：%s": "Store manager cannot run: %s",
 "商店管理器返回错误：%s": "Store manager returned an error: %s",
 "找不到主题设置文件 %s": "Theme settings file not found: %s",
 "正在下载 %s（%s）…": "Downloading %s (%s)…",
 "kill %s 失败：%s": "kill %s failed: %s",
 "一次最多导入 %d 个主题": "At most %d themes can be imported at once",
 "主题库里没有这个主题：%s": "Theme not found in library: %s",
 "主题库里没有这个文件：%s": "File not found in theme library: %s",
 "在线 API 不可用：%s": "Online API unavailable: %s",
 "备份文件过大（上限 %s）": "Backup file too large (limit %s)",
 "%s（大小不符 %s/%s）": "%s (size mismatch %s/%s)",
 "在线刮削：%s（%d/%d）": "Online scrape: %s (%d/%d)",
 "在线索引里没有这个主题：%s": "Theme not found in online index: %s",
 "主题包太大（%s，上限 %s）": "Theme pack too large (%s, limit %s)",
 "写入菜单条目失败（%s）：%s": "Failed to write menu entry (%s): %s",
 "压缩包太大（%s，上限 %s）": "Archive too large (%s, limit %s)",
 "压缩包解压后太大（上限 %s）": "Archive too large after extraction (limit %s)",
 "胖头鱼魔改主题包缺少文件：%s": "Pangtouyu mod pack missing file: %s",
 "%s 连接失败（curl %d）": "%s connection failed (curl %d)",
 "压缩包文件太多（上限 %d 个）": "Too many files in archive (limit %d)",
 "在线刮削进度 %d/%d（%s）": "Online scrape progress %d/%d (%s)",
 "掌机上找不到主菜单启动脚本：%s": "Handheld main menu launcher not found: %s",
 "✘ 素材不是 PNG/JPG：%s": "✘ Asset is not PNG/JPG: %s",
 "国区目录已就绪（%s，含中文汉化）": "Catalog ready (%s)",
 "已丢弃所选范围外的新封面 %d 张": "Discarded %d new covers outside selected scope",
 "胖头鱼魔改主题包里有符号链接：%s": "Pangtouyu mod pack contains a symlink: %s",
 "胖头鱼魔改主题包里有绝对路径：%s": "Pangtouyu mod pack contains an absolute path: %s",
 "跳过无法打开的压缩包 %s（%s）": "Skipping unreadable archive %s (%s)",
 "✘ %s/%s %s 写入失败：%s": "✘ %s/%s %s write failed: %s",
 "✘ 写入失败：%s/%s %s：%s": "✘ Write failed: %s/%s %s: %s",
 "在线刮削结束：rc=%s %s %s": "Online scrape finished: rc=%s %s %s",
 "存储卡剩余空间不足（展开约需 %s）": "Not enough free space on card (needs ~%s unpacked)",
 "文件太大（上限 %s），请下载后编辑": "File too large (limit %s); download to edit",
 "缓存在线索引失败（不影响本次）：%s": "Failed to cache online index (does not affect this run): %s",
 "[cert] 沿用旧安装的证书: %s": "[cert] Reusing certificate from previous install: %s",
 "listdir /proc 失败：%s": "listdir /proc failed: %s",
 "合集包里的主题数量超过上限（%d 个）": "Too many themes in collection pack (limit %d)",
 "商店管理器没有返回结果（退出码 %s）": "Store manager returned no output (exit code %s)",
 "%s %d（封面 %d / 卡带 %d）": "%s %d (covers %d / shells %d)",
 "准备 Edge 3D 启动脚本失败：%s": "Failed to prepare Edge 3D launch script: %s",
 "压缩包展开后超过上限（%s），已停止导入": "Archive exceeds size limit after extraction (%s); import stopped",
 "压缩包展开后超过上限（%s），已停止解压": "Archive exceeds size limit after extraction (%s); extraction stopped",
 "已通过%s下载 %s（%s，平均 %s）": "Downloaded %s via %s (%s, avg %s)",
 "挂载 Edge 3D 启动脚本失败：%s": "Failed to mount Edge 3D launch script: %s",
 "运行 Edge 3D 安装注册失败：%s": "Edge 3D install registration failed: %s",
 "注册 Edge 3D 到掌机应用失败：%s": "Failed to register Edge 3D as handheld app: %s",
 "这张卡上没有 /%s，已打开这张卡的根目录": "No /%s on this card; opened card root",
 "写入 Ports 菜单条目失败（%s）：%s": "Failed to write Ports menu entry (%s): %s",
 "启动 banana-scrape 失败：%s": "Failed to start banana-scrape: %s",
 "压缩包文件数量超过上限（%d 个），已停止解压": "Archive file count exceeds limit (%d); extraction stopped",
 "Edge 3D 已安装，但写入主题入口失败：%s": "Edge 3D installed, but failed to write theme entry: %s",
 "✘ %s/%s %s 下载失败（HTTP %s）": "✘ %s/%s %s download failed (HTTP %s)",
 "在线索引缓存%s，向在线素材库读取 ROM 库…": "Online index %s; reading ROM list from online asset library…",
 "  http://%s:%d/   (明文，更快)": "  http://%s:%d/   (plain HTTP, faster)",
 "SHA256SUMS.txt 里有非法文件名：%s": "Invalid filename in SHA256SUMS.txt: %s",
 "[warn] openssl 没能生成证书: %s": "[warn] openssl could not generate certificate: %s",
 "✘ %s/%s %s 不是 PNG/JPG（%s）": "✘ %s/%s %s is not PNG/JPG (%s)",
 "合集包展开后太大（上限 %s），已停止扫描后续内容": "Collection pack exceeds size limit after extraction (%s); stopped scanning remaining items",
 "已缓存 %d/%d 个仓库的版本信息，本地快速比对": "Cached version info for %d/%d repositories; comparing locally",
 "未找到/未能通知主菜单进程（共扫描 %d 个进程）": "Main menu process not found / could not notify (scanned %d processes)",
 "这张卡上没有 /%s，已打开最近的上级目录 /%s": "No /%s on this card; opened nearest parent folder /%s",
 "%s 已下载 %s / %s（连接中断，稍后自动续传）": "%s downloaded %s / %s (connection dropped; will auto-resume shortly)",
 "启动在线刮削：%s（boxart_source=%s）": "Starting online scrape: %s (boxart_source=%s)",
 "这张卡上没有 /%s，已回到上次在这张卡的目录 /%s": "No /%s on this card; returned to last used folder on this card /%s",
 "刮削范围：平台 %s；游戏 %s；阶段 %s；类型 %s": "Scrape scope: platforms %s; games %s; stages %s; types %s",
 "目标位置已有同名但不是 Edge 3D 应用的目录：%s": "Target has a same-name folder that is not the Edge 3D app: %s",
 "读取在线 ROM 列表失败（%s HTTP %s）：%s": "Failed to read online ROM list (%s HTTP %s): %s",
 "胖头鱼魔改主题包里找不到 Edge 3D 负载目录：%s/": "Edge 3D payload folder not found in Pangtouyu mod pack: %s/",
 "主题包校验失败（sha256 不匹配，文件可能已损坏）：%s": "Theme pack checksum failed (sha256 mismatch; file may be corrupted): %s",
 "[warn] 没有证书：只监听 http://<IP>:%d/": "[warn] No certificate: listening on http://<IP>:%d/ only",
 "这是当前管理器自身：包内版本 %s 低于正在运行的 %s，不能降级覆盖": "This is the running manager itself: bundled version %s is lower than running %s; cannot downgrade",
 "胖头鱼魔改主题包校验失败：%s 与 SHA256SUMS.txt 不一致": "Pangtouyu mod pack checksum failed: %s does not match SHA256SUMS.txt",
 "已保留 %d 个应用的本地缓存版本（这次没能连上 GitHub 检查它们）": "Kept locally cached versions for %d apps (could not reach GitHub to check them)",
 "掌机自带刮削正在运行（pid %s），请等它结束，或先取消勾选「机内刮削」": "Built-in scrape is already running on the handheld (pid %s); wait for it to finish, or uncheck Online Scrape first",
 "服务器匹配已停止：已检查 %d，匹配 %d，写入封面 %d、实体卡带 %d": "Server matching stopped: checked %d, matched %d, wrote %d covers and %d cartridge shells",
 "已启用 Edge 3D 胖头鱼魔改（v%s），掌机主菜单正在切换到 Edge 3D": "Enabled Pangtouyu mod Edge 3D (v%s); handheld main menu is switching to Edge 3D",
 "已忽略在线刮削写入的标题画面 %d 张（media/label 卡带标签只走 API）": "Ignored %d title screens written by online scrape (media/label logos only via API)",
 "服务器匹配完成：检查 %d，匹配 %d，写入封面 %d、实体卡带 %d，未匹配 %d，失败 %d": "Server matching complete: checked %d, matched %d, wrote %d covers and %d cartridge shells, unmatched %d, failed %d",
 "主题包下载中断（已下载 %s / %s，网络太慢或不稳）：%s；再点一次「⬇ 下载安装」会从断点继续": "Theme download interrupted (%s / %s downloaded; network slow or unstable): %s; click Download & Install again to resume",
 "卡内素材：引擎格式 %d 张（含 Imgs %d 张）/ ES-DE %d 张 / 天马 %d 组%s": "On-card assets: engine format %d (incl. Imgs %d) / ES-DE %d / Pegasus %d sets%s",
 "没有在 %s 找到 GB/GBC/GBA/NDS媒体资源（或里面的 封面.zip / 实体卡带.zip / 卡带标签.zip）": "No GB/GBC/GBA/NDS media assets found in %s (or 封面.zip / 实体卡带.zip / 卡带标签.zip inside)",
 "%s：检查 %d 个 ROM，写入 封面 %d，失败 %d（含 Imgs 封面；只补封面，实体卡带/卡带标签只走服务器 API）": "%s: checked %d ROMs, wrote %d covers, failed %d (incl. Imgs covers; shells/logos via API only)",
 "<button class=\"edit\" onclick=\"txOpen('%s')\" title=\"打开编辑，支持 Markdown 预览\">编辑</button>": "<button class=\"edit\" onclick=\"txOpen('%s')\" title=\"Open in editor (supports Markdown preview)\">Edit</button>",
 "<span style=\"color:#8b9aab\">[图片：": "<span style=\"color:#8b9aab\">[Image: ",
 "正在上传文件，切到「游戏管理 / 商店管理」会中断当前传输。\n确定中断传输并离开吗？": "Files are uploading. Switching to “Game Manager / Store” interrupts the current transfer.\nLeave and interrupt transfer?",
 "」？\n\n将把掌机主菜单切换到 Edge 3D 界面并立即重载（点「恢复默认主题」或重启掌机回原版）。": "”?\n\nThis switches the main menu to the Edge 3D interface and reloads immediately (click “Restore Default Theme” or reboot to return to stock).",
 "」？\n\n将把当前主题切换为它（写入 theme 设置）并立即刷新掌机主菜单。": "”?\n\nThis switches the current theme to it (writes theme setting) and immediately refreshes the handheld main menu.",
 "恢复默认主题？\n\n将把主题设置还原为默认（dark）并立即刷新主菜单；已经安装到主题库的主题文件会保留。": "Restore default theme?\n\nResets theme setting to default (dark) and refreshes main menu immediately. Theme files already installed in the library are kept.",
 "正在直连上游 BananaLinux (main) 拉取商店目录…": "Fetching store catalog directly from upstream BananaLinux (main)…",
 "上游在线目录暂不可用，已使用随包上游目录快照": "Upstream online catalog unavailable; using bundled upstream catalog snapshot",
 "下载失败：无法直连 GitHub 下载源": "Download failed: could not download directly from GitHub source",
 "正在直连上游 BananaLinux 目录": "Fetching upstream BananaLinux catalog directly",
 "上游 BananaLinux (main) 直连": "Upstream BananaLinux (main) direct",
 "随包上游目录快照": "Bundled upstream catalog snapshot",
 "直连 GitHub": "Direct GitHub",
 "直连 GitHub API": "Direct GitHub API",
 "直连下载": "Direct download",
 "上游目录直连下载失败或超时": "Direct download of upstream catalog failed or timed out",
 "无法写入本地目录副本": "Could not write local catalog copy",
 "那个更快（省掉证书加密开销）；": "is faster (no TLS encryption overhead); use ",
 "那个更快 (省掉证书加密开销);": "is faster (no TLS encryption overhead); use ",
 "首次访问要过": "on first visit: accept certificate prompt ",
 "证书提示 → 高级 → 继续访问。": "→ Advanced → Continue.",
 "证书提示 → 高级 → 继续访问": "→ Advanced → Continue.",
 "分享地址": "Share URLs",
 "首次访问要过证书提示 → 高级 → 继续访问。": "on first visit: accept certificate prompt → Advanced → Continue."
}

# Regex patterns for runtime formatted messages (applied on string literals / message fields)
_PAT_RAW = [
    (r"已选中\s*(\d+)\s*项?", r"Selected \1 items"),
    (r"已选\s*(\d+)\s*项?", r"Selected \1 items"),
    (r"剩余约\s*", r"Remaining ~"),
    (r"耗时\s*", r"Took "),
    (r"共\s*(\d+)\s*个", r"Total \1 items"),
    (r"(\d+)\s*个文件", r"\1 files"),
    (r"(\d+)\s*个任务", r"\1 tasks"),
    (r"(\d+)\s*个平台", r"\1 platforms"),
    (r"(\d+)\s*个应用", r"\1 apps"),
    (r"(\d+)\s*张图", r"\1 images"),
    (r"(\d+)\s*个", r"\1 items"),
    (r"(\d+)\s*项", r"\1 items"),
    (r"(\d+)\s*张", r"\1 images"),
    (r"已复制", r"Copied "),
    (r"已移动", r"Moved "),
    (r"写入完成：成功", r"Write complete: succeeded "),
    (r"跳过", r"skipped "),
    (r"失败", r"failed "),
    (r"成功", r"succeeded "),
    (r"「([^」\n]+)」", r"“\1”"),
]
MOD_PATTERNS = [(re.compile(p, re.S), r) for p, r in [["^机内刮削：以下非原生段目录交给①本地素材匹配处理：(.*)$", "On-device scrape: non-native folders handled by stage 1 local matching: \\g<1>"], ["^<button\\ class=\"edit\"\\ onclick=\"txOpen\\('(.*?)'\\)\"\\ title=\"打开编辑，支持\\ Markdown\\ 预览\">编辑</button>$", "<button class=\"edit\" onclick=\"txOpen('\\g<1>')\" title=\"Open in editor (supports Markdown preview)\">Edit</button>"], ["^(.*?)：检查\\ (\\d+)\\ 个\\ ROM，写入\\ 封面\\ (\\d+)，失败\\ (\\d+)（含\\ Imgs\\ 封面；只补封面，实体卡带/卡带标签只走服务器\\ API）$", "\\g<1>: checked \\g<2> ROMs, wrote \\g<3> covers, failed \\g<4> (incl. Imgs covers; shells/logos via API only)"], ["^没有在\\ (.*?)\\ 找到\\ GB/GBC/GBA/NDS媒体资源（或里面的\\ 封面\\.zip\\ /\\ 实体卡带\\.zip\\ /\\ 卡带标签\\.zip）$", "No GB/GBC/GBA/NDS media assets found in \\g<1> (or 封面.zip / 实体卡带.zip / 卡带标签.zip inside)"], ["^卡内素材：引擎格式\\ (\\d+)\\ 张（含\\ Imgs\\ (\\d+)\\ 张）/\\ ES\\-DE\\ (\\d+)\\ 张\\ /\\ 天马\\ (\\d+)\\ 组(.*?)$", "On-card assets: engine format \\g<1> (incl. Imgs \\g<2>) / ES-DE \\g<3> / Pegasus \\g<4> sets\\g<5>"], ["^主题包下载中断（已下载\\ (.*?)\\ /\\ (.*?)，网络太慢或不稳）：(.*?)；再点一次「⬇\\ 下载安装」会从断点继续$", "Theme download interrupted (\\g<1> / \\g<2> downloaded; network slow or unstable): \\g<3>; click Download & Install again to resume"], ["^服务器匹配完成：检查\\ (\\d+)，匹配\\ (\\d+)，写入封面\\ (\\d+)、实体卡带\\ (\\d+)，未匹配\\ (\\d+)，失败\\ (\\d+)$", "Server matching complete: checked \\g<1>, matched \\g<2>, wrote \\g<3> covers and \\g<4> cartridge shells, unmatched \\g<5>, failed \\g<6>"], ["^已忽略在线刮削写入的标题画面\\ (\\d+)\\ 张（media/label\\ 卡带标签只走\\ API）$", "Ignored \\g<1> title screens written by online scrape (media/label logos only via API)"], ["^已启用\\ Edge\\ 3D\\ 胖头鱼魔改（v(.*?)），掌机主菜单正在切换到\\ Edge\\ 3D$", "Enabled Pangtouyu mod Edge 3D (v\\g<1>); handheld main menu is switching to Edge 3D"], ["^已保留\\ (\\d+)\\ 个应用的本地缓存版本（这次没能连上\\ GitHub\\ 检查它们）$", "Kept locally cached versions for \\g<1> apps (could not reach GitHub to check them)"], ["^掌机自带刮削正在运行（pid\\ (.*?)），请等它结束，或先取消勾选「机内刮削」$", "Built-in scrape is already running on the handheld (pid \\g<1>); wait for it to finish, or uncheck Online Scrape first"], ["^服务器匹配已停止：已检查\\ (\\d+)，匹配\\ (\\d+)，写入封面\\ (\\d+)、实体卡带\\ (\\d+)$", "Server matching stopped: checked \\g<1>, matched \\g<2>, wrote \\g<3> covers and \\g<4> cartridge shells"], ["^胖头鱼魔改主题包校验失败：(.*?)\\ 与\\ SHA256SUMS\\.txt\\ 不一致$", "Pangtouyu mod pack checksum failed: \\g<1> does not match SHA256SUMS.txt"], ["^这是当前管理器自身：包内版本\\ (.*?)\\ 低于正在运行的\\ (.*?)，不能降级覆盖$", "This is the running manager itself: bundled version \\g<1> is lower than running \\g<2>; cannot downgrade"], ["^\\[warn\\]\\ 没有证书：只监听\\ http://<IP>:(\\d+)/$", "[warn] No certificate: listening on http://<IP>:\\g<1>/ only"], ["^主题包校验失败（sha256\\ 不匹配，文件可能已损坏）：(.*?)$", "Theme pack checksum failed (sha256 mismatch; file may be corrupted): \\g<1>"], ["^胖头鱼魔改主题包里找不到\\ Edge\\ 3D\\ 负载目录：(.*?)/$", "Edge 3D payload folder not found in Pangtouyu mod pack: \\g<1>/"], ["^刮削范围：平台\\ (.*?)；游戏\\ (.*?)；阶段\\ (.*?)；类型\\ (.*?)$", "Scrape scope: platforms \\g<1>; games \\g<2>; stages \\g<3>; types \\g<4>"], ["^目标位置已有同名但不是\\ Edge\\ 3D\\ 应用的目录：(.*?)$", "Target has a same-name folder that is not the Edge 3D app: \\g<1>"], ["^读取在线\\ ROM\\ 列表失败（(.*?)\\ HTTP\\ (.*?)）：(.*?)$", "Failed to read online ROM list (\\g<1> HTTP \\g<2>): \\g<3>"], ["^(.*?)\\ 已下载\\ (.*?)\\ /\\ (.*?)（连接中断，稍后自动续传）$", "\\g<1> downloaded \\g<2> / \\g<3> (connection dropped; will auto-resume shortly)"], ["^启动在线刮削：(.*?)（boxart_source=(.*?)）$", "Starting online scrape: \\g<1> (boxart_source=\\g<2>)"], ["^这张卡上没有\\ /(.*?)，已回到上次在这张卡的目录\\ /(.*?)$", "No /\\g<1> on this card; returned to last used folder on this card /\\g<2>"], ["^\\ \\ http://(.*?):(\\d+)/\\ \\ \\ \\(明文，更快\\)$", "  http://\\g<1>:\\g<2>/   (plain HTTP, faster)"], ["^SHA256SUMS\\.txt\\ 里有非法文件名：(.*?)$", "Invalid filename in SHA256SUMS.txt: \\g<1>"], ["^\\[warn\\]\\ openssl\\ 没能生成证书:\\ (.*?)$", "[warn] openssl could not generate certificate: \\g<1>"], ["^✘\\ (.*?)/(.*?)\\ (.*?)\\ 不是\\ PNG/JPG（(.*?)）$", "✘ \\g<1>/\\g<2> \\g<3> is not PNG/JPG (\\g<4>)"], ["^合集包展开后太大（上限\\ (.*?)），已停止扫描后续内容$", "Collection pack exceeds size limit after extraction (\\g<1>); stopped scanning remaining items"], ["^已缓存\\ (\\d+)/(\\d+)\\ 个仓库的版本信息，本地快速比对$", "Cached version info for \\g<1>/\\g<2> repositories; comparing locally"], ["^未找到/未能通知主菜单进程（共扫描\\ (\\d+)\\ 个进程）$", "Main menu process not found / could not notify (scanned \\g<1> processes)"], ["^这张卡上没有\\ /(.*?)，已打开最近的上级目录\\ /(.*?)$", "No /\\g<1> on this card; opened nearest parent folder /\\g<2>"], ["^Edge\\ 3D\\ 已安装，但写入主题入口失败：(.*?)$", "Edge 3D installed, but failed to write theme entry: \\g<1>"], ["^✘\\ (.*?)/(.*?)\\ (.*?)\\ 下载失败（HTTP\\ (.*?)）$", "✘ \\g<1>/\\g<2> \\g<3> download failed (HTTP \\g<4>)"], ["^在线索引缓存(.*?)，向在线素材库读取\\ ROM\\ 库…$", "Online index \\g<1>; reading ROM list from online asset library…"], ["^下载失败：无法直连\\ GitHub\\ 下载源（(.*?)）$", "Download failed: could not download directly from GitHub source (\\g<1>)"], ["^压缩包文件数量超过上限（(\\d+)\\ 个），已停止解压$", "Archive file count exceeds limit (\\g<1>); extraction stopped"], ["^写入\\ Ports\\ 菜单条目失败（(.*?)）：(.*?)$", "Failed to write Ports menu entry (\\g<1>): \\g<2>"], ["^启动\\ banana\\-scrape\\ 失败：(.*?)$", "Failed to start banana-scrape: \\g<1>"], ["^注册\\ Edge\\ 3D\\ 到掌机应用失败：(.*?)$", "Failed to register Edge 3D as handheld app: \\g<1>"], ["^这张卡上没有\\ /(.*?)，已打开这张卡的根目录$", "No /\\g<1> on this card; opened card root"], ["^(.*?)\\ (\\d+)（封面\\ (\\d+)\\ /\\ 卡带\\ (\\d+)）$", "\\g<1> \\g<2> (covers \\g<3> / shells \\g<4>)"], ["^准备\\ Edge\\ 3D\\ 启动脚本失败：(.*?)$", "Failed to prepare Edge 3D launch script: \\g<1>"], ["^压缩包展开后超过上限（(.*?)），已停止导入$", "Archive exceeds size limit after extraction (\\g<1>); import stopped"], ["^压缩包展开后超过上限（(.*?)），已停止解压$", "Archive exceeds size limit after extraction (\\g<1>); extraction stopped"], ["^已通过(.*?)下载\\ (.*?)（(.*?)，平均\\ (.*?)）$", "Downloaded \\g<1> via \\g<2> (\\g<3>, avg \\g<4>)"], ["^挂载\\ Edge\\ 3D\\ 启动脚本失败：(.*?)$", "Failed to mount Edge 3D launch script: \\g<1>"], ["^运行\\ Edge\\ 3D\\ 安装注册失败：(.*?)$", "Edge 3D install registration failed: \\g<1>"], ["^已通过(.*?)下载\\ (.*?)（(.*?)，平均\\ (.*?)）$", "Downloaded via \\g<1>: \\g<2> (\\g<3>, avg \\g<4>)"], ["^\\[cert\\]\\ 沿用旧安装的证书:\\ (.*?)$", "[cert] Reusing certificate from previous install: \\g<1>"], ["^listdir\\ /proc\\ 失败：(.*?)$", "listdir /proc failed: \\g<1>"], ["^合集包里的主题数量超过上限（(\\d+)\\ 个）$", "Too many themes in collection pack (limit \\g<1>)"], ["^商店管理器没有返回结果（退出码\\ (.*?)）$", "Store manager returned no output (exit code \\g<1>)"], ["^✘\\ (.*?)/(.*?)\\ (.*?)\\ 写入失败：(.*?)$", "✘ \\g<1>/\\g<2> \\g<3> write failed: \\g<4>"], ["^✘\\ 写入失败：(.*?)/(.*?)\\ (.*?)：(.*?)$", "✘ Write failed: \\g<1>/\\g<2> \\g<3>: \\g<4>"], ["^在线刮削结束：rc=(.*?)\\ (.*?)\\ (.*?)$", "Online scrape finished: rc=\\g<1> \\g<2> \\g<3>"], ["^存储卡剩余空间不足（展开约需\\ (.*?)）$", "Not enough free space on card (needs ~\\g<1> unpacked)"], ["^文件太大（上限\\ (.*?)），请下载后编辑$", "File too large (limit \\g<1>); download to edit"], ["^缓存在线索引失败（不影响本次）：(.*?)$", "Failed to cache online index (does not affect this run): \\g<1>"], ["^✘\\ 素材不是\\ PNG/JPG：(.*?)$", "✘ Asset is not PNG/JPG: \\g<1>"], ["^国区目录已就绪（(.*?)，含中文汉化）$", "Catalog ready (\\g<1>)"], ["^已丢弃所选范围外的新封面\\ (\\d+)\\ 张$", "Discarded \\g<1> new covers outside selected scope"], ["^胖头鱼魔改主题包里有符号链接：(.*?)$", "Pangtouyu mod pack contains a symlink: \\g<1>"], ["^胖头鱼魔改主题包里有绝对路径：(.*?)$", "Pangtouyu mod pack contains an absolute path: \\g<1>"], ["^跳过无法打开的压缩包\\ (.*?)（(.*?)）$", "Skipping unreadable archive \\g<1> (\\g<2>)"], ["^(.*?)\\ 连接失败（curl\\ (\\d+)）$", "\\g<1> connection failed (curl \\g<2>)"], ["^压缩包文件太多（上限\\ (\\d+)\\ 个）$", "Too many files in archive (limit \\g<1>)"], ["^在线刮削进度\\ (\\d+)/(\\d+)（(.*?)）$", "Online scrape progress \\g<1>/\\g<2> (\\g<3>)"], ["^掌机上找不到主菜单启动脚本：(.*?)$", "Handheld main menu launcher not found: \\g<1>"], ["^主题包太大（(.*?)，上限\\ (.*?)）$", "Theme pack too large (\\g<1>, limit \\g<2>)"], ["^写入菜单条目失败（(.*?)）：(.*?)$", "Failed to write menu entry (\\g<1>): \\g<2>"], ["^压缩包太大（(.*?)，上限\\ (.*?)）$", "Archive too large (\\g<1>, limit \\g<2>)"], ["^压缩包解压后太大（上限\\ (.*?)）$", "Archive too large after extraction (limit \\g<1>)"], ["^胖头鱼魔改主题包缺少文件：(.*?)$", "Pangtouyu mod pack missing file: \\g<1>"], ["^(.*?)（大小不符\\ (.*?)/(.*?)）$", "\\g<1> (size mismatch \\g<2>/\\g<3>)"], ["^在线刮削：(.*?)（(\\d+)/(\\d+)）$", "Online scrape: \\g<1> (\\g<2>/\\g<3>)"], ["^在线索引里没有这个主题：(.*?)$", "Theme not found in online index: \\g<1>"], ["^kill\\ (.*?)\\ 失败：(.*?)$", "kill \\g<1> failed: \\g<2>"], ["^一次最多导入\\ (\\d+)\\ 个主题$", "At most \\g<1> themes can be imported at once"], ["^主题库里没有这个主题：(.*?)$", "Theme not found in library: \\g<1>"], ["^主题库里没有这个文件：(.*?)$", "File not found in theme library: \\g<1>"], ["^在线\\ API\\ 不可用：(.*?)$", "Online API unavailable: \\g<1>"], ["^备份文件过大（上限\\ (.*?)）$", "Backup file too large (limit \\g<1>)"], ["^使用卡上缓存索引（(.*?)）$", "Using cached index on card (\\g<1>)"], ["^刷新失败（退出码\\ (.*?)）$", "Refresh failed (exit code \\g<1>)"], ["^压缩包里有符号链接：(.*?)$", "Archive contains a symlink: \\g<1>"], ["^压缩包里有绝对路径：(.*?)$", "Archive contains an absolute path: \\g<1>"], ["^压缩包里有非法路径：(.*?)$", "Archive contains an invalid path: \\g<1>"], ["^商店管理器无法运行：(.*?)$", "Store manager cannot run: \\g<1>"], ["^商店管理器返回错误：(.*?)$", "Store manager returned an error: \\g<1>"], ["^找不到主题设置文件\\ (.*?)$", "Theme settings file not found: \\g<1>"], ["^正在下载\\ (.*?)（(.*?)）…$", "Downloading \\g<1> (\\g<2>)…"], ["^正在下载\\ (.*?)（(.*?)）…$", "Downloading \\g<1> (\\g<2>)…"], ["^curl\\ 退出码\\ (\\d+)$", "curl exit code \\g<1>"], ["^内容太大（上限\\ (.*?)）$", "Content too large (limit \\g<1>)"], ["^写入临时文件失败：(.*?)$", "Failed to write temp file: \\g<1>"], ["^写入临时清单失败：(.*?)$", "Failed to write temp manifest: \\g<1>"], ["^写入应用目录失败：(.*?)$", "Failed to write app folder: \\g<1>"], ["^写入磁贴脚本失败：(.*?)$", "Failed to write tile script: \\g<1>"], ["^创建临时目录失败：(.*?)$", "Failed to create temp folder: \\g<1>"], ["^商店任务执行出错：(.*?)$", "Store task error: \\g<1>"], ["^在线索引解析失败：(.*?)$", "Failed to parse online index: \\g<1>"], ["^素材库条目不存在：(.*?)$", "Asset library entry does not exist: \\g<1>"], ["^解压\\ (.*?)\\ 失败：(.*?)$", "Failed to extract \\g<1>: \\g<2>"], ["^账号:\\ (.*?)\\ /\\ (.*?)$", "Account: \\g<1> / \\g<2>"], ["^上游目录已就绪（(.*?)）$", "Catalog ready (\\g<1>)"], ["^(\\d+)\\ 个主题导入失败$", "\\g<1> themes failed to import"], ["^主题包下载失败：(.*?)$", "Theme pack download failed: \\g<1>"], ["^压缩包路径越界：(.*?)$", "Archive path traversal: \\g<1>"], ["^找到\\ (.*?)\\ /\\ (.*?)$", "Found \\g<1> / \\g<2>"], ["^素材目录不存在：(.*?)$", "Asset folder does not exist: \\g<1>"], ["^(.*?)（校验不一致）$", "\\g<1> (checksum mismatch)"], ["^主源（代理\\ (.*?)）$", "Primary (proxy \\g<1>)"], ["^主源（直连\\ (.*?)）$", "Primary (direct \\g<1>)"], ["^主题安装失败：(.*?)$", "Theme install failed: \\g<1>"], ["^读取备份失败：(.*?)$", "Failed to read backup: \\g<1>"], ["^任务出错：(.*?)$", "Task error: \\g<1>"], ["^内部错误：(.*?)$", "Internal error: \\g<1>"], ["^写入失败：(.*?)$", "Write failed: \\g<1>"], ["^删除失败：(.*?)$", "Delete failed: \\g<1>"], ["^备用源（(.*?)）$", "Fallback source (\\g<1>)"], ["^导入失败：(.*?)$", "Import failed: \\g<1>"], ["^已更新到\\ (.*?)$", "Updated to \\g<1>"], ["^已选\\ (\\d+)\\ 个$", "Selected \\g<1> items"], ["^扫描失败：(.*?)$", "Scan failed: \\g<1>"], ["^收尾失败：(.*?)$", "Finalize failed: \\g<1>"], ["^无法写入：(.*?)$", "Cannot write: \\g<1>"], ["^索引完成：(.*?)$", "Index complete: \\g<1>"], ["^解压失败：(.*?)$", "Extract failed: \\g<1>"], ["^读取失败：(.*?)$", "Read failed: \\g<1>"], ["^需要系统\\ (.*?)$", "Requires OS \\g<1>"], ["^已安装\\ (.*?)$", "Installed \\g<1>"], ["^退出码\\ (.*?)$", "Exit code \\g<1>"], ["^代码\\ (\\d+)$", "Code \\g<1>"], ["^镜像\\ (.*?)$", "Mirror \\g<1>"]]]
PATTERNS = MOD_PATTERNS + [(re.compile(p), r) for p, r in _PAT_RAW]
FRAGMENTS = [
 [
  "已复制",
  "Copied"
 ],
 [
  "已移动",
  "Moved"
 ],
 [
  "正在",
  ""
 ],
 [
  "已",
  ""
 ],
 [
  " 项（",
  " items ("
 ],
 [
  " 项)",
  " items)"
 ],
 [
  " 项",
  " items"
 ],
 [
  " 张",
  " img"
 ],
 [
  "张",
  " img"
 ],
 [
  " 个",
  " items"
 ],
 [
  "个文件",
  " files"
 ],
 [
  "个任务",
  " tasks"
 ],
 [
  "：",
  ": "
 ],
 [
  "（",
  " ("
 ],
 [
  "）",
  ")"
 ],
 [
  "，",
  ", "
 ],
 [
  "；",
  "; "
 ]
]

def _looks_like_file_or_path(s):
    st = s.strip()
    if "/" in st or "\\" in st:
        return True
    if re.search(r"\.[A-Za-z0-9]{1,5}$", st):
        return True
    return False

def tr_str(s, allow_frag=True):
    if not s or not has_cjk(s):
        return s
    if s in EXACT:
        return EXACT[s]
    lead = s[:len(s) - len(s.lstrip())]
    trail = s[len(s.rstrip()):]
    core = s.strip()
    if core in EXACT:
        return lead + EXACT[core] + trail
    out = core
    for rx, rep in PATTERNS:
        if has_cjk(out):
            out = rx.sub(rep, out)
    if allow_frag and has_cjk(out):
        for zh, en in FRAGMENTS:
            if zh in out:
                out = out.replace(zh, en)
    return lead + out + trail

# ---------------- linear HTML walker (lossless) ----------------
_TAG_NAME_RE = re.compile(r"</?\s*([a-zA-Z0-9-]+)")

def walk_html(html):
    n = len(html)
    pos = 0
    low = html.lower()
    while pos < n:
        i = html.find("<", pos)
        if i < 0:
            yield ("text", html[pos:])
            return
        if i > pos:
            yield ("text", html[pos:i])
        nxt = html[i + 1] if i + 1 < n else ""
        if not (nxt.isalpha() or nxt in "/!?") or (ord(nxt) > 127):
            yield ("text", "<")
            pos = i + 1
            continue
        if low.startswith("<!--", i):
            end = html.find("-->", i + 4)
            end = n if end == -1 else end + 3
            yield ("tag", html[i:end])
            pos = end
            continue
        j = i + 1
        in_q = ""
        while j < n:
            ch = html[j]
            if in_q:
                if ch == in_q:
                    in_q = ""
            elif ch in ("'", '"'):
                in_q = ch
            elif ch == ">":
                break
            j += 1
        if j >= n or (j == i + 1):
            yield ("text", "<")
            pos = i + 1
            continue
        tag_raw = html[i:j + 1]
        m = _TAG_NAME_RE.match(tag_raw)
        tname = m.group(1).lower() if m else ""
        is_close = tag_raw.startswith("</")
        if tname in ("script", "style") and not is_close and not tag_raw.endswith("/>"):
            yield ("tag", tag_raw)
            k = low.find("</" + tname, j + 1)
            if k == -1:
                yield (tname, html[j + 1:])
                return
            yield (tname, html[j + 1:k])
            end = html.find(">", k)
            end = n if end == -1 else end + 1
            yield ("tag", html[k:end])
            pos = end
            continue
        yield ("tag", tag_raw)
        pos = j + 1

# ---------------- safe JavaScript string lexer ----------------
_REG_KEYWORDS = ("return", "case", "typeof", "void", "delete", "in", "of", "throw", "new")

def _prev_sig(code, i):
    j = i - 1
    while j >= 0 and code[j].isspace():
        j -= 1
    if j < 0:
        return ""
    return code[j]

def _is_regex_start(code, i):
    j = i - 1
    while j >= 0 and code[j].isspace():
        j -= 1
    if j < 0:
        return True
    c = code[j]
    if c in "(,=:[!&|?{;":
        return True
    if c == ">":
        return code[max(0, j - 1):j + 1] == "=>"
    if c.isalnum() or c in "_$":
        k = j
        while k >= 0 and (code[k].isalnum() or code[k] in "_$"):
            k -= 1
        return code[k + 1:j + 1] in _REG_KEYWORDS
    return False

def _scan_regex(code, i):
    n = len(code)
    j = i + 1
    in_class = False
    while j < n:
        ch = code[j]
        if ch == "\\":
            j += 2
            continue
        if ch == "\n":
            return i + 1  # not a valid regex after all
        if in_class:
            if ch == "]":
                in_class = False
        else:
            if ch == "[":
                in_class = True
            elif ch == "/":
                j += 1
                while j < n and (code[j].isalpha()):
                    j += 1
                return j
        j += 1
    return i + 1

def _skip_ws_fwd(code, i):
    n = len(code)
    while i < n and code[i].isspace():
        i += 1
    return i

def _near_compare(code, start, end):
    b = code[:start].rstrip()
    a = code[end:].lstrip()
    for op in ("===", "!==", "==", "!="):
        if b.endswith(op) or a.startswith(op):
            return True
    return False

def _unescape_js(raw):
    out = []
    i = 0
    n = len(raw)
    while i < n:
        c = raw[i]
        if c != "\\":
            out.append(c)
            i += 1
            continue
        if i + 1 >= n:
            break
        nx = raw[i + 1]
        if nx == "n":
            out.append("\n"); i += 2
        elif nx == "t":
            out.append("\t"); i += 2
        elif nx == "r":
            out.append("\r"); i += 2
        elif nx == "u" and i + 5 < n:
            try:
                out.append(chr(int(raw[i + 2:i + 6], 16)))
                i += 6
            except ValueError:
                out.append(nx); i += 2
        elif nx == "x" and i + 3 < n:
            try:
                out.append(chr(int(raw[i + 2:i + 4], 16)))
                i += 4
            except ValueError:
                out.append(nx); i += 2
        elif nx == "\n":
            i += 2
        else:
            out.append(nx)
            i += 2
    return "".join(out)

def _escape_js(s, q):
    out = []
    for ch in s:
        if ch == "\\":
            out.append("\\\\")
        elif ch == q:
            out.append("\\" + q)
        elif ch == "\n":
            out.append("\\n")
        elif ch == "\r":
            out.append("\\r")
        elif ch == "\t":
            out.append("\\t")
        else:
            out.append(ch)
    return "".join(out)

def _find_brace_end(code, start):
    """code[start] == '{'; find matching '}' lexically (handles strings, templates, comments, regexes)."""
    i = start
    n = len(code)
    depth = 0
    while i < n:
        c = code[i]
        if c in "'\"":
            q = c
            i += 1
            while i < n:
                if code[i] == "\\":
                    i += 2
                    continue
                if code[i] == q:
                    i += 1
                    break
                if code[i] == "\n":
                    break
                i += 1
            continue
        if c == "`":
            j = _skip_template(code, i + 1)
            i = j
            continue
        if c == "/" and i + 1 < n:
            if code[i + 1] == "/":
                k = code.find("\n", i + 2)
                i = n if k < 0 else k + 1
                continue
            if code[i + 1] == "*":
                k = code.find("*/", i + 2)
                i = n if k < 0 else k + 2
                continue
            if _is_regex_start(code, i):
                i = _scan_regex(code, i)
                continue
        if c == "{":
            depth += 1
        elif c == "}":
            depth -= 1
            if depth == 0:
                return i
        i += 1
    return n

def _skip_template(code, i):
    n = len(code)
    while i < n:
        c = code[i]
        if c == "\\":
            i += 2
            continue
        if c == "`":
            return i + 1
        if c == "$" and i + 1 < n and code[i + 1] == "{":
            e = _find_brace_end(code, i + 1)
            i = e + 1
            continue
        i += 1
    return n

def translate_js(code):
    if not code or not has_cjk(code):
        return code
    repls = []
    _collect(code, repls, _js_val, 0)
    if not repls:
        return code
    repls.sort(key=lambda r: (r[0], r[1]))
    out = []
    pos = 0
    for s, e, t in repls:
        if s < pos:
            continue
        out.append(code[pos:s])
        out.append(t)
        pos = e
    out.append(code[pos:])
    return "".join(out)

def _js_val(val, is_tpl=False):
    if val in EXACT:
        return EXACT[val]
    lead = val[:len(val) - len(val.lstrip())]
    trail = val[len(val.rstrip()):]
    core = val.strip()
    if core in EXACT:
        return lead + EXACT[core] + trail
    if "<" in val and ">" in val and ("<" + "/" in val or re.search(r"<[a-zA-Z][\w-]*[\s>]", val)):
        return translate_html(val)
    return tr_str(val, allow_frag=True)

def _collect(code, repls, translate_inner, base=0):
    """Wrapper offsetting positions collected on a substring."""
    sub = []
    _collect_inner(code, sub, translate_inner)
    for s, e, t in sub:
        repls.append((s + base, e + base, t))

def _collect_inner(code, repls, translate_inner):
    i = 0
    n = len(code)
    while i < n:
        c = code[i]
        if c in "'\"":
            q = c
            j = i + 1
            closed = False
            while j < n:
                ch = code[j]
                if ch == "\\":
                    j += 2
                    continue
                if ch == q:
                    closed = True
                    break
                if ch == "\n":
                    break
                j += 1
            if closed:
                end = j + 1
                raw = code[i + 1:j]
                if has_cjk(raw) and not _near_compare(code, i, end):
                    val = _unescape_js(raw)
                    newval = translate_inner(val)
                    if newval != val:
                        repls.append((i + 1, j, _escape_js(newval, q)))
                i = end
                continue
            i += 1
            continue
        if c == "`":
            seg_start = i + 1
            j = seg_start
            segs = []
            while j < n:
                ch = code[j]
                if ch == "\\":
                    j += 2
                    continue
                if ch == "`":
                    segs.append((seg_start, j, code[seg_start:j]))
                    end_j = j + 1
                    break
                if ch == "$" and j + 1 < n and code[j + 1] == "{":
                    segs.append((seg_start, j, code[seg_start:j]))
                    brace_end = _find_brace_end(code, j + 1)
                    _collect(code[j + 2:brace_end], repls, translate_inner, j + 2)
                    j = brace_end + 1
                    seg_start = j
                    continue
                j += 1
            else:
                segs.append((seg_start, n, code[seg_start:]))
                end_j = n
            for s0, s1, raw in segs:
                if has_cjk(raw) and not _near_compare(code, max(0, s0 - 1), min(n, s1 + 1)):
                    val = _unescape_js(raw)
                    newval = translate_inner(val, is_tpl=True)
                    if newval != val:
                        repls.append((s0, s1, _escape_js(newval, "`")))
            i = end_j
            continue
        if c == "/" and i + 1 < n:
            if code[i + 1] == "/":
                k = code.find("\n", i + 2)
                i = n if k < 0 else k + 1
                continue
            if code[i + 1] == "*":
                k = code.find("*/", i + 2)
                i = n if k < 0 else k + 2
                continue
            if _is_regex_start(code, i):
                i = _scan_regex(code, i)
                continue
            i += 1
            continue
        i += 1

_ATTR_RE = re.compile(r'\s(title|placeholder|alt|aria-label|on[a-zA-Z]+)\s*=\s*("[^"]*"|\'[^\']*\')')

def _translate_tag(raw):
    if not raw.startswith("<") or raw.startswith("</") or raw.startswith("<!"):
        return raw
    if not has_cjk(raw):
        return raw
    out = []
    pos = 0
    for m in _ATTR_RE.finditer(raw):
        attr = m.group(1)
        val = m.group(2)
        q = val[0]
        inner = _htmlmod.unescape(val[1:-1])
        if attr.startswith("on"):
            new_inner = translate_js(inner)
        else:
            new_inner = tr_str(inner, allow_frag=False)
        if new_inner != inner:
            out.append(raw[pos:m.start()])
            out.append(' %s=%s%s%s%s' % (attr, q, _htmlmod.escape(new_inner, quote=True).replace("&#x27;", "&apos;"), q, ""))
            pos = m.end()
    if not out:
        return raw
    out.append(raw[pos:])
    return "".join(out)

def translate_html(html, lang=None):
    if lang is not None and lang != "en":
        return html
    if lang is None and get_lang() != "en":
        return html
    if not has_cjk(html):
        return html
    out = []
    for kind, raw in walk_html(html):
        if kind == "text":
            if has_cjk(raw):
                allow = not _looks_like_file_or_path(raw)
                t = tr_str(raw, allow_frag=allow)
                out.append(t)
            else:
                out.append(raw)
        elif kind == "tag":
            out.append(_translate_tag(raw))
        elif kind == "script":
            out.append(translate_js(raw))
        else:
            out.append(raw)
    return "".join(out)

def translate_html_page(body, switch_href="", switch_label="🌐 中文"):
    out = translate_html(body, lang="en")
    out = re.sub(r"<html([^>]*)\blang=[\"']zh[\"']", r"<html\1lang=\"en\"", out, count=1)
    out = re.sub(r"<html([^>]*)>", lambda m: m.group(0) if "lang=" in m.group(0) else '<html lang="en"' + m.group(1)[len("<html"):], out, count=1)
    if 'id="lg"' not in out and switch_href:
        link = '<a class="wk" id="lg" style="text-decoration:none" href="%s">%s</a>' % (
            _htmlmod.escape(switch_href, quote=True), switch_label)
        idx = out.find("</header>")
        if idx >= 0:
            out = out[:idx] + link + out[idx:]
    return out

_MSG_KEYS = frozenset(("error", "msg", "message", "result", "error_zh", "status_text",
                       "tip", "hint", "state_zh", "cli_error", "status_msg", "reason_text"))

def translate_obj(obj):
    if get_lang() != "en":
        return obj
    def conv(v, parent):
        if isinstance(v, dict):
            d = {}
            is_step = ("kind" in v and ("text" in v or "label" in v)) or ("ts" in v and "text" in v)
            for k, val in v.items():
                if isinstance(val, str) and has_cjk(val) and (k in _MSG_KEYS or (k == "text" and is_step)):
                    d[k] = tr_str(val, allow_frag=True)
                else:
                    d[k] = conv(val, v)
            return d
        if isinstance(v, list):
            return [conv(x, parent) for x in v]
        return v
    return conv(obj, None)
