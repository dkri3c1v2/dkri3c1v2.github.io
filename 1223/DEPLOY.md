# 免費部署到 Render

這個目錄可作為 Render Web Service 的 Root Directory。前台位於 `/`，管理後台位於 `/admin/login`，兩者共用一個 PostgreSQL 資料庫與一個免費 Web Service。

## 1. 建立資料庫

在 Render 選 **New → Postgres**，選 **Free**，記下建立後的 **Internal Database URL**。資料庫與稍後的 Web Service 請選相同區域。免費 Render Postgres 會在建立後 30 天到期；資料若需保留更久，請定期匯出或改用其他資料庫方案。

## 2. 建立網站服務

在 Render 選 **New → Web Service**，連接 `dkri3c1v2/dkri3c1v2.github.io` 的 `main` 分支，並設定：

| 欄位 | 值 |
| --- | --- |
| Root Directory | `1223` |
| Language | `Python 3` |
| Build Command | `pip install -r requirements.txt` |
| Start Command | `bash deploy.sh` |
| Instance Type | `Free` |

在 **Environment** 設定以下變數，請勿把實際值放進 GitHub：

| 變數 | 值 |
| --- | --- |
| `DATABASE_URL` | 第 1 步的 Internal Database URL |
| `SECRET_KEY` | 隨機字串，可在本機執行 `python3 -c 'import secrets; print(secrets.token_hex(32))'` 產生 |
| `ADMIN_PASSWORD` | 自行設定的管理員密碼 |

部署顯示 **Live** 後，開啟 `https://<你的服務名稱>.onrender.com/`；後台登入頁在同一網址的 `/admin/login`，帳號為 `admin`。

## 資料與限制

- 啟動時會建立資料表、三種房型和一筆示範訂房。本機 `data/hotel.sqlite3` 及密碼檔不會上傳，因此本機既有訂房不會自動出現在雲端。
- 免費 Web Service 閒置 15 分鐘後會休眠，下次開啟可能要等約一分鐘。
- Render 的服務檔案系統不適合保存資料；此部署使用 PostgreSQL 保存訂房。
- 如果部署失敗，在 Render 的 **Deploys** 和 **Logs** 查看最後一行錯誤。缺少環境變數時，`deploy.sh` 會直接停止並提示缺少哪個變數。

參考：[Render Flask 部署文件](https://render.com/docs/deploy-flask)及[免費方案限制](https://render.com/docs/free)。
