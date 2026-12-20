import streamlit as st
from rules import analyse, to_brief

st.set_page_config(page_title="BriefReady", page_icon="📝")
st.title("BriefReady")
st.caption("Paste a project request. Get a draft brief you can actually work from.")

request_text = st.text_area("Paste the client's request", height=220, key="request_box")

if st.button("Generate brief"):
    if not request_text.strip():
        st.warning("Paste a request first.")
    else:
        result = analyse(request_text)
        st.session_state["draft_box"] = to_brief(result)
        st.session_state["shown_source"] = result["source"]

if st.session_state.get("draft_box"):
    st.subheader("Your draft")
    st.text_area("Edit it here, then select all and copy", height=420, key="draft_box")
    st.caption("Generating again replaces your edits. Refreshing the page loses them.")
    with st.expander("The request, unchanged"):
        st.write(st.session_state.get("shown_source", ""))
