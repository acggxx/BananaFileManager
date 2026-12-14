# 普通 Linux 上跑 BananaFileManager

同一份程序，不依赖掌机：在任意 Linux（桌面、服务器、NAS、树莓派、WSL 都行）上
起一个浏览器文件服务器，同一个局域网里的手机、平板、电脑打开网页就能浏览、上传、
下载这台机器上的文件夹——不用装客户端，不用配 SMB。

只要 `python3` 3.8 以上，**没有任何第三方依赖**（纯标准库）。

## 直接跑（不装服务）

```sh
python3 BananaFileManager-zh/BananaFileManager.py
```

不指定根目录时，它会**服务你的家目录**，地址是 `http://<这台机器的IP>:8080/`。
临时试一下够了；要长期用，看下面的 systemd。

## 指到别的文件夹

用环境变量，不写配置文件：

```sh
BFM_ROOTS="家目录=$HOME,数据盘=/srv/disk,下载=/mnt/usb" \
python3 BananaFileManager-zh/BananaFileManager.py
```

- 逗号分隔多个根，`名字=路径`；只写路径时用路径最后一段当名字
- 页面上方那几个按钮就是这些根，点一下切换
- 名字随便起，中文也行

| 变量 | 默认 | 作用 |
|---|---|---|
| `BFM_ROOTS` | 掌机两张卡；都不是就用 `$HOME` | 根目录列表，`名字=路径` 逗号分隔 |
| `BFM_PORT` | `8080` | 明文 HTTP 端口 |
| `BFM_HTTPS_PORT` | `8443` | HTTPS 端口；**`0` = 不开**，只要明文 |
| `BFM_USER` / `BFM_PASSWORD` | 空 | 填了就要求登录（HTTP Basic） |
| `BFM_DIR` | 程序所在目录 | 证书、日志、pid 放哪 |

```sh
# 只开明文、要密码：给局域网里用比较合适
BFM_ROOTS="共享=/srv/share" BFM_PORT=8080 BFM_HTTPS_PORT=0 \
BFM_USER=me BFM_PASSWORD='换成你的密码' \
python3 BananaFileManager-zh/BananaFileManager.py
```

HTTPS 端口要能生成证书（机器上有 `openssl`）；没有就自动只开明文，其它功能不变。
家里自用一般用明文那个就够，快 30–40%。

## 装成 systemd 用户服务（开机自启）

```sh
sh linux/install.sh
```

装完：

- 程序在 `~/.local/share/bananafilemanager/`
- 配置在 `~/.config/bananafilemanager.env`（权限 600，里面可以写密码）
- 服务单元 `~/.config/systemd/user/bananafilemanager.service`

改配置后 `systemctl --user restart bananafilemanager`；看日志
`journalctl --user -u bananafilemanager -f`；卸掉 `sh linux/install.sh --uninstall`。

想**不登录也开机就跑**（服务器 / NAS 上的常见需求）：

```sh
loginctl enable-linger "$USER"
```

## 防火墙

默认只开 8080（和 8443）。Ubuntu 的 ufw：

```sh
sudo ufw allow 8080/tcp
sudo ufw allow 8443/tcp    # 用 https 才需要
```

**不要**直接把它暴露到公网。它是个文件服务器，靠的是"局域网内自己人"这个前提；
真要放出去，前面套一层 nginx/caddy 加 TLS + 认证，或者至少把 `BFM_USER` /
`BFM_PASSWORD` 设上。

## 和掌机版的区别

功能是同一套（浏览、下载、上传续传、搜索、排序、多选批量、ZIP 整目录下载、复制
移动、深色主题、手机卡片界面）。少了三样掌机专属的东西：

- SDL2 菜单（`menu.py`）和 Ports 入口——桌面上不需要，用 systemd 或直接跑
- 两张卡的固定假设——换成了 `BFM_ROOTS`
- 掌机 IP 检测里的 `ip` 命令依赖——没有 `ip` 时改用默认路由探测

`.py` 里带 `--no-supervise` 是给 systemd 用的（systemd 自己负责重启）；
不加这个参数时程序会自己守护自己。

## 常见问题

**端口被占**：`ss -lntp | grep 8080` 看是谁，然后用 `BFM_PORT=8081` 换一个。

**打开是 401 / 一直要密码**：设了 `BFM_USER`/`BFM_PASSWORD`。浏览器记住的那次
凭据不对就清一下站点数据，或者换一个端口试。

**页面显示"未检测到网络"**：机器上没有 `ip` 命令、也连不上默认路由（没联网）。
服务本身没影响，手动输 `http://<IP>:8080/` 即可。

**WSL**：能跑，但 Windows 访问要走 WSL 的转发 IP（`ip addr` 里那个 `eth0`），
或者干脆在 Windows 上直接跑——它本来就是纯 Python。
