"""Agent chat: the InfoDost agent answers from Wikipedia through MCP tools."""

import html
import json

import streamlit as st

from infodost import agent, branding, components, config, llm, ui
from infodost import languages as L

t = ui.t
EXAMPLES = {
    "en": ["Who built the Qutub Minar?", "What happened on 26 January?", "History of Hyderabad",
           "Compare Ganga and Yamuna", "Tell me about Chandrayaan-3 in Hindi", "Surprise me"],
    "hi": ["कुतुब मीनार किसने बनवाई?", "आज के दिन इतिहास में", "ताजमहल क्या है?", "Compare Ganga and Yamuna",
           "Tell me about Konark Sun Temple in Tamil", "कुछ भी"],
}

ui.hero("agent_title", "agent_text")
lang = ui.wiki_lang()
chat: list[dict] = st.session_state.setdefault("chat", [])

c1, c2 = st.columns([2, 1], vertical_alignment="bottom")
with c1:
    answer_lang = ui.lang_select(t("answer_in"), "answer_lang", default=lang)
with c2:
    if st.button(t("clear_chat"), icon=":material/delete_sweep:", width="stretch", disabled=not chat):
        chat.clear()
        st.session_state.pop("last_topic", None)
        st.rerun()

if not chat:
    with st.chat_message("assistant", avatar=str(branding.LOGO_PNG)):
        st.markdown(t("welcome"))
    st.caption(t("try"))
    pick = st.pills(t("try"), EXAMPLES[ui.lang()], key="agent_examples", label_visibility="collapsed")
    if pick:
        st.session_state["pending_q"] = pick
        st.session_state.pop("agent_examples", None)
        st.rerun()


def show_trace(msg: dict) -> None:
    with st.expander(t("how_answered"), icon=":material/account_tree:"):
        st.caption(t("planned_by", by=llm.PROVIDER_LABELS.get(msg["plan_by"], msg["plan_by"])) + "  ·  "
                   + t("answered_by", by=llm.PROVIDER_LABELS.get(msg["answer_by"], msg["answer_by"])))
        for c in msg["calls"]:
            mark = "<span class='id-ok'>ok</span>" if c["ok"] else "<span class='id-bad'>failed</span>"
            args = html.escape(json.dumps(c["args"], ensure_ascii=False))
            st.markdown(f"<div class='id-tool'>{mark} &nbsp;<b>{html.escape(c['tool'])}</b>({args}) "
                        f"· {c['ms']} ms</div>", unsafe_allow_html=True)
            if c.get("error"):
                st.caption(c["error"])
        for n in msg.get("notes", []):
            st.caption(n)


for i, msg in enumerate(chat):
    avatar = str(branding.LOGO_PNG) if msg["role"] == "assistant" else None
    with st.chat_message(msg["role"], avatar=avatar):
        if msg["role"] == "assistant":
            ui.show_text(msg["content"], msg.get("lang", "en"), markdown=True)
            c1, c2 = st.columns([1, 3])
            with c1:
                ui.read_aloud(msg["content"], msg.get("lang", "en"), key=f"tts_chat_{i}")
            show_trace(msg)
        else:
            st.markdown(ui.md_safe(msg["content"]))

st.caption(t("speak"))
spoken = components.live_speech(L.get(answer_lang).speech, {
    "start": t("speak_start"), "stop": t("stop"), "listening": t("listening"),
    "unsupported": t("speak_unsupported"), "error": t("speak_error")}, key="agent_speech")

typed = st.chat_input(t("chat_ph"), max_chars=config.MAX_QUESTION_CHARS)
question = typed or spoken or st.session_state.pop("pending_q", None)

if question:
    question = question.strip()[: config.MAX_QUESTION_CHARS]
    chat.append({"role": "user", "content": question})
    with st.chat_message("user"):
        st.markdown(ui.md_safe(question))
    with st.chat_message("assistant", avatar=str(branding.LOGO_PNG)):
        if ui.use("ai"):
            history = [(m["role"], m["content"]) for m in chat[:-1]][-6:]
            with st.status(t("thinking"), expanded=False) as status:
                def on_step(kind, payload):
                    if kind == "plan":
                        names = ", ".join(name for name, _ in payload.calls) or "-"
                        status.update(label=f"MCP: {names}")

                reply = agent.run(question, lang, answer_lang, history, st.session_state.get("last_topic"),
                                  ui.allow_cloud_text, on_step)
                status.update(label=t("how_answered"), state="complete")
            st.session_state["last_topic"] = reply.topic
            ans_lang = L.valid(answer_lang)
            if reply.answer_by == "rules":
                # Rule answers are in the language of the article that was read.
                ans_lang = next((c.data.get("lang") for c in reply.calls if c.ok and c.data and c.data.get("lang")),
                                lang)
            msg = {"role": "assistant", "content": reply.text, "lang": ans_lang, "plan_by": reply.plan_by,
                   "answer_by": reply.answer_by, "calls": [c.as_dict() for c in reply.calls], "notes": reply.notes}
            chat.append(msg)
            st.rerun()
        else:
            chat.pop()
