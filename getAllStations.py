#!/usr/local/bin/python3.7
# coding:utf-8

"""
■ 全国のラジオ局一覧を取得作成（makeAllStationList.py で出力したJSONを取得） ■
getAllStations.py

callサンプル:
https://<Your site's API path>/getAllStations.py

author: jjworkshop.com by HIRO.
update: 2025/03/17
"""

import json

# ファイルの内容を読み込む
with open('cache/all_station.json', 'r', encoding='utf-8') as file:
    file_content = file.read()

# 内容をJSONに変換
stations_json = json.loads(file_content)

# JSON内容をミニマイズして出力
print("Content-type: application/json; charset=utf-8\n")
print(json.dumps(stations_json, ensure_ascii=False))