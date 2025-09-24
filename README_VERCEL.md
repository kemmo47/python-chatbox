# Oikura Chatbot - Vercel Deployment

Hướng dẫn deploy chatbot lên Vercel Functions.

## Cấu trúc Project

```
parlant-chatbot/
├── api/                    # Vercel Functions
│   ├── index.py           # Main API endpoint
│   ├── chat.py            # Chat endpoint với Parlant
│   └── health.py          # Health check
├── backend/               # Logic gốc
│   ├── main.py           # Parlant setup logic
│   └── qa_data.json      # Q&A data
├── vercel.json           # Vercel config
└── requirements.txt      # Python dependencies
```

## API Endpoints

- `GET /api/` - API info
- `POST /api/chat` - Chat với bot
- `GET /api/health` - Health check

## Deployment Steps

### 1. Cài đặt Vercel CLI
```bash
npm i -g vercel
```

### 2. Login Vercel
```bash
vercel login
```

### 3. Setup Environment Variables
```bash
# Thêm GEMINI_API_KEY
vercel env add GEMINI_API_KEY

# Optional: Set temperature
vercel env add GEMINI_TEMPERATURE
```

### 4. Deploy
```bash
vercel --prod
```

## Test Local

```bash
# Install dependencies
pip install -r requirements.txt

# Test với vercel dev
vercel dev
```

## API Usage

### Chat Request
```bash
curl -X POST https://your-app.vercel.app/api/chat \
  -H "Content-Type: application/json" \
  -d '{"message": "こんにちは"}'
```

### Response
```json
{
  "reply": "こんにちは！おいくらについて何かご質問はありますか？",
  "timestamp": "2024-01-01T00:00:00Z",
  "agent_id": "agent-123"
}
```

## Environment Variables

| Variable | Required | Description |
|----------|----------|-------------|
| `GEMINI_API_KEY` | Yes | Google Gemini API key |
| `GEMINI_TEMPERATURE` | No | Model temperature (default: 0.2) |

## Troubleshooting

### Import Errors
- Đảm bảo `PYTHONPATH` được set trong `vercel.json`
- Check dependencies trong `requirements.txt`

### Timeout Issues  
- Vercel Functions có limit 10s cho Hobby plan
- Consider caching agent setup

### Environment Variables
- Use `vercel env ls` để check variables
- Use `vercel env add` để thêm mới