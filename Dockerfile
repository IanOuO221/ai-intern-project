FROM python:3.10-slim
WORKDIR /app

# 先複製 requirements 並安裝，這樣改 code 時 rebuild 會比較快
COPY requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt

COPY . .

# --- 關鍵修正：建立資料夾並開放權限 ---
RUN mkdir -p /app/data && chmod -R 777 /app/data

# 注意：如果你的檔案叫 main.py，這裡要寫 main:app
CMD ["uvicorn", "main:app", "--host", "0.0.0.0", "--port", "8000"]