from __future__ import annotations

import os
from typing import Any

import httpx
import streamlit as st


API_BASE_URL = os.getenv("STREAMLIT_API_BASE_URL", "http://localhost:8000").rstrip("/")


def initialize_state() -> None:
    st.session_state.setdefault("conversation_id", None)
    st.session_state.setdefault("messages", [])
    st.session_state.setdefault("conversation_status", "NEW")
    st.session_state.setdefault("last_payload", None)


def reset_chat() -> None:
    st.session_state["conversation_id"] = None
    st.session_state["messages"] = []
    st.session_state["conversation_status"] = "NEW"
    st.session_state["last_payload"] = None


def assistant_text_from_payload(payload: dict[str, Any]) -> str:
    if payload.get("next_question"):
        return payload["next_question"]
    if payload.get("explanation"):
        return payload["explanation"]
    return "I need a bit more information to guide you safely."


def send_message(message: str) -> dict[str, Any]:
    with httpx.Client(timeout=30.0) as client:
        if st.session_state["conversation_id"] is None:
            response = client.post(
                f"{API_BASE_URL}/conversation/start",
                json={"initial_message": message},
            )
        else:
            response = client.post(
                f"{API_BASE_URL}/conversation/{st.session_state['conversation_id']}/message",
                json={"message": message},
            )
    response.raise_for_status()
    payload = response.json()
    st.session_state["conversation_id"] = payload["conversation_id"]
    st.session_state["conversation_status"] = payload["status"]
    st.session_state["last_payload"] = payload
    return payload


def render_sidebar() -> None:
    st.sidebar.title("Patient Intake & Triage Copilot")
    st.sidebar.caption("Simple chat interface for the FastAPI triage service.")
    st.sidebar.write(f"API: `{API_BASE_URL}`")
    st.sidebar.write(f"Conversation: `{st.session_state['conversation_id'] or 'not started'}`")
    st.sidebar.write(f"Status: `{st.session_state['conversation_status']}`")
    if st.sidebar.button("New chat", use_container_width=True):
        reset_chat()
        st.rerun()

    payload = st.session_state.get("last_payload")
    if payload:
        st.sidebar.divider()
        st.sidebar.subheader("Current Triage")
        st.sidebar.write(f"Disposition: `{payload.get('disposition') or 'pending'}`")
        st.sidebar.write(f"Emergency detected: `{payload.get('emergency_detected')}`")
        protocol = payload.get("selected_protocol") or "not selected yet"
        st.sidebar.write(f"Protocol: `{protocol}`")
        citations = payload.get("citations") or []
        if citations:
            st.sidebar.write("Rules cited:")
            for citation in citations:
                st.sidebar.code(citation)
        missing = payload.get("missing_facts") or []
        if missing:
            st.sidebar.write("Still needed:")
            st.sidebar.write(", ".join(missing))


def render_messages() -> None:
    for message in st.session_state["messages"]:
        with st.chat_message(message["role"]):
            st.markdown(message["content"])


def main() -> None:
    st.set_page_config(page_title="Patient Triage Copilot", page_icon="🩺", layout="wide")
    initialize_state()

    st.title("Patient Intake & Triage Copilot")
    st.caption("Describe symptoms in everyday language. The assistant will ask only for the details it still needs.")
    st.info(
        "This tool provides care-navigation guidance only. It does not diagnose conditions or provide medication advice."
    )

    render_sidebar()
    render_messages()

    prompt = st.chat_input("Type the patient message here...")
    if not prompt:
        return

    st.session_state["messages"].append({"role": "user", "content": prompt})
    with st.chat_message("user"):
        st.markdown(prompt)

    try:
        with st.spinner("Thinking..."):
            payload = send_message(prompt)
        reply = assistant_text_from_payload(payload)
    except httpx.HTTPError as exc:
        reply = (
            "I couldn't reach the triage API. Make sure the FastAPI service is running and "
            f"`STREAMLIT_API_BASE_URL` is set correctly.\n\nError: `{exc}`"
        )

    st.session_state["messages"].append({"role": "assistant", "content": reply})
    with st.chat_message("assistant"):
        st.markdown(reply)

    payload = st.session_state.get("last_payload")
    if payload:
        with st.expander("Why this recommendation?", expanded=payload.get("status") == "COMPLETED"):
            st.write(f"Disposition: `{payload.get('disposition') or 'pending'}`")
            st.write(f"Confidence: `{payload.get('confidence', 0.0)}`")
            if payload.get("selected_protocol"):
                st.write(f"Protocol: `{payload['selected_protocol']}`")
            if payload.get("citations"):
                st.write("Citations: " + ", ".join(payload["citations"]))
            if payload.get("safety_netting"):
                st.write("Safety-netting:")
                for item in payload["safety_netting"]:
                    st.write(f"- {item}")


if __name__ == "__main__":
    main()
