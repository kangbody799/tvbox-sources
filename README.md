# 📺 TVBox 影视仓 / 影视 播放源整合

> 一个自动维护的电视播放源（订阅）整合仓库。把零散、失效、需要代理的源，整理成**电视能直接打开**的订阅文件。

![点播主订阅](https://img.shields.io/badge/点播主订阅-104源-brightgreen) ![快速精选](https://img.shields.io/badge/快速精选-88源-success) ![直播频道](https://img.shields.io/badge/直播频道-1302-blue) ![直播可播](https://img.shields.io/badge/实测可播-339频道-blueviolet) ![更新](https://img.shields.io/badge/每日自动更新-orange) ![License](https://img.shields.io/badge/license-MIT-lightgrey) [![每日源自动更新](https://github.com/lhw828/tvbox-sources/actions/workflows/daily_test.yml/badge.svg?branch=main)](https://github.com/lhw828/tvbox-sources/actions/workflows/daily_test.yml)
---

## 🎯 为什么有这个项目

在电视（尤其国内网络、老安卓设备）上用影视仓 / TVBox / 影视 时，常遇到三类问题：

1. 订阅源东一块西一块，格式不统一；
2. 很多源挂了、过期了，或者变成"域名待售"页面；
3. 大量好源托管在 GitHub，电视直连打不开，得靠 `gh-proxy` 之类代理——而这些代理本身也经常失效。

本项目做了三件事：

- **整合**：把多个上游多仓列表收敛去重；
- **修复**：把 GitHub 源统一改写成 `cdn.jsdelivr.net/gh/...` 直连地址（电视无需代理即可打开）；失效的源单独隔离；
- **可维护**：一条命令重新测活、重新生成，并配有每日自动检测的 GitHub Actions。

---

## 📊 当前状态（一眼看懂）

> 本节由脚本自动更新，是你打开项目第一眼能看到的最新快照。所有数字均为**直连实测**（模拟电视、无代理），不是理论值。

<!-- STATUS:START -->
> 最近一次点播检测：2026-12-20 21:49:44 CST（直连(模拟电视,无代理)）
> 点播：收录 **243** 源 → 电视可用 **104** 源（主订阅 **104** ｜ 快速精选 **88** ｜ 改写救活 **36** ｜ 失效隔离 **139** ｜ 前置广告降权 **0**）
> 直播：最近构建 2026-12-21 14:30:13 CST ｜ **1302** 频道（实测可播 **339**） / **1999** 条线路 ｜ 线路台账 **1514** 条（本次可播 **813**） ｜ 分 **10** 组
<!-- STATUS:END -->

### 🎁 你能得到什么

复制下面任一 CDN 链接，粘贴到影视仓 / TVBox 的订阅地址栏，**电视无需代理、无需翻墙**即可直接用：

| | 点播（看剧/电影） | 直播（电视频道） |
|---|---|---|
| **推荐地址** | [`tvbox.json`](https://cdn.jsdelivr.net/gh/lhw828/tvbox-sources@main/subscriptions/tvbox.json) | [`iptv_own.json`](https://cdn.jsdelivr.net/gh/lhw828/tvbox-sources@main/subscriptions/iptv_own.json) |
| **当前规模** | 104 个可用源，含 88 个低延迟精选 | 1302 频道（339 实测可播），10 个分组 |
| **特点** | 自动去重、测活、广告源降权 | 多线路合并 + 质量轮转，优质线路靠前 |

> 完整地址与多种格式（m3u / txt / 分组）见下方 [📡 如何使用](#-如何使用电视端)。

### 📈 点播源情况

- **104 个可用源**进入主订阅，按「无广告优先 → 组内延迟从快到慢」排序，名称前的 `001./002.` 编号即排名。
- **88 个快速精选**（延迟 < 1.5s）单独放在 `tvbox_fast.json`，适合追求秒开的用户。
- **前置广告降权**：带广告落地页的源（如影视仓/OK影视分发域名）即便延迟低也整体后置，且不进精选 —— 详见 [`sources/ad_gated.json`](sources/ad_gated.json)。
- **失效隔离 135 个**：挂了、过期、变成"域名待售"页的源单独存放，不会拖慢电视端。
- **改写救活 36 个**：托管在 GitHub 等电视直连不了的源，统一改写为 `cdn.jsdelivr.net` 直连地址后复测通过才收录。

### 📺 直播源情况

- **1302 频道 / 1999 条线路**，分央视、卫视、4K8K、国际频道、地方、咪咕、影视轮播、游戏赛事、春晚轮播、其他共 10 组；实测可播 339 频道。
- **同频道多线路合并**：一个频道保留多条来源线路，按质量轮转排序，某条挂了电视端可自动切下一条。
- **稳定源 / 短效源分离**：央视频每日签发、聚盒聚合等易过期源**不进每日流水线**，单独存放，避免误选失效线路。
- **上游备用来源**：老刘备、Kimentanm、范明明、YanG、akira 三源、NativeWasmTv 央视固定 CDN、vbskycn/iptv、iptv-org/iptv —— 多源互为备份，单一来源挂了不影响整体。
- **质量轮转**：优质线路（连续成功≥3次）靠前、冷藏线路（连续失败≥3次）置末尾，每周日自动复扫"复活"检测。

### 🕒 最近更新

- **自动更新**：GitHub Actions 每天**北京时间 15:37**（低负载时段）自动跑点播 + 直播两套流水线，可用的更新、失效的移出，任一步失败都保留上次成功内容。可点上方徽章看运行历史。
- **手动触发**：Actions 页面可随时手动运行；本地一条命令 `bash scripts/update_live.sh` 即可全量刷新。
- **CDN 自动刷新**：每次推送后自动调用 jsDelivr Purge API，订阅链接几分钟内生效，无需手动清缓存。

### 🏆 相比其他源项目的优势

| 对比项 | 常见做法 | 本项目 |
|---|---|---|
| **电视直连** | GitHub 源需代理 / gh-proxy，代理常失效 | 统一改写为 `cdn.jsdelivr.net`，**电视零代理直连** |
| **失效源处理** | 挂了仍留在列表里，电视端反复卡顿 | 每日实测，**失效自动隔离**，不污染主订阅 |
| **前置广告** | 低延迟广告源霸占前排，看片前有广告 | 识别落地页广告并**整体降权**，不进精选 |
| **直播质量** | 静态列表，线路挂了就黑屏 | **多线路 + 质量轮转**，优质靠前、失败冷藏、每周复活 |
| **稳定性分级** | 签发源/短效源混在主列表，频繁失效 | 稳定源与短效源**物理分离**，各按合适频率更新 |
| **失败兜底** | 更新失败返回空订阅，电视端直接报错 | `last_good` 快照**自动回退**，永不返回空 |
| **可维护性** | 手工整理，难以持续 | 全脚本化 + **每日自动更新** + 失败回退，一条命令重建 |

---

## 📡 如何使用（电视端）

在影视仓 / TVBox / 影视 的「设置 → 订阅 / 配置地址 / 仓库」中填入下面任一地址。所有地址已套用 jsDelivr CDN，**电视无需代理即可直连**，复制整条粘贴到电视即可。

### 点播源

| 用途 | 订阅地址（CDN 直链） |
|---|---|
| **主订阅（推荐）** | `https://cdn.jsdelivr.net/gh/lhw828/tvbox-sources@refs/heads/main/subscriptions/tvbox.json` |
| **精选快速源** | `https://cdn.jsdelivr.net/gh/lhw828/tvbox-sources@refs/heads/main/subscriptions/tvbox_fast.json` |
| **纯链接 TXT** | `https://cdn.jsdelivr.net/gh/lhw828/tvbox-sources@refs/heads/main/subscriptions/tvbox.txt` |
| **按来源分组** | `https://cdn.jsdelivr.net/gh/lhw828/tvbox-sources@refs/heads/main/subscriptions/by_source.json` |

> 主订阅含全部已验证可用的源：**无前置广告的源优先，组内按响应速度排序**；带广告落地页的源（如影视仓/OK影视分发域名）即便延迟低也整体后置，且不进入快速精选。快速源只保留延迟 < 1.5s 且无前置广告的；分组订阅含「大象」分组。降权清单见 `sources/ad_gated.json`。
> CDN 可能有几分钟缓存，刚更新后未生效可稍等，或在地址末尾加 `?t=时间戳` 强制刷新。`@refs/heads/main` 也可换成更短的 `@main`（等价）。

### 📺 直播源（独立，与点播互不影响）

直播源已按**稳定性**拆成两套，互不干扰：

| 类别 | 来源 | 更新方式 | 订阅地址 |
|---|---|---|---|
| **✅ 稳定源（推荐）** | 老刘备 / Kimentanm / 范明明 / YanG / akira 三源 / NativeWasmTv 央视固定 CDN / **vbskycn/iptv4、iptv-org/iptv（上游备用）** | 每日自动刷新、每日探测 | `https://cdn.jsdelivr.net/gh/lhw828/tvbox-sources@main/subscriptions/iptv_own.json` |
| **⚠️ 短效备用源** | 央视频匿名签发（短效签名）/ 聚盒聚合站 | **不进每日流水线**，按需手动刷新 | `https://cdn.jsdelivr.net/gh/lhw828/tvbox-sources@main/subscriptions/live_unstable.json` |

其他格式：

| 用途 | 订阅地址（CDN 直链） |
|---|---|
| 稳定源 m3u | `https://cdn.jsdelivr.net/gh/lhw828/tvbox-sources@main/subscriptions/iptv_own.m3u` |
| 实测可播精选 | `https://cdn.jsdelivr.net/gh/lhw828/tvbox-sources@main/subscriptions/iptv_verified.m3u` |
| 短效源 m3u | `https://cdn.jsdelivr.net/gh/lhw828/tvbox-sources@main/subscriptions/live_unstable.m3u` |

> 稳定源每条频道保留多条线路并**按质量轮转排序**：优质线路（连续成功≥3次）最优先 → 实测可播 → 电视专用协议(mitv/rtmp) → 运营商直连 → 普通 m3u8 → 带鉴权参数 → **冷藏线路（连续失败≥3次，一律置末尾）**。`mitv://` 为小米电视专用协议，自动探测工具测不出但在电视上可播，已保留。
>
> **质量轮转**：线路按时序质量分三档（优质/常规/冷藏），日常探测跳过冷藏线路以节省时间；每周日（UTC）全量复扫一次，冷藏线路连续成功即自动"复活"回归前排。台账见 `data/live_line_quality.json`。
>
> 短效源**已去重**且完全独立存放，不参与每日扫描，避免电视端误选几小时就过期的线路。央视频频道需要重新签发时才更新，刷新后记得清 CDN 缓存。vbskycn/iptv 的 `iptv4.txt` 与 iptv-org/iptv 的 `cn.m3u` 作为上游备用纳入每日探测，但来源优先级最低（9 / 10）——同频道有其他可播线路时不会抢占前排。iptv-org 源已静态过滤地区锁、非全天、海外 CDN 与鉴权频道，英文频道名映射为中文。详细统计见 [`reports/live_own_report.md`](reports/live_own_report.md)。

---

## 📁 目录结构

```
tvbox-sources/
├── subscriptions/          # 最终给电视用的订阅文件（直接用这里）
│   ├── tvbox.json          # 主订阅：无广告源优先，组内按速度排序
│   ├── tvbox_fast.json     # 精选：快速源(排除前置广告源)
│   ├── tvbox.txt           # 纯链接，逐行导入用
│   ├── by_source.json      # 按上游来源分组
│   ├── iptv_own.json       # 自建直播源（独立于点播）
│   ├── iptv_own.m3u        # 自建直播 m3u（全量）
│   ├── iptv_verified.m3u   # 实测可播精选 m3u
│   ├── live_*.txt          # 稳定源分组明细
│   ├── live_unstable.*     # 短效备用源(m3u/txt/json)
│   ├── ntv_all.m3u         # nTv 插件清单(非影视仓)
│   └── ntv_webview.txt     # nTv webview 频道(非影视仓)
├── sources/                # 分类隔离
│   ├── dead.json           # 失效源（含失败原因）
│   ├── rewritten.json      # 改写记录（原始 → 电视友好地址）
│   └── adult.json          # 大象分组
├── data/
│   ├── all_sources.json    # 收集去重后的全量源
│   ├── extra_seeds.json    # 额外种子（可自行增删）
│   ├── juhe_sources.json   # 聚合站抓取的链接缓存
│   ├── tv_result.json      # 直连检测原始结果
│   └── last_good/          # 上次成功的订阅快照（失败时回退）
├── reports/                # 检测报告与资产清单
├── scripts/                # 抓取 / 测活 / 构建 / 一键更新脚本
│   ├── update_all.sh       # 点播一键更新
│   ├── update_live.sh      # 直播稳定源一键更新(含 iptv-org 抓取)
│   ├── iptvorg_fetch.py    # iptv-org/iptv 中国大陆源抓取+静态预筛
│   ├── live_quality.py     # 直播线路质量轮转台账
│   └── ...
└── .github/workflows/
    └── daily_test.yml      # 每日自动检测并更新
```

---

## 🔄 本地更新

```bash
pip install requests
bash scripts/update_all.sh          # 更新点播源
bash scripts/update_live.sh         # 更新直播稳定源（每日流水线）
bash scripts/update_unstable_live.sh # 按需刷新短效源（央视频签发/聚盒/webview）
```

> 短效源**不要**每日跑：它不进入每日扫描，需要时手动执行，刷新后建议运行 `python scripts/purge_jsdelivr.py` 清 CDN 缓存。
> 如果电脑直连外网不通，可设置 `TVBOX_PROXY=http://127.0.0.1:2080`（仅用于抓取上游列表；电视可用性检测始终走直连，保证贴近电视真实环境）。
> 想新增稳定直播来源，编辑 `scripts/live_probe_all.py` 与 `scripts/build_own_live.py` 的 `SOURCE_FILES`。

---

## 🛡️ 失败回退（保证不返回空订阅）

点播与直播的构建脚本在写出交付文件前都会做异常检测：可用源为空、或较上次成功结果骤降超过 50% 时，**自动从 `data/last_good/` 恢复上一次成功的订阅文件**。每次构建成功后会自动快照到该目录。GitHub Actions 里即使某一步失败，也会保留上次成功的订阅内容。

---

## 🔧 改写规则

| 原始形式 | 电视友好地址 |
|---|---|
| `raw.githubusercontent.com/u/r/branch/path` | `cdn.jsdelivr.net/gh/u/r@branch/path` |
| `github.com/u/r/blob/branch/path` | `cdn.jsdelivr.net/gh/u/r@branch/path` |
| `gh-proxy.com` / `ghproxy.net` / `fastgit.cc` / `ghfast.top` 等代理前缀 | `cdn.jsdelivr.net/gh/...` |
| `raw.bgithub.xyz/u/r/branch/path` | `cdn.jsdelivr.net/gh/u/r@branch/path` |
| 含中文的路径 | 自动做百分号编码 |

只有改写后**直连复测通过**的才会进入主订阅；改不活的进 `sources/dead.json`。

---

## ⏰ 自动更新

GitHub Actions 每天 **北京时间 15:37**（UTC 07:37，低负载时段）自动跑一遍**点播 + 直播稳定源**两套更新：可用的源会更新订阅文件并自动提交，失效的会被移出主订阅；任一步失败都会保留上次成功的订阅内容。短效源不在此列，需手动刷新。也可在 Actions 页面手动触发。

---

## ⚠️ 免责声明

- 本项目**不存储任何视频内容**，仅整理公开网络的订阅配置地址；
- 所有资源来自互联网，仅供学习研究，请勿用于商业用途；
- 源的可用性随时间变化，不保证长期有效；请使用方遵守当地法律法规。

---

## 📄 License

[MIT](LICENSE)
