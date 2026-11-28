# StudyPilot 部署文档

本文档说明如何将本项目部署到阿里云 Linux 服务器。项目形态为「FastAPI 后端 + React 构建产物前端 + PostgreSQL 16」，通过 Docker Compose 编排为两个容器。文档覆盖上线前、上线中、上线后的检查单，命令均可直接复制执行。

> 本系统用于课程演示与个人使用：单机部署，不含高可用与多副本。上线前必须修改默认数据库口令；模型 API Key 由每个账号在页面内自行配置，部署级环境变量不参与智能体调用。

---

## 一、部署架构

```
用户浏览器 ──HTTP/HTTPS──> Nginx (80/443，可选)
                             └── / ──> 127.0.0.1:8000 (web 容器，uvicorn)
                                             │
                        ┌────────────────────┼──────────────────────────┐
                        │                    │                          │
              PostgreSQL 16（db 容器）   外部模型 API            命名卷 attachments
              卷 studypilot_pgdata    DeepSeek / 通义 / OpenAI   附件 + .model-encryption.key
              单表 records（JSON）    （HTTPS 出网）             │
                                                          宿主机 ./logs（分级日志）
```

与参考文档（海上风电运维智能体）的关键差异，影响部署决策：

| 项目 | 说明 |
|---|---|
| 运行时 | **全部在容器内**。服务器不安装 Python、Node.js、PostgreSQL，只需 Docker Engine 与 Compose V2 |
| 前后端 | **前端在镜像构建阶段生成**：`node:22-alpine` 执行 `npm ci && npm run build`，运行镜像为 `python:3.12-slim`，直接托管 `code/frontend/dist` |
| 数据库 | 容器内 **PostgreSQL 16**，业务数据集中在单表 `records`（`owner` + `kind` + JSON），不是多表关系模型 |
| 配置读取 | `.env` 由 Compose 注入为容器环境变量；`.env` 已被 `.dockerignore` 与 `.gitignore` 排除 |
| 模型 Key | **每个账号在页面配置**，后端用 Fernet 加密存库，密钥文件位于附件卷（`.model-encryption.key`）；未配置时 `/api/agent` 返回 409 |
| 长连接 | **没有 WebSocket / SSE**，全部为普通 HTTP 请求；反向代理只需放宽读超时 |
| 后台作业 | 无定时任务、无队列；单进程 uvicorn，未启用多 worker |
| 健康检查 | `GET /api/health` **执行一次数据库查询**；Compose 配置 5 秒间隔、20 次重试、10 秒启动宽限 |
| 日志 | `code/backend/logging.json`：级别 `WARNING`，关闭访问日志，输出到 stderr 与 `/app/logs`，5 MB × 3 份轮转 |
| 数据库迁移 | 无迁移工具，应用启动时建表；结构变更需人工处理并提前备份 |
| 资源 | 构建阶段峰值 2–3 GB；运行态约 0.5–0.9 GB（web + db + 守护进程 + 系统） |

---

## 二、服务器规格与容量

**规格建议**

| 场景 | CPU | 内存 | 磁盘 | 说明 |
|---|---|---|---|---|
| 演示 / 单人使用 | 2 核 | 4 GB | 40 GB ESSD | 构建与运行均有富余 |
| 多人试用（≤10 人） | 2 核 | 4 GB | 40 GB ESSD | 瓶颈在模型调用耗时，不在服务器 |
| 低配机型 | 2 核 | 2 GB | 20 GB ESSD | 必须开启 2–4 GB swap，否则镜像构建会因内存不足被终止 |


**磁盘容量估算**（按本项目实际数据形态）：

| 项目 | 占用 | 说明 |
|---|---|---|
| 基础镜像与应用镜像 | 约 1.2–1.8 GB | `postgres:16-alpine`、`node:22-alpine`、`python:3.12-slim`、应用镜像 |
| 构建缓存 | 0–3 GB | 可用 `docker builder prune` 回收 |
| 数据库卷 | 起步数 MB | 单表 JSON，增长缓慢 |
| 附件卷 | 随上传增长 | 应用限制单文件 10 MB |
| 日志 | 最多约 30 MB | 5 MB × 3 × 2 类日志文件 |

**带宽**：页面与接口流量很小，消耗集中在镜像与依赖下载（约 300–600 MB）。建议按流量计费并将峰值设为 10 Mbps，或使用 3 Mbps 固定带宽起步。

