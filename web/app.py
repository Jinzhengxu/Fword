"""Streamlit web UI for Fword."""

import tempfile
from pathlib import Path

import streamlit as st

st.set_page_config(page_title="Fword — Word to LaTeX", page_icon="📄", layout="wide")

st.title("Fword")
st.markdown("**AI-powered Word to LaTeX converter** — because Word should die.")

# Sidebar settings
with st.sidebar:
    st.header("Settings")
    api_key = st.text_input("Anthropic API Key", type="password", help="Or set ANTHROPIC_API_KEY env var")
    model = st.selectbox("AI Model", [
        "claude-sonnet-4-20250514",
        "claude-haiku-4-5-20251001",
        "claude-opus-4-6",
    ])
    raw_mode = st.checkbox("Pandoc only (no AI)", value=False)
    keep_intermediate = st.checkbox("Show intermediate output", value=False)

# Main area
uploaded_file = st.file_uploader("Upload a Word document", type=["docx"])

if uploaded_file is not None:
    st.info(f"Uploaded: **{uploaded_file.name}** ({uploaded_file.size / 1024:.1f} KB)")

    if st.button("Convert to LaTeX", type="primary"):
        with tempfile.TemporaryDirectory() as tmpdir:
            # Save uploaded file
            input_path = Path(tmpdir) / uploaded_file.name
            input_path.write_bytes(uploaded_file.getvalue())
            output_path = input_path.with_suffix(".tex")

            from fword.config import ConvertConfig
            from fword.converter import convert, convert_raw

            config = ConvertConfig(
                ai_model=model,
                ai_api_key=api_key or None,
                keep_intermediate=keep_intermediate,
            )

            with st.spinner("Converting..."):
                try:
                    if raw_mode:
                        result = convert_raw(input_path, output_path, config)
                    else:
                        result = convert(input_path, output_path, config)

                    st.success("Conversion complete!")

                    # Show result
                    col1, col2 = st.columns(2)
                    with col1:
                        st.subheader("LaTeX Output")
                        st.code(result, language="latex")
                    with col2:
                        st.subheader("Download")
                        st.download_button(
                            label="Download .tex file",
                            data=result,
                            file_name=uploaded_file.name.replace(".docx", ".tex"),
                            mime="text/x-tex",
                        )

                    # Show intermediate if requested
                    if keep_intermediate:
                        raw_path = input_path.with_suffix(".raw.tex")
                        if raw_path.exists():
                            with st.expander("Pandoc raw output (before AI)"):
                                st.code(raw_path.read_text(), language="latex")

                except Exception as e:
                    st.error(f"Conversion failed: {e}")
