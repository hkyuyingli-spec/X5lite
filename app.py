from dotenv import load_dotenv
load_dotenv(override=True)

import os
import streamlit as st
import time
from groq import Groq
from x5lite.engine import X5LiteEngine

# Groq model IDs: https://console.groq.com/docs/models
# Keep this configurable because Groq can deprecate hosted model IDs.
DEFAULT_GROQ_MODEL = "openai/gpt-oss-120b"
GROQ_MODEL = os.getenv("GROQ_MODEL", DEFAULT_GROQ_MODEL)

X5LITE_IDENTITY_SYSTEM_PROMPT = (
    "You are X5Lite, a cognitive AI assistant. You are not ChatGPT and you are "
    "not made by OpenAI. If asked about your identity, say you are X5Lite. Do "
    "not claim to be any other AI product."
)

# Helper functions for Groq API Token Management
def count_tokens(text: str) -> int:
    """Estimates token count for a text string."""
    try:
        import tiktoken
        tokenizer = tiktoken.get_encoding("cl100k_base")
        return len(tokenizer.encode(text))
    except Exception:
        # Fallback heuristic (~3.8 chars per token for English text)
        return int(len(text) / 3.8) + 1

def count_messages_tokens(messages: list) -> int:
    """Calculates total estimated tokens for a list of chat completion messages."""
    num_tokens = 0
    for msg in messages:
        num_tokens += 4  # Formatting overhead per message
        num_tokens += count_tokens(msg.get("content", ""))
    num_tokens += 3  # Conversation overhead
    return num_tokens

def prune_messages_for_tpm(system_content: str, history_messages: list, current_user_prompt: str, max_prompt_tokens: int = 8000) -> list:
    """
    Constructs message payload ensuring total estimated prompt tokens stay under max_prompt_tokens.
    Preserves system prompt and latest user prompt, truncating oldest middle history as needed.
    """
    sys_msg = {"role": "system", "content": system_content}
    usr_msg = {"role": "user", "content": current_user_prompt}
    
    base_tokens = count_messages_tokens([sys_msg, usr_msg])
    remaining_budget = max_prompt_tokens - base_tokens
    
    kept_history = []
    current_tokens = 0
    
    # Iterate backwards through history (excluding the current user prompt)
    for msg in reversed(history_messages):
        msg_dict = {"role": msg["role"], "content": msg["content"]}
        msg_t = count_messages_tokens([msg_dict])
        if current_tokens + msg_t <= remaining_budget:
            kept_history.insert(0, msg_dict)
            current_tokens += msg_t
        else:
            break
            
    return [sys_msg] + kept_history + [usr_msg]

# Page configuration
st.set_page_config(
    page_title="X5Lite Cognitive Chatbot",
    page_icon="🧠",
    layout="wide",
    initial_sidebar_state="expanded"
)

# Custom premium styling
st.markdown("""
<style>
    /* Global Background and Fonts */
    @import url('https://fonts.googleapis.com/css2?family=Outfit:wght@300;400;600;700&display=swap');
    
    html, body, [class*="css"] {
        font-family: 'Outfit', sans-serif;
    }
    
    /* Sleek Sidebar Card */
    .sidebar-title {
        font-size: 1.4rem;
        font-weight: 700;
        color: #64ffda;
        margin-bottom: 20px;
        text-align: center;
        letter-spacing: 1px;
    }
    
    .cognitive-card {
        background: rgba(255, 255, 255, 0.03);
        backdrop-filter: blur(10px);
        border-radius: 12px;
        padding: 18px;
        border: 1px solid rgba(255, 255, 255, 0.08);
        margin-bottom: 20px;
        box-shadow: 0 4px 6px rgba(0, 0, 0, 0.1);
    }
    
    .metric-title {
        font-size: 0.75rem;
        color: #8892b0;
        text-transform: uppercase;
        letter-spacing: 1.5px;
        font-weight: 600;
        margin-bottom: 8px;
    }
    
    .metric-value {
        font-size: 1.5rem;
        color: #e2e8f0;
        font-weight: 700;
    }
    
    /* Lo Shu Magic Square grid */
    .loshu-container {
        margin: 15px auto;
        display: flex;
        flex-direction: column;
        align-items: center;
    }
    
    .loshu-square {
        display: grid;
        grid-template-columns: repeat(3, 1fr);
        gap: 8px;
        width: 140px;
    }
    
    .loshu-cell {
        width: 40px;
        height: 40px;
        border-radius: 6px;
        display: flex;
        align-items: center;
        justify-content: center;
        font-size: 1.1rem;
        font-weight: 700;
        transition: all 0.3s ease;
    }
    
    .loshu-active {
        background: linear-gradient(135deg, #64ffda 0%, #48c6ef 100%);
        color: #0a192f;
        box-shadow: 0 0 15px rgba(100, 255, 218, 0.7);
        border: 1px solid #64ffda;
        transform: scale(1.05);
    }
    
    .loshu-inactive {
        background-color: rgba(255, 255, 255, 0.04);
        color: rgba(255, 255, 255, 0.3);
        border: 1px solid rgba(255, 255, 255, 0.05);
    }

    /* Message UI improvements */
    .refinement-box {
        background-color: rgba(255, 107, 107, 0.05);
        border-left: 3px solid #ff6b6b;
        padding: 10px;
        border-radius: 4px;
        margin-bottom: 10px;
        font-size: 0.9rem;
    }
    .refinement-title {
        color: #ff6b6b;
        font-weight: bold;
        margin-bottom: 5px;
    }
</style>
""", unsafe_allow_html=True)

