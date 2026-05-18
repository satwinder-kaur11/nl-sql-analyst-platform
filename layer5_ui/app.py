# layer5_ui/app.py
import streamlit as st
import sys
sys.path.insert(0, ".")  # Ensure project root is in path

from layer4_execution.healer import run_with_healing
from layer5_ui.components.charts import render_chart

st.set_page_config(
    page_title="NL-to-SQL Analyst",
    page_icon="🔍",
    layout="wide",
)
st.title("🔍 Natural Language Data Analyst")
st.caption("Ask any business question — I'll write the SQL and visualize the answer.")

# Session state: persist full chat history across reruns
if "messages" not in st.session_state:
    st.session_state.messages = []

# Render all prior messages
for msg in st.session_state.messages:
    with st.chat_message(msg["role"]):
        if msg["role"] == "assistant":
            if msg.get("chart"):
                st.plotly_chart(msg["chart"], use_container_width=True)
            if msg.get("df") is not None:
                st.dataframe(msg["df"], use_container_width=True)
            with st.expander("Show Technical Details"):
                st.code(msg.get("sql", ""), language="sql")
                st.json(msg.get("metrics", {}))
        else:
            st.markdown(msg["content"])

# Chat input
if prompt := st.chat_input("e.g. 'How many active users do we have by plan?'"):
    # Show user message immediately
    st.session_state.messages.append({"role": "user", "content": prompt})
    with st.chat_message("user"):
        st.markdown(prompt)

    # Generate response
    with st.chat_message("assistant"):
        with st.spinner("Thinking..."):
            try:
                result = run_with_healing(prompt)
                df = result["df"]
                viz = result["viz"]
                sql = result["sql"]
                metrics = result["metrics"]

                fig = render_chart(df, viz)
                if fig:
                    st.plotly_chart(fig, use_container_width=True)
                st.dataframe(df, use_container_width=True)

                with st.expander("Show Technical Details"):
                    st.code(sql, language="sql")
                    col1, col2, col3 = st.columns(3)
                    col1.metric("Rows returned", metrics.get("rows", "-"))
                    col2.metric("Exec time", f"{metrics.get('exec_time_ms', 0):.0f}ms")
                    col3.metric("Heal attempts", result.get("heal_attempts", 0))
                    st.json(metrics)

                st.session_state.messages.append({
                    "role": "assistant",
                    "chart": fig,
                    "df": df,
                    "sql": sql,
                    "metrics": metrics,
                })

            except Exception as e:
                st.error(f"Error: {e}")
                st.session_state.messages.append({
                    "role": "assistant",
                    "content": f"❌ {e}",
                    "sql": "", "metrics": {}, "df": None, "chart": None,
                })