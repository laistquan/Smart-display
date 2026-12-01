# 部署手册（单客户独立部署）

本手册对应“每个客户一套独立部署”的交付形态：一台服务器同时运行 Nginx、Node API 和
SQLite，客户内网或公网浏览器访问同一个域名。代码不包含多租户路由。

推荐环境：Ubuntu 22.04/24.04 LTS、Node.js 22+、Nginx 1.18+。Windows Server 也可以部署，
把 systemd 换成“任务计划程序/服务包装器”，Nginx 换成 IIS 或 Nginx for Windows。

## 1. 目录与系统用户

```bash
sudo useradd --system --create-home --shell /usr/sbin/nologin smartscreen
sudo mkdir -p /opt/smart-screen
sudo chown smartscreen:smartscreen /opt/smart-screen
```

下文假设代码在 `/opt/smart-screen`，Node 在 `/usr/bin/node`。

## 2. 获取代码

```bash
sudo -u smartscreen git clone https://github.com/laistquan/Smart-display.git /opt/smart-screen
```

如果客户环境不能访问 GitHub，先在构建机打包，再复制目录。

## 3. 后端

```bash
cd /opt/smart-screen/backend
sudo -u smartscreen npm ci --omit=dev
sudo -u smartscreen cp .env.example .env
sudo -u smartscreen nano .env
```

生产 `.env` 至少包含：

```dotenv
NODE_ENV=production
PORT=3000
ADMIN_USERNAME=admin
ADMIN_PASSWORD=<unique strong password per customer>
WEATHER_PROVIDER=open-meteo
WEATHER_LAT=48.8566
WEATHER_LON=2.3522
WEATHER_LOCATION=Paris, France
# Optional: only when WEATHER_PROVIDER=qweather
QWEATHER_KEY=
TRANSIT_PROVIDER=prim
PRIM_API_KEY=<PRIM API token>
TRANSIT_STOP_AREA=Gare de Lyon
# TRANSIT_LINES=1,14,A
CORS_ORIGIN=https://screen.example.com
```

注意：

- `ADMIN_PASSWORD` 不能是占位符、不能包含 `:`；否则进程启动时直接报错。
- `CORS_ORIGIN` 在同源 Nginx 部署下可以留 `*`，但生产建议写成实际域名。
- SQLite 和上传目录默认在 `backend/` 下；如需放到数据盘，设置 `DB_PATH`、`UPLOAD_DIR`，
  并确保 `smartscreen` 用户对两个路径都有写权限。
- 可选演示数据：`sudo -u smartscreen npm run seed`（只在表为空时插入）。
- 上面的 `WEATHER_*` / `TRANSIT_*` 是全局默认值；每台设备可在 **Admin → Displays →
  Service settings** 单独设置天气位置、地铁站、线路、时区与语言，不需要改 `.env` 或重启。

启动前检查：

```bash
sudo -u smartscreen node -e "require('./config'); console.log('config ok')"
```

## 4. 构建前端

```bash
cd /opt/smart-screen/frontend
sudo -u smartscreen npm ci
sudo -u smartscreen npm run build
```

产物在 `frontend/dist`。确认 Nginx 用户可读：

```bash
sudo chmod -R a+rX /opt/smart-screen/frontend/dist
```

`.env.production` 默认使用相对路径 `/api` 和空的上传 base，因此换域名不需要重新构建。

## 5. systemd 服务

```bash
sudo cp /opt/smart-screen/deploy/smart-screen-api.service /etc/systemd/system/
sudo systemctl daemon-reload
sudo systemctl enable --now smart-screen-api
sudo systemctl status smart-screen-api
curl -s http://127.0.0.1:3000/api/health
```

健康检查应返回 `{"status":"ok","db":"ok",...}`。如果失败：

```bash
sudo journalctl -u smart-screen-api -n 100 --no-pager
```

## 6. Nginx 与 HTTPS

```bash
sudo apt install nginx
sudo cp /opt/smart-screen/deploy/nginx.conf.example /etc/nginx/sites-available/smart-screen
sudo ln -s /etc/nginx/sites-available/smart-screen /etc/nginx/sites-enabled/smart-screen
sudo nginx -t
sudo systemctl reload nginx
```

修改配置里的 `server_name`、`root` 和上游端口。可选 HTTPS：