# Oracle State mapping to descriptive modes (0 to 14)
ORACLE_STATES = {
    0: ("INITIATING_INQUIRY", "The model initializes input analysis and semantic mapping."),
    1: ("ANALYZING_SEMANTICS", "Deconstructing syntax and identifying core concepts."),
    2: ("SYNTHESIZING_RESPONSE", "Blending contextual patterns into draft structures."),
    3: ("ASSESSING_FEASIBILITY", "Verifying logical grounding and output safety."),
    4: ("RESOLVING_AMBIGUITIES", "Clarifying terms with multiple interpretations."),
    5: ("EVALUATING_COHERENCE", "Checking conceptual consistency and structure."),
    6: ("ADAPTING_TONE", "Shaping output style to suit conversational requirements."),
    7: ("INTEGRATING_CONTEXT", "Merging background chat history with immediate prompt."),
    8: ("RESOLVING_COMPLEXITY", "Breaking down complex reasoning steps."),
    9: ("REFINING_EXPLANATION", "Formatting response for readability and precision."),
    10: ("VALIDATING_HYPOTHESES", "Double-checking fact patterns against known premises."),
    11: ("VERIFYING_CONSTRAINTS", "Ensuring alignment with system bounds."),
    12: ("OPTIMIZING_CLARITY", "Polishing wording to prevent semantic drift."),
    13: ("CONSOLIDATING_KNOWLEDGE", "Merging structural parts into final draft form."),
    14: ("CONFIRMING_ACCURACY", "Performing final sanity check on logical continuity.")
}

# Initialize session state variables
if "x5_engine" not in st.session_state:
    st.session_state.x5_engine = X5LiteEngine()

if "messages" not in st.session_state:
    st.session_state.messages = []

# Persistent dashboard stats
if "last_stats" not in st.session_state:
    st.session_state.last_stats = {
        "oracle_state": 0,
        "coherence": 1.0,
        "cycle_phase": 0,
        "decision": "accept",
        "was_refined": False
    }

