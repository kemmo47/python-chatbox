import asyncio
import json
import os
import re
import unicodedata
from dotenv import load_dotenv
import parlant.sdk as p
from parlant.adapters.nlp.gemini_service import GeminiService

# Load environment variables from .env file
load_dotenv()

# --- Utilities for signals/paraphrases ---

def strip_diacritics(text: str) -> str:
    # Remove Vietnamese diacritics while preserving basic ASCII
    nfkd = unicodedata.normalize("NFKD", text)
    return "".join([c for c in nfkd if not unicodedata.combining(c)])


def normalize_punctuation(text: str) -> str:
    # Remove typical question punctuation and extra spaces
    t = re.sub(r"[？?。！!、,]", " ", text)
    t = re.sub(r"\s+", " ", t).strip()
    return t


def generate_signals(item: dict) -> list[str]:
    ja = item.get("question", "").strip()
    vi = item.get("vietnamese_question", "").strip()

    signals: list[str] = []

    # Original
    if ja:
        signals.append(ja)
    if vi:
        signals.append(vi)

    # JA: punctuation-normalized variant
    if ja:
        ja_norm = normalize_punctuation(ja)
        if ja_norm and ja_norm not in signals:
            signals.append(ja_norm)

    # VI: punctuation-normalized, lowercase, accentless
    if vi:
        vi_norm = normalize_punctuation(vi)
        if vi_norm and vi_norm not in signals:
            signals.append(vi_norm)
        vi_lower = vi_norm.lower() if vi_norm else vi.lower()
        if vi_lower and vi_lower not in signals:
            signals.append(vi_lower)
        vi_no_acc = strip_diacritics(vi_lower)
        if vi_no_acc and vi_no_acc not in signals:
            signals.append(vi_no_acc)

    # If custom extra signals provided in JSON
    extra = item.get("signals", [])
    for s in extra:
        if s and s not in signals:
            signals.append(s)

    return signals


# --- Load Q&A data from JSON ---

def load_qa_data(path: str = None) -> list[dict]:
    if path is None:
        # default to file next to this module
        base_dir = os.path.dirname(os.path.abspath(__file__))
        path = os.path.join(base_dir, "qa_data.json")
    with open(path, "r", encoding="utf-8") as f:
        return json.load(f)


async def add_domain_glossary(agent: p.Agent) -> None:
    """
    Dạy cho agent các thuật ngữ chuyên ngành để nó hiểu ngữ cảnh tốt hơn.
    """
    await agent.create_term(
        name="おいくら",
        description="Tên của dịch vụ thẩm định giá và mua bán đồ cũ."
    )
    await agent.create_term(
        name="一括査定依頼",
        description="Một tính năng cho phép người dùng gửi yêu cầu thẩm định giá một món đồ tới nhiều nhà cung cấp cùng lúc."
    )
    await agent.create_term(
        name="リサイクルショップ",
        synonyms=["質屋"],
        description="Cửa hàng đồ cũ hoặc cửa hàng cầm đồ, là đối tác của dịch vụ おいくら."
    )
    await agent.create_term(
        name="マイページ",
        description="Trang cá nhân của người dùng trên hệ thống."
    )


async def setup_qa_agent(agent: p.Agent):
    """
    Thiết lập toàn bộ logic Q&A cho agent theo đúng cách của Parlant.
    """
    print("Setting up Q&A Canned Responses and Guidelines...")

    qa_items = load_qa_data()

    # Thêm 'frontend_content' vào Canned Response để hiển thị trên frontend
    for item in qa_items:
        template = f"{item['answer']}\n\n{item['frontend_content']}" if item.get('frontend_content') else item['answer']
        await agent.create_canned_response(
            template=template,
            signals=generate_signals(item)
        )

    # Thêm Canned Response cho trường hợp không trả lời được (JA)
    await agent.create_canned_response(
        template="申し訳ありませんが、その質問にはお答えできません。他の言葉で質問を言い換えてみてください。",
        signals=["答えられません", "わかりません", "回答できません"]
    )

    # Thêm Canned Response cho trường hợp không trả lời được (VI)
    await agent.create_canned_response(
        template="Xin lỗi, tôi chưa có thông tin để trả lời câu này. Vui lòng thử diễn đạt lại câu hỏi theo cách khác.",
        signals=["khong tra loi duoc", "không trả lời được", "tôi không biết", "khong biet"]
    )

    # Tạo guideline chung cho Q&A
    await agent.create_guideline(
        condition="The user asks a question about the service.",
        action=(
            "Answer the user's question about the service based on the provided canned responses, "
            "including any links or images in the response. If no canned response is relevant, say you don't know."
        )
    )

    # Guideline điều khiển ngôn ngữ trả lời theo ngôn ngữ của người dùng
    await agent.create_guideline(
        condition="The user asks in Japanese or Vietnamese.",
        action=(
            "Detect the user's language from the latest message and reply in that language. "
            "If the user writes in Vietnamese, reply in Vietnamese. If Japanese, reply in Japanese. "
            "Do not translate the user's content unless explicitly requested."
        )
    )

    print("Q&A setup complete.")


def load_custom_nlp_service(container: p.Container) -> p.NLPService:
    # Hãy chắc chắn rằng bạn đã cài đặt: pip install parlant-gemini
    # Điều chỉnh temperature thấp để Q&A nhất quán
    temp_s = os.getenv("GEMINI_TEMPERATURE", "0.2")
    try:
        temperature = float(temp_s)
    except ValueError:
        temperature = 0.2
    try:
        # Prefer passing generation_config if supported by your Parlant/Gemini adapter
        return GeminiService(logger=container[p.Logger], generation_config={"temperature": temperature})
    except TypeError:
        # Fallback to default constructor if generation_config is not supported
        return GeminiService(logger=container[p.Logger])


async def main():
    async with p.Server(
        nlp_service=load_custom_nlp_service,
    ) as server:
        # Cấu hình Agent
        agent = await server.create_agent(
            name="OikuraBot",
            description="日本のリサイクルショップ検索・一括査定サービス「おいくら」に関するユーザーの質問に日本語で回答するエージェントです。",
            composition_mode=p.CompositionMode.STRICT,
        )

        agent_id = agent.id
        print(f"Agent created successfully! Agent ID: {agent_id}")

        # Thêm các thuật ngữ chuyên ngành
        await add_domain_glossary(agent)

        # Thiết lập logic Q&A
        await setup_qa_agent(agent)

        # Thêm các câu chào hỏi/phản hồi nhanh
        await agent.create_canned_response(
            template="承知いたしました。",
            tags=[p.Tag.preamble()],
        )
        await agent.create_canned_response(
            template="はい、どうぞ。",
            tags=[p.Tag.preamble()],
        )


if __name__ == "__main__":
    asyncio.run(main())