---

## 三、服务器环境准备

```bash
# 1. 基础软件与时区
sudo apt-get update && sudo apt-get install -y curl ca-certificates gnupg unzip tar tzdata
sudo ln -sf /usr/share/zoneinfo/Asia/Shanghai /etc/localtime

# 2. 依赖版本：需要 Docker 24+ 与 Compose V2（docker compose 子命令）
docker --version && docker compose version

# 3. 安装 Docker（阿里云 docker-ce 源；官方脚本在国内常被重置）
sudo install -m 0755 -d /etc/apt/keyrings
curl -fsSL https://mirrors.aliyun.com/docker-ce/linux/ubuntu/gpg \
  | sudo gpg --dearmor -o /etc/apt/keyrings/docker.gpg
sudo chmod a+r /etc/apt/keyrings/docker.gpg
echo "deb [arch=$(dpkg --print-architecture) signed-by=/etc/apt/keyrings/docker.gpg] \
https://mirrors.aliyun.com/docker-ce/linux/ubuntu $(. /etc/os-release && echo $VERSION_CODENAME) stable" \
  | sudo tee /etc/apt/sources.list.d/docker.list
sudo apt-get update
sudo apt-get install -y docker-ce docker-ce-cli containerd.io docker-buildx-plugin docker-compose-plugin
sudo systemctl enable --now docker

# 4. 镜像加速（地址在「容器镜像服务 → 镜像工具 → 镜像加速器」获取）
sudo mkdir -p /etc/docker
sudo tee /etc/docker/daemon.json >/dev/null <<'EOF'
{
  "registry-mirrors": ["https://<你的ID>.mirror.aliyuncs.com"]
}
EOF
sudo systemctl restart docker

# 5. 小内存机型开启 swap（构建阶段必需）
sudo fallocate -l 4G /swapfile || sudo dd if=/dev/zero of=/swapfile bs=1M count=4096
sudo chmod 600 /swapfile && sudo mkswap /swapfile && sudo swapon /swapfile
echo '/swapfile none swap sw 0 0' | sudo tee -a /etc/fstab
free -h

# 6. 目录规划
sudo mkdir -p /opt/studypilot/logs /opt/studypilot/backup
```

**DNS 自检**：阿里云 ECS 上常见 `/etc/resolv.conf` 只指向 `127.0.0.53` 而解析服务未工作，表现为 `lookup ... server misbehaving`。自检与修复：

```bash
getent hosts mirrors.aliyun.com || {
  sudo cp /etc/resolv.conf /etc/resolv.conf.bak
  printf 'nameserver 100.100.2.136\nnameserver 100.100.2.138\nnameserver 223.5.5.5\n' | sudo tee /etc/resolv.conf
}
```

**安全组 / 防火墙**
| 协议 | 端口 | 授权对象 | 用途 |
|---|---|---|---|
| TCP | 22 | 你的出口 IP | SSH 管理 |
| TCP | 8000 | 0.0.0.0/0 | 直接 IP 访问（演示） |
| TCP | 80 / 443 | 0.0.0.0/0 | 使用域名与 HTTPS 时开放 |

数据库端口 5432 不对公网开放，只在 Compose 内部网络通信。

### PostgreSQL 初始化（容器内）

本项目不在宿主机安装 PostgreSQL，数据库由 Compose 的 `db` 服务提供，账号与库名固定为 `studypilot` / `studypilot`，口令来自 `.env` 的 `POSTGRES_PASSWORD`。

```bash
cd /opt/studypilot
docker compose -p studypilot up -d db
docker compose -p studypilot exec -T db psql -U studypilot -c 'select 1'
```

说明：
- 首次启动时 PostgreSQL 自动完成初始化，数据写入命名卷 `studypilot_pgdata`；
- 应用启动时执行建表，**不需要手工建库建表**；
- 项目没有迁移工具，`create_all` 只新建缺失的表，不会修改已有表结构；
- 修改 `POSTGRES_PASSWORD` 前需确认与数据卷中的口令一致，否则应用无法连接数据库。

---

## 四、部署步骤

### 1. 获取代码


**方式 A：服务器直接获取（推荐，不依赖本地网络）**

