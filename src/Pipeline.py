# filepath: /home/tungnguyen/Programming/NhomB5-C401-Day06/src/Pipeline.py
import sys
import os
import json
import datetime
from typing_extensions import TypedDict, Literal
from langgraph.graph import StateGraph, START, END

# Add the root directory to sys.path to import ModelWrapper and config
sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from src.ModelWrapper import ModelWrapper
import config

# Initialize ModelWrapper based on config
provider = config.DEFAULT_PROVIDER
model_name = getattr(config, f"{provider.upper()}_MODEL")
model = ModelWrapper(provider=provider, model_name=model_name)

# Unsafe keyword list for safety check (Fix 4)
UNSAFE_KEYWORDS = ["hack", "phá hoại", "bom", "chất nổ", "vũ khí", "giết"]

# Log directory (Fix 2)
LOG_DIR = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "logs")
os.makedirs(LOG_DIR, exist_ok=True)


class State(TypedDict, total=False):
    question: str
    preprocessed_question: str
    safety_ok: bool
    intent_detected: Literal[
        "Buying new car",
        "Car maintenance",
        "Review from user",
        "Unsure",
    ]
    confidence: float
    answer: str
    needs_more_info: bool
    feedback: str
    log_status: str
    update_status: str
    debug_mode: bool


# ---------------------------------------------------------------------------
# Preprocessing + Safety (Fix 4)
# ---------------------------------------------------------------------------

def preprocess_question(state: State):
    text = state["question"].strip()
    safety_ok = not any(kw in text.lower() for kw in UNSAFE_KEYWORDS)
    return {
        "preprocessed_question": text,
        "safety_ok": safety_ok,
    }


def route_safety(state: State):
    return "safe" if state.get("safety_ok", True) else "unsafe"


def safety_reject_node(state: State):
    return {"answer": "Xin lỗi, tôi không thể hỗ trợ yêu cầu này."}


# ---------------------------------------------------------------------------
# Intent detection
# ---------------------------------------------------------------------------

def detect_intent(state: State):
    question = state["preprocessed_question"]
    prompt = f"""Phân loại ý định của người dùng vào một trong các loại sau:
1. "Buying new car": Người dùng muốn mua xe mới, hỏi về thông tin xe, giá cả, hoặc đặt lịch lái thử.
2. "Car maintenance": Người dùng muốn bảo dưỡng, sửa chữa xe hoặc đặt lịch hẹn dịch vụ.
3. "Review from user": Người dùng đưa ra đánh giá, nhận xét hoặc phản hồi về dịch vụ/sản phẩm.
4. "Unsure": Các trường hợp khác hoặc không rõ ràng.

Chỉ trả ra tên của loại ý định (một trong 4 chuỗi trên).

Câu hỏi: {question}"""

    response = model.generate_response([{"role": "user", "content": prompt}])
    intent = response.strip().strip('"')

    valid_intents = ["Buying new car", "Car maintenance", "Review from user", "Unsure"]
    if intent not in valid_intents:
        for v in valid_intents:
            if v.lower() in intent.lower():
                intent = v
                break
        else:
            intent = "Unsure"

    return {"intent_detected": intent}


def route_intent(state: State):
    return state["intent_detected"]


# ---------------------------------------------------------------------------
# Streaming helper
# ---------------------------------------------------------------------------

def stream_and_collect(messages, debug=False):
    """Helper to stream LLM response and collect full text + usage."""
    full_content = ""
    usage = None

    display_debug = debug or getattr(config, "DEBUG_MODE", False)

    print("Assistant: ", end="", flush=True) if not display_debug else None

    try:
        response_stream = model.generate_response(messages, stream=True)
    except Exception as e:
        err_str = str(e)
        if "429" in err_str or "RateLimit" in type(e).__name__:
            msg = "⚠️ Model đang bị giới hạn tốc độ (rate limit). Vui lòng thử lại sau vài giây hoặc đổi model khác."
        else:
            msg = f"⚠️ Lỗi khi gọi model: {err_str[:120]}"
        if not display_debug:
            print(msg)
        return msg, None

    if provider in ["openai", "openrouter"]:
        for chunk in response_stream:
            if chunk.choices and chunk.choices[0].delta.content:
                content = chunk.choices[0].delta.content
                full_content += content
                if not display_debug:
                    print(content, end="", flush=True)
            if hasattr(chunk, "usage") and chunk.usage:
                usage = chunk.usage

    elif provider == "gemini":
        for chunk in response_stream:
            if chunk.text:
                full_content += chunk.text
                if not display_debug:
                    print(chunk.text, end="", flush=True)

    if not display_debug:
        print()

    return full_content, usage


# ---------------------------------------------------------------------------
# Helper: parse JSON confidence from LLM (Fix 5)
# ---------------------------------------------------------------------------

