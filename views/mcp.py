"""MCP tools: list the server's tools, try one live, and connect the server to
Claude Desktop, Claude Code, VS Code, Cursor or any MCP client."""

import json

import pandas as pd
import streamlit as st

from infodost import APP_VERSION, REPO_URL, mcp_bridge, ui

t = ui.t
ui.hero("mcp_title", "mcp_text")

tools = mcp_bridge.list_tools()
extras = mcp_bridge.extras()

st.markdown(f"### {t('tools')} ({len(tools)})")
st.dataframe(pd.DataFrame([{"Tool": x.name, "What it does": x.description, "Inputs": ", ".join(x.params)}
                           for x in tools]), hide_index=True, width="stretch")
with st.expander(t("resources_prompts")):
    for r in extras["resources"]:
        st.markdown(f"- Resource `{r['uri']}`: {r['description']}")
    for p in extras["prompts"]:
        st.markdown(f"- Prompt `{p['name']}({', '.join(p['args'])})`: {p['description']}")

# ------------------------------------------------------------------ try one
st.markdown(f"### {t('try_tool')}")
names = [x.name for x in tools]
st.session_state.setdefault("mcp_tool", "get_summary")
name = st.selectbox(t("tool"), names, key="mcp_tool")
info = next(x for x in tools if x.name == name)
st.caption(info.description)
props = info.schema.get("properties", {})
required = set(info.schema.get("required", []))
EXAMPLE = {"query": "Konark Sun Temple", "title": "Konark Sun Temple", "section": "History"}

with st.form(f"tool_form_{name}"):
    args: dict = {}
    cols = st.columns(2)
    for i, (pname, spec) in enumerate(props.items()):
        col = cols[i % 2]
        kind = spec.get("type") or next((a.get("type") for a in spec.get("anyOf", []) if a.get("type") != "null"),
                                        "string")
        label = pname + (" *" if pname in required else "")
        default = spec.get("default")
        if "enum" in spec:
            args[pname] = col.selectbox(label, spec["enum"], index=spec["enum"].index(default) if default else 0)
        elif pname in ("lang", "from_lang", "to_lang"):
            codes = list(ui.lang_labels())
            start = default if default in codes else ui.wiki_lang()
            args[pname] = col.selectbox(label, codes, index=codes.index(start), format_func=ui.lang_labels().get,
                                        key=f"arg_{name}_{pname}")
        elif kind == "integer":
            lo = next((v for k, v in spec.items() if k == "minimum"), None)
            hi = next((v for k, v in spec.items() if k == "maximum"), None)
            if lo is None:
                lo = next((a.get("minimum") for a in spec.get("anyOf", []) if "minimum" in a), 0)
            if hi is None:
                hi = next((a.get("maximum") for a in spec.get("anyOf", []) if "maximum" in a), 100000)
            value = col.number_input(label, min_value=int(lo), max_value=int(hi),
                                     value=int(default) if default is not None else None, step=1,
                                     placeholder="today" if pname in ("month", "day") else None)
            args[pname] = int(value) if value is not None else None
        elif kind == "boolean":
            args[pname] = col.checkbox(label, value=bool(default))
        else:
            args[pname] = col.text_input(label, value=EXAMPLE.get(pname, default or ""))
    run = st.form_submit_button(t("run_tool"), type="primary", icon=":material/play_arrow:")

if run and ui.use("wiki"):
    clean = {k: v for k, v in args.items() if v not in (None, "")}
    with st.spinner("MCP tools/call …"):
        call = mcp_bridge.call(name, clean)
    st.code(json.dumps({"method": "tools/call", "params": {"name": name, "arguments": clean}},
                       ensure_ascii=False, indent=2), language="json")
    if call.ok:
        st.success(f"{call.ms} ms")
        st.json(call.data, expanded=2)
    else:
        st.error(call.error)

# ------------------------------------------------------------------ connect
st.markdown(f"### {t('connect')}")
st.markdown(
    f"1. Get the code: `git clone {REPO_URL}.git` and open the folder.\n"
    "2. Make a virtual environment and install: `python -m venv .venv`, then "
    "`.venv\\Scripts\\activate` (Windows) or `source .venv/bin/activate` (macOS / Linux), then "
    "`pip install -r requirements.txt`.\n"
    r"3. Add the server to your app as shown below. Replace `C:\path\to\InfoDost` with your folder."
)
win_py = r"C:\path\to\InfoDost\.venv\Scripts\python.exe"
win_srv = r"C:\path\to\InfoDost\mcp_server.py"
c_desktop, c_code, c_vscode, c_cursor, c_http = st.tabs(["Claude Desktop", "Claude Code", "VS Code", "Cursor",
                                                         "HTTP + Inspector"])
with c_desktop:
    st.caption("Settings > Developer > Edit Config opens claude_desktop_config.json. Add this, save, restart Claude.")
    st.code(json.dumps({"mcpServers": {"infodost": {"command": win_py,
                                                    "args": [win_srv]}}}, indent=2),
            language="json")
with c_code:
    st.code("claude mcp add infodost -- C:\\path\\to\\InfoDost\\.venv\\Scripts\\python.exe "
            "C:\\path\\to\\InfoDost\\mcp_server.py", language="bash")
with c_vscode:
    st.caption("This repo already has .vscode/mcp.json. Open the folder in VS Code, open Copilot Chat in Agent mode "
               "and start the 'infodost' server from the tools list.")
    st.code(json.dumps({"servers": {"infodost": {"type": "stdio",
                                                 "command": "${workspaceFolder}/.venv/Scripts/python.exe",
                                                 "args": ["${workspaceFolder}/mcp_server.py"]}}}, indent=2),
            language="json")
with c_cursor:
    st.caption("Cursor Settings > MCP > Add new MCP server, or edit ~/.cursor/mcp.json:")
    st.code(json.dumps({"mcpServers": {"infodost": {"command": win_py,
                                                    "args": [win_srv]}}}, indent=2),
            language="json")
with c_http:
    st.caption("Run the server over Streamable HTTP and test it with the official MCP Inspector:")
    st.code("python mcp_server.py --http --port 8000\n# server: http://127.0.0.1:8000/mcp\n\n"
            "npx @modelcontextprotocol/inspector\n# Transport: Streamable HTTP, URL: http://127.0.0.1:8000/mcp",
            language="bash")
st.caption(f"InfoDost MCP server v{APP_VERSION} · official MCP Python SDK · stdio and Streamable HTTP")
