"""Streamlit presentation layer. Model and catalogue logic live in advisor.py."""
import streamlit as st

from advisor import create_client, friendly_error, stream_reply

st.set_page_config(page_title="BrightPath Course Advisor", page_icon="🎓")
st.title("🎓 BrightPath Course Advisor")
st.caption("Find a course that fits your learning goals. Recommendations come only from the BrightPath catalogue.")

@st.cache_resource
def get_cached_client():
    # Reusing the client avoids rebuilding the connection setup on each rerun.
    return create_client()

if "history" not in st.session_state:
    st.session_state.history = []
if "last_tokens" not in st.session_state:
    st.session_state.last_tokens = 0

with st.sidebar:
    st.subheader("Advisor settings")
    temperature = st.slider("Creativity", min_value=0.0, max_value=1.5, value=0.2, step=0.1)
    st.caption("A lower setting keeps course advice more consistent.")
    if st.button("New conversation", use_container_width=True):
        st.session_state.history = []
        st.session_state.last_tokens = 0
        st.rerun()
    st.metric("Tokens used by last answer", st.session_state.last_tokens)

for message in st.session_state.history:
    with st.chat_message(message["role"]):
        st.write(message["content"])

if question := st.chat_input("Tell me about your background and course goal..."):
    st.session_state.history.append({"role": "user", "content": question})
    with st.chat_message("user"):
        st.write(question)

    with st.chat_message("assistant"):
        usage = {}
        try:
            client = get_cached_client()
            answer = st.write_stream(
                stream_reply(client, st.session_state.history, temperature, usage)
            )
            st.session_state.history.append({"role": "assistant", "content": answer})
            st.session_state.last_tokens = usage.get("total_tokens", 0)
            st.caption(f"Tokens used for this answer: {st.session_state.last_tokens}")
        except Exception as exc:
            # Keep the raw exception out of the UI because provider errors can contain details.
            friendly = friendly_error(exc)
            st.error(friendly)
            st.session_state.history.append({"role": "assistant", "content": friendly})
