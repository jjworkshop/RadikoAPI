#!/usr/local/bin/python3.7
# coding:utf-8

"""
■ radikoのAPIを利用して放送局リストを取得 ■
getStationListAt.py
author: jjworkshop.com by HIRO.
update: 2025/02/14

パラメタ：
    lat=99.999&lon=99.999
    callサンプル:
    https://<Your site's API path>/getStationListAt.py?pcd=11
リザルト：
    {
        "result": 0,        # 0=正常
        "processing": 0.0,  # 処理時間（ミリ秒）
        "radiko_url": "xx", # 処理時間（ミリ秒）
        "stations": [       # 放送局リスト
            {"id": "TBS",
             "name": "TBSラジオ"
             "logo": "..224x100.png",
             "href": "url"
            }...
        ],
    }
"""

import os
import json
import time
import sys
import cgitb
import urllib.request
import xml.etree.ElementTree as ET
from datetime import datetime
import common

start = time.perf_counter()

# CGIとしての準備
sys.stdin = open(sys.stdin.fileno(), 'r', encoding='UTF-8')
sys.stdout = open(sys.stdout.fileno(), 'w', encoding='UTF-8')
sys.stderr = open(sys.stderr.fileno(), 'w', encoding='UTF-8')
cgitb.enable()

# 引数取得
pno = 13
grpDict = {}
getVal = os.environ.get('QUERY_STRING')
try:
    if getVal is None:
        grpList = sys.argv[1].split('&')    # コマンドラインより
    else:
        grpList = getVal.split('&')         # CGIからの場合
    for grp in grpList:
        tmpList = grp.split('=')
        grpDict[tmpList[0]] = tmpList[1]
    if "pno" in grpDict:
        pno = int(grpDict["pno"])
except Exception as ex:
    pass

# キャッシュディレクトリを定義
cache_dir = "cache"
if not os.path.exists(cache_dir):
    os.makedirs(cache_dir)

# キャッシュファイルのパスを定義
cache_file = os.path.join(cache_dir, f"cache_{pno}_{datetime.now().strftime('%Y%m%d')}.json")

# 古いキャッシュファイルを削除
for file in os.listdir(cache_dir):
    if file.startswith(f"cache_{pno}_") and file != os.path.basename(cache_file):
        os.remove(os.path.join(cache_dir, file))

# キャッシュが存在するか確認
if os.path.exists(cache_file):
    with open(cache_file, 'r', encoding='utf-8') as f:
        cache_data = json.load(f)
    processing = "%.4f" % (time.perf_counter() - start)
    cache_data['processing'] = processing
    common.output_json(cache_data.keys(), cache_data.values())
    exit(0)

# APIエンドポイントとパラメータを定義
url = f"https://radiko.jp/v3/station/list/JP{pno}.xml"

# リザルトデータを初期化
result = 0
stations = []

# APIにGETリクエストを送信
try:
    req = common.request_as_safari(url)
    xml_data = urllib.request.urlopen(req).read()
    # XMLデータを解析
    root = ET.fromstring(xml_data)
    # 必要な情報を抽出
    for station in root.findall('station'):
        station_info = {
            'id': station.find('id').text,
            'name': station.find('name').text if station.find('name') is not None else "",
            'logo': station.find('logo').text if station.find('logo') is not None else "",
            'href': station.find('href').text if station.find('href') is not None else ""
        }
        stations.append(station_info)
except Exception as _:
    # APIからデータを取得できない
    result = 9

# 整形したJSONを出力
processing = "%.4f" % (time.perf_counter() - start)
keys = ['result', 'processing', 'radiko_url', 'pref_cd', 'stations']
values = [result, processing, "https://radiko.jp", pno, stations]
output_data = dict(zip(keys, values))

# キャッシュファイルに保存
with open(cache_file, 'w', encoding='utf-8') as f:
    json.dump(output_data, f, ensure_ascii=False, indent=4)

common.output_json(keys, values)
exit(0)