def _parse_answer_confidence(raw: str):
    """
    Try to parse {answer, confidence} JSON from the LLM.
    Falls back to (raw, 1.0) if JSON is not present.
    """
    try:
        # Strip markdown code fences if present
        text = raw.strip().lstrip("```json").lstrip("```").rstrip("```").strip()
        data = json.loads(text)
        answer = data.get("answer", raw)
        confidence = float(data.get("confidence", 1.0))
        return answer, confidence
    except Exception:
        return raw, 1.0


# ---------------------------------------------------------------------------
# Agent nodes (Fix 1, 5, 6)
# ---------------------------------------------------------------------------

_BREVITY = "Trả lời ngắn gọn, thẳng vào vấn đề, không dài dòng."
_JSON_FORMAT = 'Trả về JSON duy nhất: {"answer": "...", "confidence": <0.0-1.0>}'


def car_advice_agent(state: State):
    question = state["preprocessed_question"]
    prompt = (
        f"Bạn là chuyên gia tư vấn xe VinFast. {_BREVITY}\n"
        f"Câu hỏi: {question}\n{_JSON_FORMAT}"
    )
    is_debug = state.get("debug_mode", False)
    raw, _ = stream_and_collect([{"role": "user", "content": prompt}], debug=is_debug)
    answer, confidence = _parse_answer_confidence(raw)
    return {"answer": answer, "confidence": confidence}


def booking_agent(state: State):
    question = state["preprocessed_question"]
    prompt = (
        f"Bạn là hỗ trợ viên đặt lịch bảo dưỡng VinFast. {_BREVITY}\n"
        f"Yêu cầu: {question}\n{_JSON_FORMAT}"
    )
    is_debug = state.get("debug_mode", False)
    raw, _ = stream_and_collect([{"role": "user", "content": prompt}], debug=is_debug)
    answer, confidence = _parse_answer_confidence(raw)
    return {"answer": answer, "confidence": confidence}


def review_agent(state: State):
    # Fix 1: respond AS a CSKH agent to the customer, not as an analyst
    question = state["preprocessed_question"]
    prompt = (
        f'Bạn là nhân viên CSKH của VinFast. Khách hàng vừa gửi đánh giá: "{question}"\n'
        f"Hãy phản hồi ngắn gọn, lịch sự, đúng vai trò CSKH: ghi nhận, cảm ơn hoặc xin lỗi phù hợp, "
        f"đề xuất bước tiếp theo nếu cần. {_BREVITY}\n{_JSON_FORMAT}"
    )
    is_debug = state.get("debug_mode", False)
    raw, _ = stream_and_collect([{"role": "user", "content": prompt}], debug=is_debug)
    answer, confidence = _parse_answer_confidence(raw)
    return {"answer": answer, "confidence": confidence}


def fallback_clarify(state: State):
    question = state["preprocessed_question"]
    prompt = (
        f"Bạn là chatbot chuyên về VinFast. Câu hỏi '{question}' không thuộc phạm vi hỗ trợ. "
        f"Lịch sự từ chối và hỏi lại: khách hàng muốn mua xe, bảo dưỡng hay review VinFast không? "
        f"{_BREVITY}\n{_JSON_FORMAT}"
    )
    is_debug = state.get("debug_mode", False)
    raw, _ = stream_and_collect([{"role": "user", "content": prompt}], debug=is_debug)
    answer, _ = _parse_answer_confidence(raw)
    return {"answer": answer, "needs_more_info": True}


# ---------------------------------------------------------------------------
# Confidence routing (Fix 5)
# ---------------------------------------------------------------------------

def check_car_confidence(state: State):
    return "yes" if state.get("confidence", 0) >= 0.8 else "no"


def check_booking_confidence(state: State):
    return "yes" if state.get("confidence", 0) >= 0.8 else "no"


def check_review_confidence(state: State):
    return "yes" if state.get("confidence", 0) >= 0.8 else "no"


def check_more_info(state: State):
    return "yes" if state.get("needs_more_info") else "no"


# ---------------------------------------------------------------------------
# Safe fallback nodes
# ---------------------------------------------------------------------------

def safe_car_response(state: State):
    return {"answer": "Tôi chưa đủ tự tin để tư vấn trường hợp này. Vui lòng liên hệ tư vấn viên VinFast để được hỗ trợ trực tiếp."}


def safe_booking_response(state: State):
    return {"answer": "Tôi chưa đủ tự tin để xử lý yêu cầu đặt lịch này. Vui lòng gọi hotline VinFast để đặt lịch trực tiếp."}


def manual_review_queue(state: State):
    return {"answer": "Đánh giá của bạn đã được ghi nhận và sẽ được nhân viên CSKH xem xét sớm nhất."}


def ask_more_info(state: State):
    return {"answer": "Bạn có thể cung cấp thêm thông tin để tôi hỗ trợ tốt hơn không?"}


# ---------------------------------------------------------------------------
# Feedback / Log / Update nodes (Fix 2)
# ---------------------------------------------------------------------------