```bash
sudo apt install certbot python3-certbot-nginx
sudo certbot --nginx -d screen.example.com
```

证书生效后把 `CORS_ORIGIN` 改成 `https://screen.example.com` 并重启 API。

## 7. 大屏终端（kiosk）

大屏只需要浏览器，不需要安装 Node。推荐 Windows + Edge：

```powershell
msedge.exe --kiosk "http://screen.example.com/display?device=lobby-main" `
  --edge-kiosk-type=fullscreen `
  --no-first-run `
  --disable-features=msEdgeFirstRunExperience `
  --overscroll-history-navigation=0
```

把快捷方式放进 `shell:startup` 实现开机自启。终端设置：

- 关闭睡眠、锁屏、屏保和自动更新重启；
- 分辨率设为屏幕原生分辨率，浏览器缩放 100%；
- 建议使用有线网络，并在路由器上给大屏保留固定 IP；
- 显示页每 60 秒自动拉取内容，无需手动刷新；断网时保留空状态/离线提示。

Linux 可用 Chromium：

```bash
chromium --kiosk --noerrdialogs --disable-infobars --disable-session-crashed-bubble \
  "http://screen.example.com/display?device=lobby-main"
```

放进桌面环境的 autostart。若客户使用 Android 广告机，用支持 kiosk 的浏览器锁定该 URL
即可；M1 不提供原生 App。

### 7.1 多台大屏

每台大屏使用自己的设备 key，URL 为 `http://screen.example.com/display?device=KEY`。
在管理端 **Displays** 里创建设备并选择版式，然后把这个 URL 配到对应终端。默认设备
`lobby-main` 使用 `classic` 版式；不带 `?device=` 时也回退到它。设备 key 只能包含小写字母、
数字和连字符（2–64 位）。

设备级天气/地铁/时区/语言在 **Displays → Service settings** 中设置；未设置的字段回退到
`backend/.env` 的全局 `WEATHER_*` / `TRANSIT_*`。

### 7.2 离线缓存

展示端把最后一次成功的配置写入 `localStorage`，并使用 `public/sw.js` 缓存 `/uploads/` 与
`/assets/`。Service worker 只在 HTTPS 或 `http://localhost` 下生效，且每台终端需要至少
在线访问一次；HTTP 内网部署时配置缓存仍可用，但媒体离线缓存不可用。上线时请优先配置
HTTPS，尤其公网域名。

## 8. 备份、升级与回滚

备份 SQLite 时不要直接复制正在写入的文件，用 SQLite 的在线备份：

```bash
cd /opt/smart-screen/backend
sudo -u smartscreen sqlite3 database.sqlite ".backup '/var/backups/smart-screen-$(date +%F).sqlite'"
sudo tar czf /var/backups/smart-screen-uploads-$(date +%F).tar.gz uploads/
```

数据库和 `uploads/` 必须成对备份、成对恢复，否则会出现记录存在但文件丢失。

升级：

```bash
cd /opt/smart-screen
sudo -u smartscreen git pull
cd backend && sudo -u smartscreen npm ci --omit=dev
cd ../frontend && sudo -u smartscreen npm ci && sudo -u smartscreen npm run build
sudo systemctl restart smart-screen-api
```

回滚：`git checkout <上一个 tag/commit>`，重新安装依赖、构建前端、重启 API，并用备份恢复
数据库与上传目录。迁移是向前执行的，回滚代码前先确认数据库版本兼容。

## 9. 上线检查清单

- [ ] `backend/.env` 不在 Git 中，密码为随机强密码，且每个客户不同。
- [ ] `/api/health` 返回 `status: ok`、`db: ok`。
- [ ] 管理端可登录、可上传中文名图片、可删除，删除后文件消失。
- [ ] 展示端 60 秒内出现新上传内容，断网时显示离线/空状态而不是白屏。
- [ ] 广告只能上传图片；上传 MP4 会被拒绝并给出提示。
- [ ] Nginx `client_max_body_size` ≥ 12 MB，`/uploads/` 可访问。
- [ ] 数据库与 `uploads/` 已纳入备份，磁盘剩余空间有人监控。
- [ ] 大屏终端已关闭睡眠/锁屏，并设置开机自启。
- [ ] 公网部署已启用 HTTPS。