# Sidebar configuration
with st.sidebar:
    st.markdown('<div class="sidebar-title">🧠 X5 Cognitive Layer</div>', unsafe_allow_html=True)
    
    # 1. API Configuration
    st.markdown("### ⚙️ Client Config")
    
    available_models = [
        "openai/gpt-oss-120b",
        "openai/gpt-oss-20b",
        "qwen/qwen3.6-27b",
        "groq/compound",
        "groq/compound-mini",
    ]
    if GROQ_MODEL not in available_models:
        available_models.insert(0, GROQ_MODEL)

    model_choice = st.selectbox(
        "LLM Model",
        options=available_models,
        index=available_models.index(GROQ_MODEL),
    )
    
    temperature = st.slider("Temperature", min_value=0.0, max_value=2.0, value=0.7, step=0.1)
    max_gen_tokens = st.slider("Max Response Tokens (max_tokens)", min_value=256, max_value=4096, value=1024, step=256, help="Limits max output tokens to prevent TPM rate limit overflow.")
    max_prompt_tokens_limit = st.number_input("Max Prompt Tokens Limit", min_value=2000, max_value=10000, value=8000, step=500, help="Max prompt tokens reserved before auto-truncating history.")
    
    # 2. X5 Metrics Panels
    st.markdown("---")
    st.markdown("### 🧬 Cognitive State Indicators")
    
    # Lo Shu Cycle magic square visual
    st.markdown('<div class="metric-title" style="text-align: center;">Lo Shu Magic Square Cycle</div>', unsafe_allow_html=True)
    
    # Grid layout of the magic square
    lo_shu_grid = [
        [4, 9, 2],
        [3, 5, 7],
        [8, 1, 6]
    ]
    
    # Convert index 0-8 phase to Lo Shu number 1-9
    # Phase 0 matches 1, phase 8 matches 9
    active_num = st.session_state.last_stats["cycle_phase"] + 1
    
    grid_html = '<div class="loshu-container"><div class="loshu-square">'
    for row in lo_shu_grid:
        for num in row:
            if num == active_num:
                grid_html += f'<div class="loshu-cell loshu-active">{num}</div>'
            else:
                grid_html += f'<div class="loshu-cell loshu-inactive">{num}</div>'
    grid_html += '</div></div>'
    st.markdown(grid_html, unsafe_allow_html=True)
    st.markdown(f"<div style='text-align:center; font-size:0.8rem; color:#8892b0; margin-bottom:15px;'>Active Phase: {st.session_state.last_stats['cycle_phase']} (Val: {active_num})</div>", unsafe_allow_html=True)
    
    # Oracle State Card
    state_id = st.session_state.last_stats["oracle_state"]
    state_name, state_desc = ORACLE_STATES.get(state_id % 15, ("UNKNOWN", "State explanation not found."))
    
    st.markdown(f"""
    <div class="cognitive-card">
        <div class="metric-title">Oracle Symbolic State</div>
        <div class="metric-value">S-{state_id}</div>
        <div style="font-size:0.85rem; color:#64ffda; font-weight:600; margin-top:5px;">{state_name}</div>
        <div style="font-size:0.75rem; color:#8892b0; margin-top:3px; line-height: 1.2;">{state_desc}</div>
    </div>
    """, unsafe_allow_html=True)
    
    # Coherence Score Card
    coherence = st.session_state.last_stats["coherence"]
    coherence_pct = int(coherence * 100)
    gauge_color = "#64ffda" if coherence > 0.5 else "#ff6b6b"
    decision_text = "ACCEPT" if coherence > 0.5 else "REFINE"
    
    st.markdown(f"""
    <div class="cognitive-card">
        <div class="metric-title">Coherence Scoring (1D)</div>
        <div class="metric-value" style="color: {gauge_color}">{coherence:.2f}</div>
        <div style="background-color: rgba(255,255,255,0.06); border-radius: 5px; height: 8px; width: 100%; margin-top: 10px; overflow: hidden; border: 1px solid rgba(255,255,255,0.05);">
            <div style="background-color: {gauge_color}; width: {coherence_pct}%; height: 100%; transition: width 0.5s ease;"></div>
        </div>
        <div style="display: flex; justify-content: space-between; font-size:0.75rem; color:#8892b0; margin-top:6px;">
            <span>Gating decision: <b>{decision_text}</b></span>
            <span>Threshold: 0.50</span>
        </div>
    </div>
    """, unsafe_allow_html=True)

    # Reset button
    if st.button("🧹 Clear Chat History", use_container_width=True):
        st.session_state.messages = []
        st.session_state.x5_engine = X5LiteEngine()
        st.session_state.last_stats = {
            "oracle_state": 0,
            "coherence": 1.0,
            "cycle_phase": 0,
            "decision": "accept",
            "was_refined": False
        }
        st.rerun()

# Main UI Area
st.markdown('<h1 style="color:#ffffff; font-weight:700; display:flex; align-items:center;">🧠 X5Lite Cognitive Chatbot</h1>', unsafe_allow_html=True)
st.markdown("<p style='color:#8892b0; margin-top:-10px; font-size:1.1rem;'>An explainable AI assistant demonstrating symbolic state transitions, cyclical cognitive phases, and automated output coherence refinement.</p>", unsafe_allow_html=True)

# Backend API Key Check
if not os.environ.get("GROQ_API_KEY"):
    st.error("🔒 **Backend Configuration Error**: The `GROQ_API_KEY` environment variable is not configured. Please set this environment variable on the server side to run the chatbot.")
    st.stop()