```bash
cd /tmp && rm -rf src src.zip
curl -fL --retry 3 --max-time 900 -o src.zip https://codeload.github.com/xddb4/agent-practice-demo/zip/refs/heads/develop
unzip -q src.zip -d src
cd src/agent-practice-demo-develop
printf '\n.venv\n' >> .dockerignore
ls Dockerfile compose.yaml code/backend/requirements.txt code/frontend/package-lock.json
tar -czf /opt/studypilot-deploy.tgz --exclude=agent-practice-demo-develop/.venv -C /tmp/src agent-practice-demo-develop
ls -lh /opt/studypilot-deploy.tgz
```

**方式 B：本地打包后上传**

本地需为完整克隆（`git clone` 或 `git pull` 之后的状态）：

```powershell
powershell -ExecutionPolicy Bypass -File .\deploy\package.ps1
scp -o StrictHostKeyChecking=accept-new .\deploy\dist\studypilot-deploy-<时间戳>.tgz root@<公网IP>:/opt/
```

打包脚本会校验关键文件，工作副本不完整时直接报错退出。

上传部署脚本：

```powershell
scp -o StrictHostKeyChecking=accept-new .\deploy\deploy-aliyun.sh root@<公网IP>:/opt/
```

> 部署包使用 `.tgz`：PowerShell 的 `Compress-Archive` 以反斜杠作为路径分隔符，Linux 解压后文件名会带 `\`，导致找不到 `compose.yaml`。
> `scp` 建议携带 `-o StrictHostKeyChecking=accept-new`，避免首次连接卡在主机指纹确认。

### 2. 配置环境变量

一键脚本会自动生成 `.env` 并写入随机口令；手工部署时：

```bash
cd /opt/studypilot
cp .env.example .env
sed -i "s|^POSTGRES_PASSWORD=.*|POSTGRES_PASSWORD=$(head -c 24 /dev/urandom | base64 | tr -dc 'A-Za-z0-9' | head -c 20)|" .env
chmod 600 .env
```

| 变量 | 必填 | 说明 |
|---|---|---|
| `POSTGRES_PASSWORD` | 是 | 数据库口令，Compose 拼接进 `DATABASE_URL`，需与数据卷一致 |
| `TAVILY_API_KEY` | 否 | 个性化推荐的联网检索能力 |
| `MODEL_PROVIDER` / `MODEL_BASE_URL` / `MODEL_NAME` / `VISION_MODEL` | 否 | 用户未配置模型时的兜底展示值 |
| `MODEL_JSON_MODE` / `MODEL_THINKING` / `MODEL_SUPPORTS_VISION` | 否 | 结构化输出与能力开关 |

模型 API Key 不写入 `.env`：每个账号在「个人空间 → 模型 API 设置」配置，后端加密存储。

### 3. 初始化数据库

```bash
cd /opt/studypilot
docker compose -p studypilot up -d db
docker compose -p studypilot exec -T db psql -U studypilot -c 'select 1'
```
建表由应用启动时完成，验证方式见下一步的健康检查。

### 4. Docker Compose 托管

```bash
cd /opt/studypilot
export COMPOSE_PROJECT_NAME=studypilot
docker compose -p studypilot up -d --build --wait --wait-timeout 900
```

关于运行方式（按 `Dockerfile` 与 `compose.yaml` 核对）：

> **保持单进程。** 运行命令为 `uvicorn backend.app.main:app --app-dir code --host 0.0.0.0 --port 8000 --log-level warning --no-access-log --log-config code/backend/logging.json`，未指定 `--workers`。应用内部存在基于进程内存的状态（会话查询、模型配置上下文），多 worker 之间不共享。
>
> **自启与重启**：两个服务均为 `restart: unless-stopped`，服务器重启后自动恢复；容器异常退出时 Docker 自动拉起。
>
> **健康检查**：`web` 通过 Python 请求 `/api/health`（含数据库查询），`db` 使用 `pg_isready`；`--wait` 会等到两者 healthy 才返回。
>
> **端口绑定决定访问范围**：仅用 IP 演示时为 `0.0.0.0:8000:8000`；前置 Nginx 时使用 `127.0.0.1:8000:8000`。
>
> **数据卷名称由项目名决定**：统一使用 `-p studypilot`，卷固定为 `studypilot_pgdata` 与 `studypilot_attachments`；若 `compose.yaml` 内含 `name:` 字段，会被项目名覆盖，避免卷名漂移。
 
验证：

```bash
docker compose -p studypilot ps
curl -s http://127.0.0.1:8000/api/health
# {"status":"ok","agent":"offline","model":null,"database":"postgresql","material_retrieval":"local_keyword_v1"}
```

### 5. Nginx 配置

```nginx
# /etc/nginx/conf.d/studypilot.conf
server {
    listen 80;
    server_name studypilot.example.cn;
    client_max_body_size 12m;        # 应用侧附件上限 10 MB
    location / {
        proxy_pass http://127.0.0.1:8000;
        proxy_set_header Host $host;
        proxy_set_header X-Real-IP $remote_addr;
        proxy_set_header X-Forwarded-For $proxy_add_x_forwarded_for;
        proxy_set_header X-Forwarded-Proto $scheme;
        proxy_read_timeout 120s;     # 智能体调用模型耗时较长
        proxy_send_timeout 120s;
    }
}
```

```bash
sudo nginx -t && sudo systemctl reload nginx
```

要点（均来自本项目行为）：

- **无 WebSocket / SSE**：不需要升级头与关闭缓冲，配置疏忽不会导致功能异常。
- **读超时**：`POST /api/agent` 为同步请求，模型调用可能持续数十秒，`proxy_read_timeout` 不应低于 120 秒，否则前端收到 504。
- **附件大小**：应用限制 10 MB，Nginx 默认 1 MB，不调整会先被 413 拦截。
- **静态资源**：由后端 `StaticFiles` 托管，响应头对 `.html/.css/.js` 设置 `no-store`，无需额外缓存配置。

### 6. HTTPS 与防火墙

```bash
sudo apt-get install -y certbot python3-certbot-nginx
sudo certbot --nginx -d studypilot.example.cn
sudo ufw allow OpenSSH && sudo ufw allow 'Nginx Full' && sudo ufw enable
```
中国大陆节点使用域名对外提供 Web 服务需完成 ICP 备案。备案完成前可使用 `http://<公网IP>:8000`，该方式不加密传输，仅建议用于课程演示。

