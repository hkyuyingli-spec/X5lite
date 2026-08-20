import os
from dotenv import load_dotenv
from groq import Groq
from x5lite.engine import X5LiteEngine

# Load env variables from .env
load_dotenv(override=True)

# Groq model IDs: https://console.groq.com/docs/models
# Keep this configurable because Groq can deprecate hosted model IDs.
DEFAULT_GROQ_MODEL = "openai/gpt-oss-120b"
GROQ_MODEL = os.getenv("GROQ_MODEL", DEFAULT_GROQ_MODEL)

X5LITE_IDENTITY_SYSTEM_PROMPT = (
    "You are X5Lite, a cognitive AI assistant. You are not ChatGPT and you are "
    "not made by OpenAI. If asked about your identity, say you are X5Lite. Do "
    "not claim to be any other AI product."
)

def test_chat(prompt, test_num):
    print(f"\n==========================================")
    print(f"TEST {test_num}: Prompt = '{prompt}'")
    print(f"==========================================")
    
    # Instantiating client and cognitive engine
    client = Groq()
    x5 = X5LiteEngine()
    
    # 1. Generate primary candidate response
    print(f"Generating response from Groq ({GROQ_MODEL})...")
    completion = client.chat.completions.create(
        model=GROQ_MODEL,
        messages=[
            {"role": "system", "content": X5LITE_IDENTITY_SYSTEM_PROMPT},
            {"role": "user", "content": prompt}
        ],
        temperature=0.7
    )
    candidate_text = completion.choices[0].message.content
    print(f"--- Candidate Output ---\n{candidate_text}\n------------------------")
    
    # 2. Enhance candidate using the X5Lite Engine
    print("Running through X5Lite Cognitive Layer...")
    x5_eval = x5.enhance(candidate_text)
    print(f"Oracle State: S-{x5_eval['oracle_state']}")
    print(f"Lo Shu Cycle Phase: {x5_eval['cycle_phase']}")
    print(f"Coherence Score: {x5_eval['coherence']:.2f}")
    print(f"Gating Decision: {x5_eval['decision']}")
    
    # 3. Handle refinement gating if triggered
    if x5_eval["decision"] == "refine":
        print("\n[!] Gating decision is REFINE. Triggering refinement...")
        refinement_instruction = (
            f"The following response failed the cognitive coherence check (score: {x5_eval['coherence']:.2f} <= 0.50). "
            f"Please rewrite and refine this response to improve its flow, structure, clarity, and logical consistency. "
            f"Do not include any metadata or explanations. Provide only the refined response.\n\nOriginal:\n{candidate_text}"
        )
        refine_completion = client.chat.completions.create(
            model=GROQ_MODEL,
            messages=[
                {
                    "role": "system",
                    "content": (
                        f"{X5LITE_IDENTITY_SYSTEM_PROMPT}\n\n"
                        "You are a precise refinement engine."
                    ),
                },
                {"role": "user", "content": refinement_instruction}
            ],
            temperature=0.5
        )
        refined_text = refine_completion.choices[0].message.content
        print(f"--- Refined Output ---\n{refined_text}\n----------------------")
        
        # Re-enhance refined output to update final state & coherence
        x5_eval_refined = x5.enhance(refined_text)
        print(f"Refined Coherence Score: {x5_eval_refined['coherence']:.2f}")
        print(f"Refined Decision: {x5_eval_refined['decision']}")
    else:
        print("[+] Gating decision is ACCEPT. Output accepted on first pass.")

def main():
    prompts = [
        "What is the capital of France?",
        "Write a short, fragmented, disorganized sentence of words with random punctuation and no structure.",
        "Explain the Lo Shu Magic Square in one clear sentence."
    ]
    for i, p in enumerate(prompts, 1):
        try:
            test_chat(p, i)
        except Exception as e:
            print(f"Error testing prompt {i}: {e}")

if __name__ == "__main__":
    main()
