#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
iptvorg_fetch.py —— 从 iptv-org/iptv 提取中国大陆公开直播源，作为低优先级上游备用。

设计原则（遵循项目"稳定源优先"策略）：
  1. 只取 streams/cn.m3u（中国大陆）；官网 iptv-org.github.io 的播放列表即此仓库 streams/*.m3u。
  2. 静态预筛，剔除明显不稳定/电视端不可用的线路，减少每日探测负担：
     - [Geo-blocked] / [Not 24/7] 标记（国际项目标注的地区锁/非全天）
     - 带鉴权参数 auth=/token=/key=/sign= 的付费 CCTV 子频道
     - 海外 CDN（akamaized/rakuten/amagi/tvzamora/nxplay/skygo/redge 等）——电视无代理不可靠
     - 非 .m3u8 线路、含 [] 的异常地址
  3. 英文频道名映射为中文规范名（CCTV-1/安徽卫视等），便于与现有频道合并、电视端可读。
  4. 下载失败或过滤后线路过少时保留上次缓存，不写空。

输出：raw/live/iptvorg_cn.m3u  （标准 m3u，供 live_probe_all.py / build_own_live.py 读取）
"""
import os, re, sys, subprocess

BASE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
RAW_LIVE = os.path.join(BASE, 'raw', 'live')
OUT = os.path.join(RAW_LIVE, 'iptvorg_cn.m3u')
SRC = 'https://cdn.jsdelivr.net/gh/iptv-org/iptv@master/streams/cn.m3u'

# 海外 CDN 域名特征（这些源在国内电视无代理环境下不可靠）
OVERSEAS = ('akamaized', 'rakuten', 'amagi', 'tvzamora', 'nxplay',
            'skygo', 'cdn-redge', 'restream.pdtvhd', 'amagi.tv')
# 需剔除的鉴权参数（付费/绑定设备频道）
AUTH_PARAMS = ('auth=', 'token=', 'key=', 'sign=', 'livodtoken', 'authinfo')

# 英文频道名 -> 中文规范名（覆盖主流 CCTV / 卫视 / 常见地方台）
NAME_MAP = {
    'CCTV-1': 'CCTV-1', 'CCTV-2': 'CCTV-2', 'CCTV-3': 'CCTV-3',
    'CCTV-4': 'CCTV-4', 'CCTV-5': 'CCTV-5', 'CCTV-5+': 'CCTV-5+',
    'CCTV-6': 'CCTV-6', 'CCTV-7': 'CCTV-7', 'CCTV-8': 'CCTV-8',
    'CCTV-9': 'CCTV-9', 'CCTV-10': 'CCTV-10', 'CCTV-11': 'CCTV-11',
    'CCTV-12': 'CCTV-12', 'CCTV-13': 'CCTV-13', 'CCTV-14': 'CCTV-14',
    'CCTV-15': 'CCTV-15', 'CCTV-16': 'CCTV-16', 'CCTV-17': 'CCTV-17',
    'CCTV-4K': 'CCTV-4K', 'CCTV-8K': 'CCTV-8K',
    'CCTV-4 Asia': 'CCTV-4亚洲', 'CCTV-4 America': 'CCTV-4美洲',
    'CCTV-4 Europe': 'CCTV-4欧洲',
    'CGTN': 'CGTN', 'CGTN Documentary': 'CGTN纪录',
    'CGTN Spanish': 'CGTN西班牙语', 'CGTN French': 'CGTN法语',
    'CGTN Arabic': 'CGTN阿拉伯语', 'CGTN Russian': 'CGTN俄语',
    'CETV1': '中国教育1', 'CETV2': '中国教育2', 'CETV3': '中国教育3', 'CETV4': '中国教育4',
    'Anhui TV': '安徽卫视', 'Beijing TV': '北京卫视', 'BRTV 北京卫视': '北京卫视',
    'Chongqing TV': '重庆卫视', 'CCTV': 'CCTV', 'Dragon TV International': '东方卫视',
    'Fujian TV': '福建卫视', 'Fujian Straits TV': '福建海峡卫视',
    'Guangdong TV': '广东卫视', 'Guangxi TV': '广西卫视', 'Guizhou TV': '贵州卫视',
    'Hainan TV': '海南卫视', 'Hebei TV': '河北卫视', 'Heilongjiang TV': '黑龙江卫视',
    'Henan TV': '河南卫视', 'Hubei TV': '湖北卫视', 'Hunan TV': '湖南卫视',
    'Hunan Economy Channel': '湖南经视', 'Jiangsu TV': '江苏卫视',
    'Jiangxi TV': '江西卫视', 'Jilin TV': '吉林卫视', 'Liaoning TV': '辽宁卫视',
    'Nei Monggol TV': '内蒙古卫视', 'Ningxia TV': '宁夏卫视', 'Qinghai TV': '青海卫视',
    'Shaanxi TV': '陕西卫视', 'Shandong TV': '山东卫视', 'Shanghai TV': '上海卫视',
    'Shanxi TV': '山西卫视', 'Sichuan TV': '四川卫视', 'Tianjin TV': '天津卫视',
    'Xinjiang TV': '新疆卫视', 'Xizang TV': '西藏卫视', 'Yunnan TV': '云南卫视',
    'Zhejiang TV': '浙江卫视', 'Zhejiang TV International': '浙江国际',
    'Guangzhou TV': '广州综合', 'Shenzhen TV': '深圳卫视',
    'Xiamen Star TV China': '厦门卫视',
    'VOA美国之音': 'VOA美国之音',
}


def clean_name(raw):
    """去画质后缀与标记，再映射中文。"""
    n = re.sub(r'\s*\([0-9]+[pi]\)\s*$', '', raw).strip()
    n = re.sub(r'\s*\[[^\]]*\]\s*$', '', n).strip()
    return NAME_MAP.get(n, n)


def keep(hdr, url):
    """静态预筛：剔除明显不稳定/电视端不可用的线路。"""
    if 'Geo-blocked' in hdr or 'Not 24/7' in hdr:
        return False
    low = url.lower()
    if any(k in low for k in AUTH_PARAMS):
        return False
    if any(k in low for k in OVERSEAS):
        return False
    if '.m3u8' not in low or '[' in url or ']' in url:
        return False
    if not low.startswith(('http://', 'https://')):
        return False
    return True


def main():
    tmp = os.path.join(RAW_LIVE, 'iptvorg_cn.m3u.tmp')
    os.makedirs(RAW_LIVE, exist_ok=True)
    p = subprocess.run(['curl', '-s', '-L', '-m', '30', '-o', tmp, SRC],
                       capture_output=True, text=True, timeout=40)
    if p.returncode != 0 or not os.path.exists(tmp) or os.path.getsize(tmp) < 1000:
        print('  ✗ iptv-org cn.m3u 下载失败，保留原缓存')
        if os.path.exists(tmp):
            os.unlink(tmp)
        return

    text = open(tmp, encoding='utf-8', errors='replace').read()
    lines = [x.strip() for x in text.splitlines()]
    out = ['#EXTM3U']
    pending = None
    total = 0
    for l in lines:
        if l.startswith('#EXTINF'):
            m = re.search(r',\s*(.+)$', l)
            pending = m.group(1).strip() if m else None
        elif l.startswith('http') and pending:
            total += 1
            if keep(pending or '', l):
                out.append('#EXTINF:-1,' + clean_name(pending))
                out.append(l)
            pending = None
    kept = (len(out) - 1) // 2
    if kept < 20:
        print(f'  ✗ 过滤后仅 {kept} 条(<20)，判定异常，保留原缓存')
        os.unlink(tmp)
        return
    # 把过滤结果写入临时文件后原子替换（注意写入的不是原始下载文件）
    with open(tmp, 'w', encoding='utf-8') as f:
        f.write('\n'.join(out) + '\n')
    os.replace(tmp, OUT)
    print(f'  ✓ iptvorg_cn.m3u: 原始 {total} 条 -> 过滤保留 {kept} 条 ({os.path.getsize(OUT)} B)')


if __name__ == '__main__':
    main()
