#!/usr/local/bin/python3.7
# coding:utf-8

"""
共通ルーチン
"""

import json
import math
import unicodedata
from decimal import Decimal, ROUND_HALF_UP
from urllib.parse import urlparse
import urllib.request

# 整形したJSONを出力
def output_json(k, v):
    dic = {}
    dic.update(zip(k, v))
    # json_str = json.dumps(dic, indent=2, ensure_ascii=False, sort_keys=False)
    json_str = json.dumps(dic, ensure_ascii=False)
    print("Content-type: application/json; charset=utf-8\n")
    print(json_str)

# 文字列がINTか？
def is_int(s):
    try:
        int(s)
        return True
    except ValueError:
        return False

# hh:mm を分（数値）に変換
def hhmm2minute(hhmm):
    parts = hhmm.split(':')
    if len(parts) == 2 and is_int(parts[0]) and is_int(parts[1]):
        return int(parts[0]) * 60 + int(parts[1])
    return 0

# 緯度経度の座標（度）から（分）秒は切り捨て
def deg2dmStr(deg):
    # 度から度分秒への変換
    h = math.modf(deg)[1]
    m = math.modf(math.modf(deg)[0] * 60)[1]
    s = math.modf(math.modf(deg)[0] * 60)[0]*60 + 0    # 29捨30入にするなら 30
    if Decimal(str(s)).quantize(Decimal('0'), rounding=ROUND_HALF_UP) == 60:
        s = 0
        m = m + 1
    if Decimal(str(m)).quantize(Decimal('0'), rounding=ROUND_HALF_UP) == 60:
        m = 0
        h = h + 1
    dms_tap = (int(Decimal(h).quantize(Decimal('0'), rounding=ROUND_HALF_UP)),
                int(Decimal(m).quantize(Decimal('0'), rounding=ROUND_HALF_UP)),
                int(Decimal(s).quantize(Decimal('0'), rounding=ROUND_HALF_UP)))
    return "%d.%02d" % (dms_tap[0], dms_tap[1])

# 文字列を浮動小数点に変換
def str2float(fstr):
    f = 0.0
    try:
        f = float(fstr)
    except Exception as _:
        pass
    return f

# urllib.request リクエストのUAを偽装
def request_as_safari(url):
    headers = {"User-Agent": "Mozilla/5.0 (iPhone; CPU iPhone OS 14_5 like Mac OS X) AppleWebKit/605.1.15 (KHTML, like Gecko) Version/14.1 Mobile/15E148 Safari/604.1"}
    return urllib.request.Request(url, None, headers)

# URLからスキーマを取得
def getScheme(url):
    try:
        parsed_url = urlparse(url)
        return parsed_url.scheme
    except Exception as _:
        return ""

# URLからドメインを取得
def getDomain(url):
    try:
        parsed_url = urlparse(url)
        return parsed_url.netloc
    except Exception as _:
        return ""

# 文字列のバイト数を取得（全角文字は２バイト）
def len_count(moji):
    count = 0
    for c in moji:
        if unicodedata.east_asian_width(c) in 'FWA':
            count += 2
        else:
            count += 1
    return count
