# BananaFileManager

给掌机（BananaOS / Anbernic RG DS Plus，RK3568）用的文件服务器：在同一个 Wi-Fi
下的电脑或手机浏览器里浏览、上传、下载掌机文件——不用数据线，不用 SMB 映射。

纯 Python 3 标准库，一个文件，零依赖。

- 双端口：`http://IP:8080/`（明文，更快）和 `https://IP:8443/`（加密）
- 双根目录：卡1 `/data` 和 卡2 `/run/sd2`
- 分片上传 + 断点续传、机内复制 / 移动、文件名搜索、整目录打 zip 下载、深色主题、触屏布局

## 语言版本

| 目录 | 说明 |
|---|---|
| [`BananaFileManager-zh/`](BananaFileManager-zh/) | 中文版（本仓库默认版本） |
| `BananaFileManager-en/` | English edition（见 PR） |

两个版本功能完全一致，只是界面语言不同，装到设备上的路径也相同
（`/data/BananaFileManager`），**装一个就行**。

## 安装

把仓库或压缩包传到掌机上，跑一次安装脚本：

```sh
sh BananaFileManager-zh/install.sh
```

脚本会把它装到 `/data/BananaFileManager`、装好 Ports 菜单入口和图标、启动服务并打印访问地址。
没有 Ports 目录的环境会自动跳过菜单部分，网页功能不受影响。

手动方式：

```sh
sh start.sh      # 后台守护启动（脱离启动器进程组）
sh stop.sh       # 停止
```

## 使用

```
http://<掌机IP>:8080/     明文，无证书提示，速度更快
https://<掌机IP>:8443/    自签证书，首次点「高级 → 继续访问」
```

打开就是文件列表，没有登录页。上传可以多选、可以拖整个文件夹进页面；
进度框底下一个按钮管暂停 / 继续，一个「✕ 取消上传」（点两下确认）。
关掉页面也不丢进度，下次打开会问要不要接着上次的任务。

详细功能、速度实测数据、常见问题见 [`BananaFileManager-zh/README.md`](BananaFileManager-zh/README.md)。

## 安全

默认**没有密码**，只适合局域网使用，不要把 8080 / 8443 暴露到公网。
需要认证就在 `BananaFileManager.py` 顶部填 `USER` / `PASSWORD` 再重启。
仓库里的 `cert/` 是随代码公开的自签证书，只想防一下顺手嗅探的话够用，在意就自己重新生成。

## 目录结构

```
BananaFileManager-zh/     中文版整包
  BananaFileManager.py      服务器（标准库 HTTP + TLS + 文件管理）
  menu.py                   掌机上的 SDL2 菜单
  install.sh                一键安装
  start.sh / stop.sh        启停守护进程
  ports/                    Ports 入口（装到 /data/roms/ports/）
  images/                   Ports 图标
  cert/                     自签证书与私钥
  fonts/  libs/             字体与随包 PySDL2
```

## 授权

MIT，见 [LICENSE](LICENSE)。
