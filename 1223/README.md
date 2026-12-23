# Hotel Booking 作業

部署到 Render 的步驟請看 [DEPLOY.md](DEPLOY.md)。線上前台位於 `/`，管理後台位於 `/admin/login`。

依照 [Web App Design 4: Management Website of Hotel Booking](https://docs.google.com/presentation/d/1S2BCtQIQS6l1_s-8Tszf9dS2Q2jD72Bvaay7yoVGjXg/edit) 製作。投影片第 4、8–14、17–22 頁的資料表、前後台啟動、管理列表、Ajax 日期修改與取消訂房都已涵蓋。

## 啟動

在本目錄執行：

```bash
./run.sh
```

首次啟動會建立虛擬環境、安裝 `requirements.txt`、建立 SQLite 資料庫與一筆示範訂房。若有 PostgreSQL，可先設定 `DATABASE_URL`，兩個站會共用該資料庫。預設 SQLite 不需要另行安裝資料庫。

- 前台：<http://127.0.0.1:5000>
- 後台：<http://127.0.0.1:5001>
- 後台帳號：`admin`
- 後台密碼：`./run.sh` 會顯示；亦儲存在本機 `data/admin-password.txt`。可在啟動前用 `ADMIN_PASSWORD` 環境變數覆寫。

按 `Ctrl+C` 可同時關閉兩個站。資料保存在 `data/hotel.sqlite3`，重新啟動不會清掉訂房。

## 今天的驗收流程

1. 開前台填寫姓名、聯絡資料、房型、入住與退房日期，送出後記下訂房編號。
2. 開後台登入，按 Bookings，確認新訂房、客人資料、房號、日期與金額出現。
3. 修改該筆日期；畫面不重新載入，金額與資料庫會同步更新。
4. 按 Cancel 確認取消；該列會立即移除。
5. 可執行 `work/venv/bin/python -m unittest discover -s tests -v` 跑自動驗收。

日期修改會檢查退房必須晚於入住，也會阻擋同房間的重疊訂房。後台需要登入，修改與取消 API 另有 CSRF token 保護。兩個站預設只聽本機 `127.0.0.1`。
