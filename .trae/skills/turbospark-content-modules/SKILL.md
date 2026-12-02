---
name: turbospark-content-modules
description: 为 TURBO SPARK 增加内容模块：学习教程分页、游戏成就图片墙、Liquipedia 电竞选手/海报、账号导航与后台入口、构建性能优化。当用户要求新增教程/成就/电竞数据/登录入口时使用。
---

# 内容模块接入规范

> 图层路径约定：`base/`、`effects/`、`modules/`、`pages/`、`account/`，新建图层必须放进对应分类。

## 内容关联与图谱（relations / graph）

- 构建期：`src/core/relations.js` 扫描双链（排除代码块）、计算反链/相关笔记/项目技术栈映射，并输出固定坐标图谱；`build.js` 在项目装配后调用。
- 页面：笔记页 `noteRelationBlock`、项目页 `projectRelationBlock`；`/graph/` 由 `graphPage(ctx)` 输出，`src/client/graph.js` 负责 Canvas 交互。
- 样式：`pages/relations.css`、`pages/graph.css`；图谱页 `section: 'knowledge'`，图谱与评论样式只在知识库 section 加载。

## 学习路线（tutorials）

- 数据：不再维护独立教程 JSON；`build.js` 从知识库分区与索引笔记的双链顺序生成 `ctx.learningPaths`，每条路线含总览、入门/进阶/实践步骤与引用笔记。
- 页面：`pages.js` 的 `tutorialsPage(ctx)`；`build.js` 只生成 `tutorials/index.html`，路线详情以 `#path-N` 锚点呈现，不再分页。
- 首页：`reloadPage` 渲染 `.home-tutorials` 区块，取前 6 条路线，卡片跳转到教程页对应锚点。
- 样式：`modules/tutorials.css` 复用卡片；`modules/learning-paths.css` 负责路线头部、步骤时间线与移动端布局。

## 游戏成就（achievements）

- 数据：`data/achievements.json`（games + items）；图片目录 `src/static/achievements/`，构建时复制到 `dist/assets/achievements`。
- 页面：`pages.js` 的 `achievementsPage(ctx)`，`build.js` 写 `achievements/index.html`。
- 交互：`src/client/layers/modules/achievements.js` 按 `data-game` 切换 `hidden`；`modules/achievements.css` 负责 16:9 封面、稀有度徽章与响应式网格。
- 导航：放在「私密」下拉的 `children` 中，避免一级导航过长。
- `image` 为空时用游戏色渐变占位，用户后续把截图放进目录并填 `assets/achievements/文件名`。

## 电竞（Liquipedia）

- 抓取：`scripts/fetch-liquipedia.js`
  - API 必须带 `User-Agent` 与 gzip（`Accept-Encoding: gzip`），否则 406；
  - 每次请求间隔 1.2s；遇到 429 保留人工核对兜底值，不中断；
  - 输出 `data/esports-liquipedia.json`（titles / players / posters）。
- 合并：`build.js` 把 liquipedia 的 titles/players/posters 合入 `ctx.esports`，按 key 去重。
- 渲染：`src/islands/esports.jsx` 增加 `.player-grid` 与 `.poster-grid`；样式在 `src/client/layers/modules/esports-liquipedia.css`。
- 版权：只保存公开 Infobox 字段与外链；海报用 CSS 渐变绘制、链接回 Liquipedia，不直接下载官方图片。
- 补充战队：`scripts/enrich-esports.js` 只追加不覆盖。

## 账号导航与后台