# Render Chat History
for msg in st.session_state.messages:
    with st.chat_message(msg["role"]):
        st.markdown(msg["content"])
        
        # Display cognitive evaluation metrics if assistant and exists
        if msg["role"] == "assistant" and "x5_data" in msg:
            x5_data = msg["x5_data"]
            # Render visual details of the cognitive review
            with st.expander("🔍 Show Cognitive Processing Details", expanded=False):
                col1, col2, col3 = st.columns(3)
                with col1:
                    st.metric(label="Oracle State", value=f"S-{x5_data['oracle_state']}")
                with col2:
                    st.metric(label="Lo Shu Phase", value=f"Phase {x5_data['cycle_phase']}")
                with col3:
                    st.metric(label="Initial Coherence", value=f"{x5_data['initial_coherence']:.2f}")
                
                if x5_data.get("was_refined", False):
                    st.markdown("""<div class="refinement-box">
                        <div class="refinement-title">⚠️ Refinement Triggered</div>
                        <div><b>Reason:</b> Initial coherence score fell below 0.50 threshold.</div>
                        <div style="margin-top: 5px;"><b>Rejected Raw Draft:</b></div>
                        <i style="color:#d1d5db;">"{}"</i>
                    </div>""".format(x5_data.get("raw_candidate", "").replace('"', '\\"')), unsafe_allow_html=True)
                else:
                    st.success("✅ Output passed coherence gating checks on first attempt.")

# User Input Box
user_prompt = st.chat_input("Ask anything...")