---

## 五、发布检查单

### A. 发布准备检查

**版本和范围**
- [ ] 已确认发布版本（记录部署包时间戳或 `git rev-parse HEAD`）
- [ ] 已确认本次变更范围，关联需求或 Issue
- [ ] 已明确本次演示/验收的时间与负责人
- [ ] 已通知参与演示的成员

**代码和构建**
- [ ] 后端测试通过：`python -m pytest -q`
- [ ] 前端检查通过：`npm run format:check`、`npm test`、`npm run build`
- [ ] 部署包关键文件齐全：`Dockerfile`、`compose.yaml`、`code/backend`、`code/frontend`
- [ ] 已确认 `compose.yaml` 的端口、卷与环境变量配置
- [ ] 已确认无表结构变更，或已准备人工处理脚本

### B. 配置检查

- [ ] `.env` 已创建，权限 `600`
- [ ] `POSTGRES_PASSWORD` 非示例值
- [ ] `.env` 中不含真实模型 Key
- [ ] 服务器可访问模型服务：`curl -sI https://api.deepseek.com`
- [ ] 服务器时区为 `Asia/Shanghai`（`date` 确认）
- [ ] `MODEL_ENCRYPTION_KEY_FILE` 指向附件卷（默认 `/app/uploads/.model-encryption.key`）
- [ ] `.env` 已被 `.dockerignore` 与 `.gitignore` 排除
- [ ] 仅用 IP 演示时，端口映射为 `0.0.0.0:8000:8000`

### C. 数据库检查

本项目的业务数据全部在 PostgreSQL 容器中，数据库是部署中最重要的一环。

- [ ] `docker compose -p studypilot ps` 中 db 为 `healthy`
- [ ] `docker compose -p studypilot exec -T db psql -U studypilot -c 'select 1'` 正常
- [ ] 已完成一次备份，且文件非空
- [ ] 附件卷存在：`docker volume ls | grep studypilot_attachments`
- [ ] 已确认卷名与备份脚本一致（`studypilot_pgdata`、`studypilot_attachments`）
- [ ] 磁盘剩余 ≥ 20%
- [ ] 已规划备份策略（每日逻辑备份，保留 7 天）

备份与恢复：

