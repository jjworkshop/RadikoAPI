#!/usr/local/bin/python3.7
# coding:utf-8

"""
■ 全国のラジオ局一覧をJSONで作成 ■
makeAllStationList.py

注意：
これはローカルで実行してデータをサーバへアップロードする
出力したデータの設置場所は、getAllStations.py のあるパスに「cache/all_station.json」

author: jjworkshop.com by HIRO.
update: 2025/03/17
"""
import re
import requests
import json
import os
import html

# Fetch the content from the URL with the correct encoding
url = 'https://radiko.jp/index/'
response = requests.get(url)
response.encoding = 'utf-8'  # Ensure the correct encoding
html_content = response.text

# Find all matches for the pattern
matches = re.findall(r'<li><a href="/index/(.*?)">(.*?)</a></li>', html_content)

# Create a dictionary from the matches,
# removing the trailing '/' from the key and using only the content of the <a> tag as the value
result_dict = {match[0].rstrip('/'): re.sub(r'（.*?）', '', html.unescape(match[1])) for match in matches}

# Ensure the cache directory exists
os.makedirs('cache', exist_ok=True)

# Save the result dictionary to a JSON file with proper encoding
with open('cache/all_station.json', 'w', encoding='utf-8') as json_file:
    json.dump(result_dict, json_file, ensure_ascii=False, indent=4)

print("Content-type: text/plain; charset=utf-8\n")
print("The data has been successfully saved to cache/all_station.json.")