- `layout.js` 输出 `data-auth-login`（登录）与登录后的 `data-auth-account` 头像块；`src/client/layers/account/auth-nav.js` 请求 `/api/auth/me`，显示头像菜单（个人中心 / 后台管理 / 退出登录），未登录保持登录入口。
- 账号中心：`pages.js` 的 `accountPage(ctx)` → `/account.html`；`src/client/layers/pages/account.js/css` 负责展示头像、昵称、邮箱、加入时间、角色，编辑昵称/简介、修改密码、退出。
- 账号接口：`GET/PUT /api/account/profile`、`POST /api/account/password`；`server/lib/auth.js` 的 `publicUser` 返回 `avatar`/`bio`，改密后会重新签发会话；管理员 `ensureAdminByEnv` 默认昵称「无根生」、头像 `/assets/avatar/wugensheng.jpg`。
- `server/index.js` 默认端口 5173，带 `/api/auth/*`、`/api/account/*` 与 `/api/admin/*`；`npm run dev` 现在等于 build + server（含 API），纯静态用 `npm run dev:static`。
- 登录/注册页由 `authPage` 生成；普通用户登录后默认进入 `/account.html`，管理员进入 `/admin.html`；后台页由 `adminPage` 生成。

## 留言板（messages）

- 页面：`pages.js` 的 `messagesPage(ctx)`，`build.js` 写 `messages/index.html`；导航放在「个人」后。
- 前端：`src/client/layers/pages/messages.js` 请求 `GET /api/messages?limit=100`、提交 `POST /api/messages`；纯 DOM + `textContent` 渲染防 XSS；含预览、字数统计、最新/最早排序。
- 服务端：`server/index.js` 的 `/api/messages`，GET 只返回 `public:true` 的条目；POST 校验昵称/留言/邮箱/网址、蜜罐 `hp`、每 IP 5 次/分钟限流，写入 `data/inbox.jsonl`；后台收件箱继续可查看/删除。
- 样式：`src/client/layers/pages/messages.css`，1000px 居中，SAY HELLO 标题 + 全站留言列表 + 留言区表单。

## 说说与待办（moments）

- 数据：`data/moments.json`（author / status / todos / moments）；构建期由 `build.js` 读入 `ctx.moments`。
- 页面：`pages.js` 的 `momentsPage(ctx)` → `/moments/`；`src/client/layers/pages/moments.js` + `moments.css`。
- 管理员模式：非 `SITE_STATIC` 构建输出编辑 UI；`moments.js` 请求 `/api/auth/me`，仅 `admin` 显示编辑栏、说说操作与待办操作；普通访客只读。
- 接口：`GET/PUT /api/admin/moments`；保存后 `requestBuild()` 自动排队重建，前端按 `buildId` 轮询构建完成后刷新。
- 编辑字段：说说正文、日期、标签、配图路径；待办完成状态、文本新增/删除。图片只接受站内相对路径或 http(s) 地址。

## 更新日志（updates）

- 页面：`pages.js` 的 `updatesPage(ctx)` → `updates.html`；采用 `.log-page` 垂直时间线：左侧日期（暖金色）、中间竖线、右侧卡片。
- 卡片：标题 + 最新/分类标签 + 摘要 + 要点；数据来自 `data/updates.json`。
- 交互：`src/client/layers/pages/updates.js` 按 `[data-upd-filter]` 过滤 `.log-item`；样式在 `pages/updates-log.css`。

## 构建性能

- `build.js` 用 `esbuild.transformSync` 压缩 `app.css`、`app.js`、`auth.js`、`admin.js` 与所有 layers CSS/JS。
- `src/client/layers/base/perf.css`：教程/成就/海报卡片 `content-visibility: auto`，移动端降低流光 blur。
- 已有优化保持不变：字体 preload、背景图 `fetchpriority=high`、静态资源 immutable 缓存、br/gz 预压缩。

## 验证

- `node build.js && npm run check`。
- 无头 Chrome 检查：首页 `.tutorial-card` = 12、`.home-motto p` = 3；`/tutorials/` = 12 卡；`/achievements/` = 12 卡 + 5 tab；`/esports/` = 32 选手 + 15 海报 + 24 队伍；`overflowX = 0`、无 JS 异常。
- 验证前清 Service Worker；用 `npm run dev`（5173）才能测试账号 API。