#!/usr/local/bin/python3.7
# coding:utf-8

"""
■ 国土地理院のAPIを利用して、緯度経度から住所情報を取得 ■
getRegionCodeAt.py
author: jjworkshop.com by HIRO.
update: 2025/02/14

パラメタ：
    lat=99.999&lon=99.999
    callサンプル:
    https://<Your site's API path>/getRegionCodeAt.py?lat=35.710460&lon=139.810709
リザルト：
    {
        "result": 0,        # 0=正常
        "processing": 0.0,  # 処理時間（ミリ秒）
        "pref_cd": 0,       # 都道府県コード
        "muni_cd": 0,       # 市区町村コード
        "pref_name": 0,     # 都道府県名
    }
"""

import cgitb
import sys
import os
import time
import urllib.request
import json
import common

start = time.perf_counter()

# CGIとしての準備
sys.stdin = open(sys.stdin.fileno(),  'r', encoding='UTF-8')
sys.stdout = open(sys.stdout.fileno(), 'w', encoding='UTF-8')
sys.stderr = open(sys.stderr.fileno(), 'w', encoding='UTF-8')
cgitb.enable()

# 引数取得
lat = 35.681382
lon = 139.766084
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
    if "lat" in grpDict:
        lat = float(grpDict["lat"])
    if "lon" in grpDict:
        lon = float(grpDict["lon"])
except Exception as ex:
    pass

# 都道府県名データ
pref_data = '''
{
    "01": "北海道",
    "02": "青森県",
    "03": "岩手県",
    "04": "宮城県",
    "05": "秋田県",
    "06": "山形県",
    "07": "福島県",
    "08": "茨城県",
    "09": "栃木県",
    "10": "群馬県",
    "11": "埼玉県",
    "12": "千葉県",
    "13": "東京都",
    "14": "神奈川県",
    "15": "新潟県",
    "16": "富山県",
    "17": "石川県",
    "18": "福井県",
    "19": "山梨県",
    "20": "長野県",
    "21": "岐阜県",
    "22": "静岡県",
    "23": "愛知県",
    "24": "三重県",
    "25": "滋賀県",
    "26": "京都府",
    "27": "大阪府",
    "28": "兵庫県",
    "29": "奈良県",
    "30": "和歌山県",
    "31": "鳥取県",
    "32": "島根県",
    "33": "岡山県",
    "34": "広島県",
    "35": "山口県",
    "36": "徳島県",
    "37": "香川県",
    "38": "愛媛県",
    "39": "高知県",
    "40": "福岡県",
    "41": "佐賀県",
    "42": "長崎県",
    "43": "熊本県",
    "44": "大分県",
    "45": "宮崎県",
    "46": "鹿児島県",
    "47": "沖縄県"
}
'''
prefs = json.loads(pref_data)

# APIエンドポイントとパラメータを定義
url = f"https://mreversegeocoder.gsi.go.jp/reverse-geocoder/LonLatToAddress?lat={lat}&lon={lon}"

# リザルトデータを初期化
pref_cd = ""
muni_cd = ""
address = ""
pref_name = ""
result = 0

# APIにGETリクエストを送信
try:
    req = common.request_as_safari(url)
    json_str = urllib.request.urlopen(req).read()
    # JSONレスポンスを解析
    data = json.loads(json_str)
    # 住所情報を抽出
    if "muniCd" in data["results"]:
        muni_cd = data["results"]["muniCd"]
        pref_cd = muni_cd[:2]
        pref_name = prefs[pref_cd] if pref_cd in prefs else ""
    else:
        # 都道府県コードが取得できない
        result = 1
except Exception as _:
    # APIからデータを取得できない
    result = 9

# 整形したJSONを出力
processing = "%.4f" % (time.perf_counter() - start)
keys = ['result', 'processing', 'pref_cd', 'muni_cd', 'pref_name']
values = [result, processing, pref_cd.lstrip('0'), muni_cd, pref_name]
common.output_json(keys, values)
exit(0)