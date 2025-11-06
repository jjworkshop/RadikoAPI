#!/usr/local/bin/python3.7
# coding:utf-8

"""
■ radikoのAPIを利用して指定放送局（id指定）の本日を起点に前後１周間の番組リストを取得（[5:00〜28:59]Ver） ■
getTimeTable.py
author: jjworkshop.com by HIRO.
update: 2025/02/14

パラメタ：
    lat=99.999&lon=99.999
    callサンプル:
    https://<Your site's API path>/getTimeTable.py?id=TBS
リザルト：
    {
        "result": 0,        # 0=正常
        "processing": 0.0,  # 処理時間（ミリ秒）
        "time_table": {       # 番組リスト
            "yyyymmdd": [{
                "prog_id": "11193833",
                "ft": "20250210050000",
                "to": "20250210063000",
                "title": "おはよう定食・一直線",
                "day": "2月10日(月)",
                "from_to": "5時0分〜6時30分",
                "url": "https://www.tbsradio.jp/ohayou/",
                "pfm": "片桐千晶",
                "img": "https://program-static.cf.radiko.jp/xwef05ul1o.jpg",
                "tags": "健康|朝のニュースを効率良く"
                }...
            ]...
        },
    }
"""

import cgitb
import sys
import os
import time
import datetime
import urllib.request
import xml.etree.ElementTree as ET
import json
import common

start = time.perf_counter()

# CGIとしての準備
sys.stdin = open(sys.stdin.fileno(), 'r', encoding='UTF-8')
sys.stdout = open(sys.stdout.fileno(), 'w', encoding='UTF-8')
sys.stderr = open(sys.stderr.fileno(), 'w', encoding='UTF-8')
cgitb.enable()

# 引数取得
station_id = ""
grpDict = {}
getVal = os.environ.get('QUERY_STRING')
try:
    if getVal is None:
        grpList = sys.argv[1].split('&')  # コマンドラインより
    else:
        grpList = getVal.split('&')  # CGIからの場合
    for grp in grpList:
        tmpList = grp.split('=')
        grpDict[tmpList[0]] = tmpList[1]
    if "id" in grpDict:
        station_id = grpDict["id"]
except Exception as ex:
    pass

weekdays = ["月", "火", "水", "木", "金", "土", "日"]

# キャッシュディレクトリを定義
cache_dir = "cache"
if not os.path.exists(cache_dir):
    os.makedirs(cache_dir)

# キャッシュファイルのパスを定義
cache_file = os.path.join(cache_dir, f"cache_{station_id}_{datetime.date.today().strftime('%Y%m%d')}.json")

# 古いキャッシュファイルを削除
for file in os.listdir(cache_dir):
    if file.startswith(f"cache_{station_id}_") and file != os.path.basename(cache_file):
        os.remove(os.path.join(cache_dir, file))

# キャッシュが存在するか確認
if os.path.exists(cache_file):
    with open(cache_file, 'r', encoding='utf-8') as f:
        cache_data = json.load(f)
    processing = "%.4f" % (time.perf_counter() - start)
    cache_data['processing'] = processing
    common.output_json(cache_data.keys(), cache_data.values())
    exit(0)


# 本日を起点に前後１周間の日付を配列で作成
def get_week_dates(fmt='%Y%m%d'):
    today = datetime.date.today()
    start_date = today - datetime.timedelta(days=7)
    end_date = today + datetime.timedelta(days=6)
    dt_list = []
    for i in range((end_date - start_date).days + 1):
        date = start_date + datetime.timedelta(days=i)
        dt_list.append(date.strftime(fmt))
    return dt_list


# YYYYMMDDHHMMSS を 月日に変換
def to_jmd(dt):
    try:
        odt = datetime.datetime.strptime(dt, "%Y%m%d%H%M%S")
        return odt.strftime("%-m月%-d日") + f"({weekdays[odt.weekday()]})"
    except Exception as _:
        return dt


# YYYYMMDDHHMMSS を 時分に変換（flg == True 0:00〜4:59:59は+24）
def to_jhm(flg, dt):
    try:
        odt = datetime.datetime.strptime(dt, "%Y%m%d%H%M%S")
        if flg:
            hh = int(odt.strftime("%-H")) + 24
            return odt.strftime(f"{hh}時%M分")
        else:
            return odt.strftime("%-H時%M分")
    except Exception as _:
        return dt


# YYYYMMDDHHMMSS を datetimeに
def to_datetime(dt):
    try:
        return datetime.datetime.strptime(dt, "%Y%m%d%H%M%S")
    except Exception as _:
        return None


# 指定日付の番組リストを取得
def get_program_of(dt, sid):
    data = []
    url = f"https://radiko.jp/v3/program/station/date/{dt}/{sid}.xml"
    # APIにGETリクエストを送信
    try:
        req = common.request_as_safari(url)
        xml_data = urllib.request.urlopen(req).read()
        # XMLデータを解析
        root = ET.fromstring(xml_data)
        # 必要な情報を抽出
        for prog in root.findall('.//prog'):
            ft = prog.get('ft')
            to = prog.get('to')
            ft_dt = to_datetime(ft)
            day = ft_dt
            one_day_ago = False
            if datetime.time(0, 0, 0) <= ft_dt.time() <= datetime.time(4, 59, 59):
                # 1日前の日付に変更
                one_day_ago = True
                day = day - datetime.timedelta(days=1)
            prog_id = prog.get('id')
            title = prog.find('title').text if prog.find('title') is not None else ""
            url = prog.find('url').text if prog.find('url') is not None else ""
            pfm = prog.find('pfm').text if prog.find('pfm') is not None else ""
            img = prog.find('img').text if prog.find('img') is not None else ""
            tags = "|".join([tag.find('name').text for tag in prog.findall('.//tag/item')])
            data.append({
                'day': day.strftime("%Y%m%d"),
                'one_day_ago': one_day_ago,
                'prog_id': prog_id,
                'ft': ft,
                'to': to,
                'title': title,
                'url': url if url is not None else "",
                'pfm': pfm if pfm is not None else "",
                'img': img if img is not None else "",
                'tags': tags
            })
    except Exception as _:
        pass
    return data


# 本日を起点に前後１周間の番組を取得
programs = []
date_list = get_week_dates()
for ymd in date_list:
    programs += get_program_of(ymd, station_id)

# 5:00〜28:59(am4:59)までを１日として再編成（00:00〜04:59:59は１日前）
time_table = {}
for ymd in date_list:
    filtered_programs = [program for program in programs if program['day'] == ymd]
    items = []
    for item in filtered_programs:
        from_to = to_jhm(item['one_day_ago'], item['ft']) + "〜" + to_jhm(item['one_day_ago'], item['to'])
        items.append({
            'prog_id': item['prog_id'],
            'ft': item['ft'],
            'to': item['to'],
            'title': item['title'],
            'day': to_jmd(f"{item['day']}000000"),
            'from_to': from_to,
            'url': item['url'],
            'pfm': item['pfm'],
            'img': item['img'],
            'tags': item['tags'],
        })
    time_table[ymd] = items

# 整形したJSONを出力
processing = "%.4f" % (time.perf_counter() - start)
keys = ['result', 'processing', 'id', 'time_table']
values = [0, processing, station_id, time_table]
output_data = dict(zip(keys, values))

# キャッシュファイルに保存
with open(cache_file, 'w', encoding='utf-8') as f:
    json.dump(output_data, f, ensure_ascii=False, indent=4)

common.output_json(keys, values)
exit(0)