def feedback_node(state: State):
    intent = state.get("intent_detected", "Unknown")
    answer_preview = (state.get("answer") or "")[:80]
    print(f"\n✅ [Feedback] Intent: {intent} | Answer preview: {answer_preview}...")
    return {"feedback": "collected"}


def log_node(state: State):
    entry = {
        "timestamp": datetime.datetime.now().isoformat(),
        "intent": state.get("intent_detected"),
        "question": state.get("preprocessed_question"),
        "answer_preview": (state.get("answer") or "")[:120],
        "confidence": state.get("confidence"),
    }
    log_path = os.path.join(LOG_DIR, "conversations.jsonl")
    with open(log_path, "a", encoding="utf-8") as f:
        f.write(json.dumps(entry, ensure_ascii=False) + "\n")
    print(f"\n📋 [LOG] Saved to logs/conversations.jsonl")
    return {"log_status": "logged"}


def update_node(state: State):
    print(f"\n🔄 [UPDATE] Session complete. Review logs/conversations.jsonl to update prompts/rules.")
    return {"update_status": "done"}


# ---------------------------------------------------------------------------
# Build graph
# ---------------------------------------------------------------------------

workflow = StateGraph(State)

workflow.add_node("preprocess_question", preprocess_question)
workflow.add_node("safety_reject_node", safety_reject_node)
workflow.add_node("detect_intent", detect_intent)
workflow.add_node("car_advice_agent", car_advice_agent)
workflow.add_node("booking_agent", booking_agent)
workflow.add_node("review_agent", review_agent)
workflow.add_node("fallback_clarify", fallback_clarify)

workflow.add_node("safe_car_response", safe_car_response)
workflow.add_node("safe_booking_response", safe_booking_response)
workflow.add_node("manual_review_queue", manual_review_queue)

workflow.add_node("feedback_node", feedback_node)
workflow.add_node("log_node", log_node)
workflow.add_node("update_node", update_node)

workflow.add_edge(START, "preprocess_question")

# Fix 4: route on safety before intent detection
workflow.add_conditional_edges(
    "preprocess_question",
    route_safety,
    {
        "safe": "detect_intent",
        "unsafe": "safety_reject_node",
    },
)

workflow.add_conditional_edges(
    "detect_intent",
    route_intent,
    {
        "Buying new car": "car_advice_agent",
        "Car maintenance": "booking_agent",
        "Review from user": "review_agent",
        "Unsure": "fallback_clarify",
    },
)

workflow.add_conditional_edges(
    "car_advice_agent",
    check_car_confidence,
    {
        "yes": "feedback_node",
        "no": "safe_car_response",
    },
)

workflow.add_conditional_edges(
    "booking_agent",
    check_booking_confidence,
    {
        "yes": "feedback_node",
        "no": "safe_booking_response",
    },
)

workflow.add_conditional_edges(
    "review_agent",
    check_review_confidence,
    {
        "yes": "feedback_node",
        "no": "manual_review_queue",
    },
)

# Always route fallback_clarify to feedback (never loop back to detect_intent)
workflow.add_edge("fallback_clarify", "feedback_node")

workflow.add_edge("safety_reject_node", "feedback_node")
workflow.add_edge("safe_car_response", "feedback_node")
workflow.add_edge("safe_booking_response", "feedback_node")
workflow.add_edge("manual_review_queue", "feedback_node")
workflow.add_edge("feedback_node", "log_node")
workflow.add_edge("log_node", "update_node")
workflow.add_edge("update_node", END)

graph = workflow.compile()


# ---------------------------------------------------------------------------
# Interactive runner
# ---------------------------------------------------------------------------

def run_interactive(debug=False):
    print(f"--- Welcome to VinFast AI Assistant ({'DEBUG' if debug else 'NORMAL'} mode) ---")
    print("Type 'exit' to quit.")

    while True:
        try:
            user_input = input("\nUser: ")
        except EOFError:
            break

        if user_input.lower() in ["exit", "quit"]:
            break

        initial_state = {"question": user_input, "debug_mode": debug}

        if not debug:
            graph.invoke(initial_state)
        else:
            print("\n[DEBUG] Starting workflow...")
            for output in graph.stream(initial_state):
                for node_name, state_update in output.items():
                    print(f"\n[DEBUG] Node: {node_name}")
                    if node_name in ["car_advice_agent", "booking_agent", "review_agent", "fallback_clarify"]:
                        print(f"[DEBUG] Assistant Response: {state_update.get('answer')}")
                    else:
                        print(f"[DEBUG] State Update: {state_update}")
            print("\n[DEBUG] Workflow finished.")


if __name__ == "__main__":
    import argparse
    parser = argparse.ArgumentParser()
    parser.add_argument("--debug", action="store_true", help="Enable debug mode")
    args = parser.parse_args()

    is_debug = args.debug or getattr(config, "DEBUG_MODE", False)
    run_interactive(debug=is_debug)