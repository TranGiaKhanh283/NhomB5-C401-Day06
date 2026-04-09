# filepath: /home/tungnguyen/Programming/NhomB5-C401-Day06/src/server.py
"""
Flask web server — wraps the LangGraph Pipeline as a chat API.
Run with:  python3 src/server.py
Then open: http://localhost:5052
"""
import sys
import os
import json

sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from flask import Flask, request, jsonify, render_template, Response, stream_with_context
import config
from src.Pipeline import graph

app = Flask(__name__, template_folder="templates")


@app.route("/")
def index():
    return render_template("index.html")


@app.route("/chat", methods=["POST"])
def chat():
    data = request.get_json(force=True)
    user_message = data.get("message", "").strip()
    if not user_message:
        return jsonify({"error": "Empty message"}), 400

    def generate():
        initial_state = {"question": user_message, "debug_mode": False}
        try:
            for output in graph.stream(initial_state):
                for node_name, state_update in output.items():
                    # Stream the answer as soon as an agent node produces it
                    if node_name in ["car_advice_agent", "booking_agent", "review_agent",
                                     "fallback_clarify", "safe_car_response",
                                     "safe_booking_response", "manual_review_queue",
                                     "safety_reject_node"]:
                        answer = state_update.get("answer", "")
                        if answer:
                            yield f"data: {json.dumps({'answer': answer, 'node': node_name})}\n\n"
        except Exception as e:
            yield f"data: {json.dumps({'error': str(e)[:200]})}\n\n"
        yield "data: [DONE]\n\n"

    return Response(
        stream_with_context(generate()),
        mimetype="text/event-stream",
        headers={
            "Cache-Control": "no-cache",
            "X-Accel-Buffering": "no",
        },
    )


@app.route("/health")
def health():
    return jsonify({"status": "ok", "provider": config.DEFAULT_PROVIDER})


if __name__ == "__main__":
    print(f"🚀 VinFast Chat Server — http://localhost:5052")
    print(f"   Provider : {config.DEFAULT_PROVIDER}")
    app.run(host="0.0.0.0", port=5052, debug=False, threaded=True)