```bash
cd /opt/studypilot
STAMP=$(date +%F_%H%M)
# 逻辑备份数据库
docker compose -p studypilot exec -T db pg_dump -U studypilot studypilot > "backup/db_${STAMP}.sql"
# 打包附件卷（含模型加密密钥）
docker run --rm -v studypilot_attachments:/data -v "$PWD/backup":/backup \
  alpine tar czf "/backup/attachments_${STAMP}.tgz" -C /data .
# 恢复（先停止 web 避免写入）
docker compose -p studypilot stop web
cat backup/db_2026-11-28_1200.sql | docker compose -p studypilot exec -T db psql -U studypilot studypilot
docker compose -p studypilot start web
```

定时备份（`cron`）：

```
10 3 * * * cd /opt/studypilot && docker compose -p studypilot exec -T db pg_dump -U studypilot studypilot > backup/db_$(date +\%F).sql && find backup -name 'db_*.sql' -mtime +7 -delete
```

### D. 基础设施检查

- [ ] 服务器规格充足（见第二章）；`free -h`、`df -h` 正常
- [ ] 安全组仅开放 22（限制来源 IP）与 8000；使用 Nginx 时仅开放 80/443，**不开放 5432**
- [ ] Docker 与 Compose V2 可用：`docker info`、`docker compose version`
- [ ] 镜像加速器已生效：`docker info | grep -A2 'Registry Mirrors'`
- [ ] DNS 正常：`getent hosts mirrors.aliyun.com`
- [ ] 防火墙规则已确认：`sudo ufw status`
- [ ] Nginx 配置检查通过：`nginx -t`
- [ ] HTTPS 证书有效且可续期：`sudo certbot renew --dry-run`
- [ ] 时间同步正常：`timedatectl`（时钟偏差会影响会话有效期与日志排序）
- [ ] 监控与告警已配置：CPU、内存、磁盘、`/api/health` 探测
### E. 发布执行检查
- [ ] 已打开发布记录，记录每个操作与时间点
- [ ] 已确认当前线上状态：`curl -s http://127.0.0.1:8000/api/health`
- [ ] 已手动备份数据库并保留部署包，便于回滚
- [ ] 已确认没有正在进行的演示或数据写入
- [ ] 已获取部署包并解压到 `/opt/studypilot`
- [ ] 已执行 `docker compose -p studypilot up -d --build --wait --wait-timeout 900`
- [ ] `docker compose -p studypilot ps` 中两个服务均为 `healthy`
- [ ] 已观察日志：`docker compose -p studypilot logs --tail 100 web`
- [ ] 未发现异常后才对外公布

**重建对运行中请求的影响**：`web` 容器重建期间服务不可用（数十秒至数分钟，取决于构建缓存），正在进行中的生成请求会中断；已保存的任务、方案与证据在数据库中不受影响。建议在无演示进行时更新。

常用命令：

```bash
cd /opt/studypilot
docker compose -p studypilot up -d --build --wait --wait-timeout 900
curl -s http://127.0.0.1:8000/api/health
```

### F. 发布验证检查

**技术验证**
- [ ] 首页可以正常访问，浏览器控制台无严重错误
- [ ] 静态资源加载正常（`Ctrl + F5` 后无 404）
- [ ] `/docs` 可打开
- [ ] 无明显 404 / 500 / 超时（含 Nginx 504）
- [ ] `logs/server.warning.log`、`logs/server.error.log` 已生成
- [ ] 
**业务验证**
- [ ] 注册与登录成功
- [ ] 个人空间 → 模型 API 设置可保存，并通过「保存并测试连接」
- [ ] 生成一次候选，出核对表单且**不自动写入**正式任务
- [ ] 新建任务后刷新页面，数据仍在
- [ ] 上传一份附件（≤10 MB）可正常解析或保存
- [ ] 
**监控验证**
- [ ] 5xx 错误率与延迟正常（生成请求的延迟主要取决于模型服务）
- [ ] 内存稳定（运行态约 0.5–0.9 GB，持续增长需排查）
- [ ] 磁盘使用率与增长速度可控
- [ ] 模型 API 调用成功率与额度正常

验证命令：

```bash
curl -s http://127.0.0.1:8000/api/health
docker compose -p studypilot ps
docker stats --no-stream
```

### G. 发布完成检查

