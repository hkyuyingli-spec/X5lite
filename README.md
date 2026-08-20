<<<<<<< HEAD
# 🧠 X5Lite — Cognitive Enhancement Layer for LLM Agents

X5Lite is the open-core version of the X5 Cognitive Engine — a lightweight module that adds symbolic state, cyclic reasoning, and coherence control to any LLM agent. It is simple, safe, and easy to integrate, giving developers a direct way to embed structured cognition into their agent workflows.

---

## ⚡ Enhance Any AI Agent with the X5 Cognitive Layer
X5Lite is designed to be a drop-in cognitive enhancement layer for any existing AI agent framework. You can wrap X5Lite around:
* LangChain agents
* CrewAI agents
* AutoGPT-style agents
* Custom Python agents
* Workflow automation bots
* Chatbots and assistants

### What X5Lite adds to your agent:
1. **Symbolic state evolution** (via the Oracle)
2. **Cyclic reasoning** (via Lo-Shu phases)
3. **Coherence-based decision gating** (Accept vs. Refine logic)
4. **Transparent internal signals** (exposing state, phase, coherence)

This means your agent becomes more stable, less random, more consistent, and highly explainable.

---

## 🚀 Features
* **Basic Lo-Shu Cycle**: 9-phase cognitive rhythm for agent modulation.
* **Simplified Oracle**: 9–16 state symbolic state machine.
* **Basic Coherence Vector**: 1D coherence scoring for decision gating.
* **Basic Decision Policy**: Accept / Refine logic based on thresholds.
* **Simple Integrations**: Seamlessly works with LangChain, CrewAI, and custom agents.

---

## 📦 Installation
```bash
pip install x5lite
```

### Chatbot configuration

The Streamlit chatbot uses Groq. Copy `.env.example` to `.env`, set `GROQ_API_KEY`,
and optionally set `GROQ_MODEL`. The default is `openai/gpt-oss-120b`.
For active model IDs, see https://console.groq.com/docs/models.

---

## 🛠 Quick Start
```python
from x5lite.engine import X5LiteEngine

x5 = X5LiteEngine()

result = x5.enhance("Hello, this is a test message.")
print(result)
# Output:
# {'input': 'Hello...', 'oracle_state': 0, 'coherence': 0.6, 'cycle_phase': 1, 'decision': 'accept'}
```

### Example: Integrations with Agent Loops
```python
agent_output = agent.run(user_input)
x5_output = x5.enhance(agent_output)

# If the cognitive layer decides refinement is needed:
if x5_output["decision"] == "refine":
    agent_output = agent.run(f"Refine this answer: {agent_output}")
```

---

## 🔍 How X5Lite Is Different from Other "Self-Evolving AI" Systems
Many new AI frameworks promote autonomous self-optimizing loops that can feel unpredictable. X5Lite takes a structured, explainable approach:
1. **Symbolic State Evolution**: Predictable transitions instead of uncontrolled self-modification.
2. **Cyclic Reasoning**: Prevents drift and repetitive loops.
3. **Coherence-Driven Decisions**: Automatically flags and refines low-coherence outputs.

---

## 🚀 Upgrade Path to X5Pro
X5Pro unlocks:
* 81-state oracle
* 3D coherence geometry
* Dynamic Lo-Shu modulation
* Personality engine
* Multi-agent coordination

👉 Learn more: [http://ainutribot.free.nf/index.html](http://ainutribot.free.nf/index.html)  
✉️ Email: [cs@ainutribot.com](mailto:cs@ainutribot.com)

---

## 📄 License
X5Lite is open-core under the MIT license. See `LICENSE` for details.
=======
# X5lite
cognitive chatbot
>>>>>>> 2d6eba6f0769c789288955a416db97280b681840
