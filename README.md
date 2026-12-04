# Trợ lý ẩm thực (Buổi 7)

Ứng dụng Streamlit chatbot tư vấn món ăn từ `menu.csv`, sử dụng Gemini API.

## Chạy local

```bash
python -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
cp .streamlit/secrets.toml.example .streamlit/secrets.toml  # rồi điền key
streamlit run streamlit_chat.py
```

## Deploy Streamlit Community Cloud

1. Vào https://share.streamlit.io và đăng nhập bằng GitHub.
2. **New app** → chọn repo này → branch `main` → main file `streamlit_chat.py`.
3. Trong **Advanced settings → Secrets**, dán:

   ```toml
   GEMINI_API_KEY = "your-api-key"
   ```

4. Bấm **Deploy**.

## Bảo mật

- Không bao giờ commit `.env` hay `.streamlit/secrets.toml`.
- API key chỉ nằm trong Streamlit Secrets (hoặc biến môi trường khi chạy local).