- [ ] 已确认发布成功，记录部署包时间戳与 Commit SHA
- [ ] 已通知相关人员发布结果
- [ ] 已保留目标版本的部署包与发布前数据库备份
- [ ] 已确认回滚路径可用
- [ ] 已归档发布记录与验证结果

---

## 六、运维手册

### 健康检查与监控

| 接口 | 用途 | 返回 |
|---|---|---|
| `GET /api/health` | 应用与数据库连通性探针（执行一次数据库查询），同时返回模型配置状态 | `{"status":"ok","agent":"offline","model":null,"database":"postgresql","material_retrieval":"local_keyword_v1"}` |

| 监控项 | 方式 | 建议阈值 |
|---|---|---|
| 应用存活 | 每 5 分钟请求 `/api/health` | 连续 3 次失败告警 |
| 容器状态 | `docker compose -p studypilot ps` | 出现 Restarting 立即排查 |
| 磁盘 | `df -h /` | 使用率 > 80% 告警 |
| 内存 | `free -h` | 持续 > 85% 考虑升配 |
| 错误日志 | `logs/server.error.log` | 出现 ERROR 记录即关注 |

```bash
# 存活探测（crontab）
*/5 * * * * curl -fsS --max-time 5 http://127.0.0.1:8000/api/health >/dev/null || echo "studypilot down $(date)" >> /var/log/studypilot-alert.log
```

### 日志与审计

- 容器日志同时写入 stdout 与 `/app/logs`，级别为 `WARNING`，访问日志关闭；`code/backend/logging.json` 定义格式与轮转策略。
- 文件按类型分离：`logs/server.warning.log`、`logs/server.error.log`，5 MB × 3 份轮转。
- 排查具体请求时使用 `docker compose -p studypilot logs --tail 200 web`。
- 业务记录保存在 `records` 表，按 `owner` 隔离；系统没有独立审计表。

### 容量维护

```bash
df -h && du -sh /var/lib/docker
docker system df
docker image prune -f
docker builder prune -f
```

```sql
-- 查看数据库大小分布
SELECT relname, pg_size_pretty(pg_total_relation_size(oid))
FROM pg_class
WHERE relkind = 'r' AND relnamespace = 'public'::regnamespace
ORDER BY pg_total_relation_size(oid) DESC
LIMIT 10;
```

演示结束后可清理测试账号数据，或重建数据卷（`down -v` 后重新启动，会清空全部业务数据）。

### 停止服务

```bash
docker compose -p studypilot stop        # 停止容器，数据保留
docker compose -p studypilot start       # 恢复
docker compose -p studypilot restart web # 仅重启应用
docker compose -p studypilot down        # 删除容器，保留卷
docker compose -p studypilot down -v     # 删除容器与卷，数据清空
```

---

## 七、上线前的账号与数据处理

### 1. 账号

- 系统没有角色体系，各账号数据按 `owner` 隔离；第一个注册的账号没有管理员权限。
- 演示前自行注册账号即可；如需重置某个账号的口令，可在数据库层直接更新该记录的哈希字段并重启 `web`。

### 2. 数据

- **默认口令**：`POSTGRES_PASSWORD` 必须替换，不得沿用示例值。
- **模型 Key**：每账号在页面配置，后端加密存储；加密密钥文件位于附件卷（`.model-encryption.key`），丢失后所有用户需重新填写 Key。
- **演示数据**：演示结束后可清理测试账号相关记录，或重建数据卷（会清空全部业务数据）。
- **隐私**：用户上传的附件与证据正文保存在附件卷与数据库中，交付演示环境时应告知使用者；系统未提供账号注销与数据导出功能。

---

## 八、内网与离线部署

**离线服务器（不能上网）**

```bash
# 联网机器上构建并导出镜像
docker compose -p studypilot build
docker save studypilot-web:latest postgres:16-alpine -o studypilot-images.tar

# 传输到离线服务器
scp studypilot-images.tar root@<IP>:/opt/
docker load -i /opt/studypilot-images.tar

# 离线启动
cd /opt/studypilot && docker compose -p studypilot up -d --no-build --wait --wait-timeout 300
```

**构建加速**

```dockerfile
# 前端阶段，npm ci 之前
RUN npm config set registry https://registry.npmmirror.com
# 后端阶段
RUN pip install --no-cache-dir -i https://mirrors.aliyun.com/pypi/simple/ -r requirements.txt
```

