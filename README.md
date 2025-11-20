# 「らじすな」API

iOS/Androidアプリ「らじすな」で利用しているRadiko関連の各種APIとなります。  
「らじすな」で使う場合は、以下APIをサーバにアップロードし、アプリ側ソースを修正し、正しくURLを設定（API_PATHに）する必要があります。

| API | Description |
| --- | --- |
| common.py | 共通処理郡 |
| getAllStations.py | 全放送局データを取得（makeAllStationList.py の出力データ「all_station.json」を利用） |
| makeAllStationList.py | 全国のラジオ局一覧をJSONで作成（ローカルで処理し「all_station.json」をAPIパスへアップロード） |
| getRegionCodeAt.py | 現在位置から都道府県情報を取得 |
| getStationListAt.py | 現在位置の放送局データを取得 |
| getTimeTable.py | 指定した放送局の番組データを取得 |

「らじすな」では、以下のAPIも利用していますが、こちらは必須ではないので不要ならソースから参照しないように削除して下さい。

| API | Description |
| --- | --- |
| checkLastUpdateNews.py | 自前のBLOG等の更新をチェックし、アプリの最新情報があるかどうか取得 |
| checkLicenseKey.py | アプリのライセンス登録を確認し、クーポン付与する情報を取得 |

　  
■ 「らじすな」ソースコード

[らじすな for iOS with Watch](https://github.com/jjworkshop/Radisna-iOS)  
[らじすな for Android](https://github.com/jjworkshop/Radisna-Android)




