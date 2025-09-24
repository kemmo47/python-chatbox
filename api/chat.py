from http.server import BaseHTTPRequestHandler
import json
import os
import asyncio
from typing import Dict, Any

# Import logic từ backend hiện tại
import sys
sys.path.append(os.path.join(os.path.dirname(__file__), '..', 'backend'))

try:
    # Import các functions từ main.py
    from main import load_custom_nlp_service, setup_qa_agent, add_domain_glossary
    import parlant.sdk as p
    PARLANT_AVAILABLE = True
except ImportError:
    PARLANT_AVAILABLE = False

class handler(BaseHTTPRequestHandler):
    def do_POST(self):
        content_length = int(self.headers['Content-Length'])
        post_data = self.rfile.read(content_length)
        
        try:
            data = json.loads(post_data.decode('utf-8'))
            user_message = data.get('message', '')
            
            if not user_message:
                raise ValueError("Message is required")
            
            # Chạy async chat logic
            response_data = asyncio.run(self._process_chat(user_message))
            
            self.send_response(200)
            self.send_header('Content-type', 'application/json')
            self.send_header('Access-Control-Allow-Origin', '*')
            self.send_header('Access-Control-Allow-Methods', 'POST, OPTIONS')
            self.send_header('Access-Control-Allow-Headers', 'Content-Type')
            self.end_headers()
            
            self.wfile.write(json.dumps(response_data, ensure_ascii=False).encode('utf-8'))
            
        except Exception as e:
            self.send_response(500)
            self.send_header('Content-type', 'application/json')
            self.send_header('Access-Control-Allow-Origin', '*')
            self.end_headers()
            error_response = {
                "error": str(e),
                "message": "Internal server error"
            }
            self.wfile.write(json.dumps(error_response).encode('utf-8'))

    async def _process_chat(self, message: str) -> Dict[str, Any]:
        """
        Xử lý tin nhắn chat với Parlant
        """
        if not PARLANT_AVAILABLE:
            return {
                "reply": "Parlant chưa được cài đặt. Đây là response mẫu cho: " + message,
                "timestamp": "2024-01-01T00:00:00Z",
                "agent_id": "demo"
            }
        
        try:
            # Khởi tạo Parlant server (simplified)
            async with p.Server(
                nlp_service=load_custom_nlp_service,
            ) as server:
                # Tạo hoặc lấy agent (cache logic cần thêm)
                agent = await self._get_or_create_agent(server)
                
                # Gửi message và nhận response
                session = await agent.create_session(
                    participant=p.Participant(name="User")
                )
                
                response = await session.respond(message)
                
                return {
                    "reply": response.message,
                    "timestamp": response.timestamp.isoformat() if hasattr(response, 'timestamp') else None,
                    "agent_id": agent.id
                }
                
        except Exception as e:
            return {
                "reply": "Xin lỗi, có lỗi xảy ra khi xử lý tin nhắn.",
                "error": str(e),
                "timestamp": "2024-01-01T00:00:00Z"
            }
    
    async def _get_or_create_agent(self, server):
        """
        Lấy hoặc tạo agent (cần implement caching logic)
        """
        # Tạo agent mới (trong production nên cache)
        agent = await server.create_agent(
            name="OikuraBot",
            description="日本のリサイクルショップ検索・一括査定サービス「おいくら」に関するユーザーの質問に日本語で回答するエージェントです。",
            composition_mode=p.CompositionMode.STRICT,
        )
        
        # Setup agent
        await add_domain_glossary(agent)
        await setup_qa_agent(agent)
        
        return agent

    def do_OPTIONS(self):
        self.send_response(200)
        self.send_header('Access-Control-Allow-Origin', '*')
        self.send_header('Access-Control-Allow-Methods', 'POST, OPTIONS')
        self.send_header('Access-Control-Allow-Headers', 'Content-Type')
        self.end_headers()