**基础镜像拉取失败时**，从公共镜像站拉取并打回官方标签，Compose 与构建会直接使用本地镜像：

```bash
docker pull docker.m.daocloud.io/library/postgres:16-alpine
docker tag  docker.m.daocloud.io/library/postgres:16-alpine postgres:16-alpine
# node:22-alpine、python:3.12-slim 同理
```

**仅能通过代理出网时**，在 `web` 服务下增加代理变量：

```yaml
environment:
  HTTPS_PROXY: http://<代理地址>:<端口>
  HTTP_PROXY: http://<代理地址>:<端口>
```

**使用云数据库**时，删除 `db` 服务与 `depends_on`，将 `DATABASE_URL` 指向数据库内网地址，备份策略改由该数据库的备份能力承担。

---

## 九、回滚方案

```bash
cd /opt/studypilot

# 代码回滚：获取目标版本的部署包后执行更新脚本
scp studypilot-deploy-<目标版本>.tgz root@<IP>:/opt/
ssh root@<IP> "bash /opt/update-deploy.sh /opt/studypilot-deploy-<目标版本>.tgz"

# 数据回滚（谨慎，会丢失备份时间点之后的数据）
docker compose -p studypilot stop web
cat backup/before-update-<时间>.sql | docker compose -p studypilot exec -T db psql -U studypilot studypilot
docker compose -p studypilot start web

# 验证
curl -s http://127.0.0.1:8000/api/health
```

更新脚本会保留 `.env`、备份数据库、重新应用构建与端口配置。由于没有迁移工具，跨版本升级前必须备份；回滚数据前需确认影响范围。

---

## 十、常见问题

| 现象 | 原因 | 处理 |
|---|---|---|
| 浏览器打不开，容器为 healthy | 端口映射为 `127.0.0.1`，或安全组未放行 8000 | 改为 `0.0.0.0:8000:8000`；放行安全组 |
| `curl: (35) ... get.docker.com` | 无法访问官方安装脚本 | 使用阿里云 docker-ce 源安装 |
| `lookup ... server misbehaving` | DNS 解析异常 | `/etc/resolv.conf` 指向 `100.100.2.136`、`100.100.2.138`、`223.5.5.5` |
| 拉取镜像 `not found` | 加速器不提供该镜像 | 公共镜像站拉取后打回官方标签 |
| pip 下载速度极低 | 未使用国内源 | Dockerfile 增加 `-i https://mirrors.aliyun.com/pypi/simple/` |
| 构建报 `rpc error ... EOF` | 内存不足被终止 | 开启 swap 或提升规格 |
| 构建卡在 `Pulling` | 基础镜像拉取超时 | 配置加速器或预拉取镜像 |
| `scp: No such file or directory` | 本地文件路径错误 | 确认 `deploy/dist` 下的实际文件名 |
| 密码提示处反复 `Permission denied` | 输入法全角字符或大小写错误 | 切换英文输入法重试；必要时控制台重置口令并重启实例 |
| 智能体提示未配置模型 | 未在页面填写 Key | 注册后进入「个人空间 → 模型 API 设置」 |
| 上传附件返回 413 | 反向代理限制 | `client_max_body_size 12m` |
| `logs` 目录为空 | 无 warning 及以上级别日志 | 使用 `docker compose logs` 查看标准输出 |
| 用户 Key 全部失效 | 加密密钥文件丢失 | 从附件卷备份恢复该文件 |

---

## 十一、最终发布检查卡

```
□ 服务器 2C4G / Ubuntu 22.04 / 40 GB                        □ 安全组 22 + 8000 已放行
□ .env 已生成且权限 600，口令非示例值                        □ Dockerfile 已换国内源
□ swap 已开启（构建必需）                                   □ 三个基础镜像已在本地
□ docker compose ps 两个服务 healthy                        □ /api/health 返回 database: postgresql
□ compose 端口为 0.0.0.0:8000:8000（仅 IP 演示时）           □ 浏览器能打开并完成注册
□ 模型 Key 已配置且测试连接通过                              □ 生成候选不会自动写库
□ logs/ 下已产生日志文件                                    □ 备份命令跑通且文件非空
□ 已记录本次部署版本                                        □ 答辩前完成一次完整演练与录屏
```