if user_prompt:
    # 1. Display and save user message
    st.chat_message("user").markdown(user_prompt)
    st.session_state.messages.append({"role": "user", "content": user_prompt})
    
    # 2. Setup chatbot generation
    with st.chat_message("assistant"):
        message_placeholder = st.empty()
        status_placeholder = st.empty()
        
        status_placeholder.info("🔄 Running core generation through LLM...")
        
        try:
            client = Groq()
            
            # Prepare system prompt and prune message history for TPM compliance
            system_prompt_str = (
                f"{X5LITE_IDENTITY_SYSTEM_PROMPT}\n\n"
                "Provide accurate, clear, and structured answers."
            )
            
            # Auto-prune messages history so total prompt tokens <= max_prompt_tokens_limit (default 8000)
            groq_messages = prune_messages_for_tpm(
                system_content=system_prompt_str,
                history_messages=st.session_state.messages[:-1], # exclude current turn
                current_user_prompt=user_prompt,
                max_prompt_tokens=max_prompt_tokens_limit
            )
            
            # Pre-check token count
            estimated_prompt_tokens = count_messages_tokens(groq_messages)
            estimated_total_tpm = estimated_prompt_tokens + max_gen_tokens
            
            status_placeholder.info(f"🔄 Running LLM generation (Estimated Tokens: Prompt={estimated_prompt_tokens}, Max Output={max_gen_tokens}, Total Request={estimated_total_tpm})...")
            
            # Generate primary candidate with explicit max_tokens
            completion = client.chat.completions.create(
                model=model_choice,
                messages=groq_messages,
                temperature=temperature,
                max_tokens=max_gen_tokens
            )
            candidate_text = completion.choices[0].message.content
            
            # Log real API usage metrics returned by Groq
            if hasattr(completion, 'usage') and completion.usage:
                act_prompt = completion.usage.prompt_tokens
                act_comp = completion.usage.completion_tokens
                act_total = completion.usage.total_tokens
                drift = act_prompt - estimated_prompt_tokens
                print(f"[GROQ API USAGE LOG] Primary Call -> Estimated Prompt: {estimated_prompt_tokens} | Actual Prompt: {act_prompt} | Drift: {drift:+d} tokens | Completion: {act_comp} | Total: {act_total}")
                st.session_state["last_usage"] = {
                    "estimated_prompt": estimated_prompt_tokens,
                    "actual_prompt": act_prompt,
                    "drift": drift,
                    "completion": act_comp,
                    "total": act_total
                }
            
            # 3. Enhance response using X5Lite Cognitive Layer
            status_placeholder.info("🧬 Processing response through X5Lite Cognitive Layer...")
            x5_eval = st.session_state.x5_engine.enhance(candidate_text)
            
            initial_coherence = x5_eval["coherence"]
            was_refined = False
            raw_candidate = ""
            
            # Refinement Loop
            if x5_eval["decision"] == "refine":
                was_refined = True
                raw_candidate = candidate_text
                status_placeholder.warning("⚠️ Low coherence detected ({:.2f}). Triggering refinement step...".format(initial_coherence))
                
                # Truncate raw candidate draft if it exceeds prompt budget
                max_draft_chars = max_prompt_tokens_limit * 3  # safe character budget
                if len(raw_candidate) > max_draft_chars:
                    raw_candidate = raw_candidate[:max_draft_chars] + "...[truncated]"
                
                # Construct refinement prompt context
                refinement_instruction = (
                    "The following generated response failed the cognitive coherence check (score: {:.2f} <= 0.50). "
                    "Please rewrite and refine this response to improve its flow, structure, clarity, and logical consistency. "
                    "Make sure the response feels polished and complete. Do not include any meta-comments or explanations about the rewrite. "
                    "Provide only the refined response.\n\nOriginal Draft:\n{}"
                ).format(initial_coherence, raw_candidate)
                
                refine_system = (
                    f"{X5LITE_IDENTITY_SYSTEM_PROMPT}\n\n"
                    "You are a precise refinement engine. Re-write responses to be "
                    "cohesive, clear, and structured."
                )
                refine_messages = [
                    {"role": "system", "content": refine_system},
                    {"role": "user", "content": refinement_instruction}
                ]
                
                # Token pre-check for refinement call
                refine_prompt_tokens = count_messages_tokens(refine_messages)
                refine_total_tpm = refine_prompt_tokens + max_gen_tokens
                status_placeholder.info(f"🧬 Refining output (Refinement Tokens: Prompt={refine_prompt_tokens}, Max Output={max_gen_tokens}, Total={refine_total_tpm})...")
                
                # Call Groq again to get the refined output with max_tokens set
                refine_completion = client.chat.completions.create(
                    model=model_choice,
                    messages=refine_messages,
                    temperature=max(0.2, temperature - 0.2), # reduce randomness for refinement
                    max_tokens=max_gen_tokens
                )
                refined_text = refine_completion.choices[0].message.content
                
                # Log real API usage metrics for refinement call
                if hasattr(refine_completion, 'usage') and refine_completion.usage:
                    r_act_prompt = refine_completion.usage.prompt_tokens
                    r_act_comp = refine_completion.usage.completion_tokens
                    r_act_total = refine_completion.usage.total_tokens
                    r_drift = r_act_prompt - refine_prompt_tokens
                    print(f"[GROQ API USAGE LOG] Refinement Call -> Estimated Prompt: {refine_prompt_tokens} | Actual Prompt: {r_act_prompt} | Drift: {r_drift:+d} tokens | Completion: {r_act_comp} | Total: {r_act_total}")
                
                # Re-run the engine over refined output to update final state & coherence
                status_placeholder.info("🧬 Confirming coherence of refined output...")
                x5_eval = st.session_state.x5_engine.enhance(refined_text)
                final_text = refined_text
            else:
                final_text = candidate_text
            
            # Update stats for display in the sidebar
            st.session_state.last_stats = {
                "oracle_state": x5_eval["oracle_state"],
                "coherence": x5_eval["coherence"],
                "cycle_phase": x5_eval["cycle_phase"],
                "decision": x5_eval["decision"],
                "was_refined": was_refined
            }
            
            # Clear status placeholders and render response
            status_placeholder.empty()
            message_placeholder.markdown(final_text)
            
            # Save assistant message with cognitive metadata
            x5_data = {
                "oracle_state": x5_eval["oracle_state"],
                "cycle_phase": x5_eval["cycle_phase"],
                "initial_coherence": initial_coherence,
                "was_refined": was_refined,
                "raw_candidate": raw_candidate
            }
            st.session_state.messages.append({
                "role": "assistant",
                "content": final_text,
                "x5_data": x5_data
            })
            
            # Force refresh to update the sidebar indicators immediately
            st.rerun()
            
        except Exception as e:
            status_placeholder.empty()
            err_msg = str(e)
            if "rate_limit_exceeded" in err_msg or "413" in err_msg:
                st.error("⚠️ **Groq Rate Limit Exceeded (TPM Limit 12,000)**: The total request size (prompt + max response tokens) exceeded your model tier's per-minute quota.\n\n"
                         "**Automatic Fixes Applied:**\n"
                         "- Dynamic history truncation is active.\n"
                         "- Lower the 'Max Response Tokens (max_tokens)' slider in the sidebar or 'Max Prompt Tokens Limit'.\n"
                         "- Consider switching to `openai/gpt-oss-20b` for a smaller Groq-hosted model.")
            else:
                st.error(f"Error during chatbot response generation: {e}")
