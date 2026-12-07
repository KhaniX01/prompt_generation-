import streamlit as st
from groq import Groq
import os

# Page Configuration
st.set_page_config(page_title="3D Cartoon Master Prompt Generator", page_icon="🎬", layout="wide")

st.title("🎬 3D Cartoon 40-Scene Master Prompt Generator")
st.markdown("Generate 40 detailed 9-second 3D animation video prompts with consistent characters and Urdu dialogues.")

# Sidebar for API Key and Settings
with st.sidebar:
    st.header("⚙️ Configuration")
    api_key = st.text_input("Enter Groq API Key", type="password", value=os.environ.get("GROQ_API_KEY", ""))
    model_choice = st.selectbox(
        "Select Groq Model",
        ["llama-3.3-70b-versatile", "llama-3.1-8b-instant", "mixtral-8x7b-32768"],
        index=0
    )
    st.info("Tip: Use `llama-3.3-70b-versatile` for best Urdu dialogue accuracy and detailed 3D visual descriptions.")

# Initialize Session State for Chat/Revision History
if "messages" not in st.session_state:
    st.session_state.messages = []
if "generated_script" not in st.session_state:
    st.session_state.generated_script = None

# System Prompt enforcing the 40-scene, 9-second, 3D Cartoon + Urdu Dialogue rules
SYSTEM_PROMPT = """
You are an expert 3D Animation Director and AI Video Prompt Engineer (specializing in tools like Runway Gen-3, Kling AI, Hailuo, and Sora).
Your task is to take the user's story idea and generate a complete, cohesive **40-Scene Master Prompt Script** for a 3D cartoon.

STRICT RULES YOU MUST FOLLOW:
1. **Total Scenes:** You MUST generate all 40 scenes (Scene 1 to Scene 40). Do not skip or summarize scenes.
2. **Duration:** Every single scene prompt must be designed for a **9-second video clip**.
3. **Character Consistency (Master Bible):** Before Scene 1, define a "Master Character & Environment Bible" describing every character's exact 3D appearance (Pixar/Disney 3D animation style, clothing, colors, age, facial features) and repeat key visual traits in every scene so AI video generators maintain consistency.
4. **Scene Format:** Each of the 40 scenes MUST include:
   - **Scene Number & Time:** (e.g., Scene 1 - [00:00 - 00:09] | 9 Seconds)
   - **3D Visual Prompt (English):** Detailed camera angle, lighting, 3D Pixar-style rendering details, character actions, facial expressions, and background environment.
   - **Urdu Dialogue & Audio:** Natural, engaging Urdu dialogues (written in Urdu script or Roman Urdu as appropriate, with emotional tone) plus sound effects/background music cues.
5. **Revisions:** If the user asks for changes (e.g., changing a character's name, modifying specific scenes, changing the ending, or adjusting the tone), apply the exact requested changes while keeping the rest of the 40-scene structure intact.
"""

def call_groq(messages_payload):
    client = Groq(api_key=api_key)
    completion = client.chat.completions.create(
        model=model_choice,
        messages=messages_payload,
        temperature=0.7,
        max_tokens=8000,
    )
    return completion.choices[0].message.content

# Step 1: Initial Idea Input
story_idea = st.text_area(
    "💡 Enter your 3D Cartoon Story Idea:",
    placeholder="Example: A curious village boy named Hamza finds a magical glowing lantern in the mountains of northern Pakistan that grants wishes, teaching him and his sister Ayesha about honesty...",
    height=120
)

col1, col2 = st.columns([1, 5])
with col1:
    generate_btn = st.button("🚀 Generate 40 Scenes", type="primary")
with col2:
    if st.button("🗑️ Reset Project"):
        st.session_state.messages = []
        st.session_state.generated_script = None
        st.rerun()

if generate_btn:
    if not api_key:
        st.error("Please enter your Groq API Key in the sidebar first.")
    elif not story_idea.strip():
        st.warning("Please enter a story idea first.")
    else:
        with st.spinner("Generating Master Character Bible & 40 Scenes (9s each) with Urdu dialogues..."):
            try:
                st.session_state.messages = [
                    {"role": "system", "content": SYSTEM_PROMPT},
                    {"role": "user", "content": f"Create the complete 40-scene 3D cartoon master prompt script based on this idea:\n\n{story_idea}"}
                ]
                response = call_groq(st.session_state.messages)
                st.session_state.messages.append({"role": "assistant", "content": response})
                st.session_state.generated_script = response
            except Exception as e:
                st.error(f"Error connecting to Groq API: {e}")

# Display Generated Output & Download Option
if st.session_state.generated_script:
    st.divider()
    st.subheader("📜 Master 3D Cartoon Script (40 Scenes)")
    
    st.download_button(
        label="📥 Download Full Script (.txt)",
        data=st.session_state.generated_script,
        file_name="3d_cartoon_40_scenes.txt",
        mime="text/plain"
    )
    
    st.markdown(st.session_state.generated_script)

    # Step 2: Interactive Revision / Changes Section
    st.divider()
    st.subheader("✏️ Request Changes / Revisions")
    revision_request = st.text_input(
        "What changes do you want to make?",
        placeholder="Example: Change Scene 5 to 10 to be funnier, or make the main character wear a green jacket..."
    )
    
    if st.button("🔄 Apply Changes"):
        if not api_key:
            st.error("Please enter your Groq API Key in the sidebar.")
        elif not revision_request.strip():
            st.warning("Please describe the changes you want.")
        else:
            with st.spinner("Updating your scenes..."):
                try:
                    st.session_state.messages.append({"role": "user", "content": revision_request})
                    updated_response = call_groq(st.session_state.messages)
                    st.session_state.messages.append({"role": "assistant", "content": updated_response})
                    st.session_state.generated_script = updated_response
                    st.rerun()
                except Exception as e:
                    st.error(f"Error updating script: {e}")