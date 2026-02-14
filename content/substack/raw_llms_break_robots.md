# Why Raw LLM Output will Break Your $70,000 Robot

**Subtitle: The hard truth about latency, parsing, and non-deterministic behavior in physical systems.**

## Introduction: The Expensive Crash

Throwing raw OpenAI API calls at a physical robot is a great way to break a $500 piece of hardware. I’ve seen it happen. You spend months building a sophisticated kinematics solver, verifying your URDFs, and fine-tuning your PID controllers. Then, you hook it up to GPT-4 with a prompt like "Pick up the red block," and for a glorious three seconds, it feels like the future.

Then the arm jerks violently to the left, knocking over a glass of water or jamming a servo.

Why? Because the model didn't just return coordinates. It returned: *"Sure! I'd be happy to help you with that. Here is the trajectory for the red block: `[0.4, -0.2, ...]`"*

Your C++ control loop, expecting a strict array of floats, choked. Or maybe it parsed the first number it found, which happened to be the version number of the library mentioned in the preamble. Physical reality doesn't wait for your regex to figure out what happened. Gravity is strictly enforced, and highly unforgiving of `json.loads()` errors.

If you are building agentic robotics without a strict data layer, you aren't building a robot; you're building a gambling machine.

## The Latency Problem: Time Per Output Token vs. The Real World



A standard industrial robot or even a high-end research arm like the Reachy involves control loops running at high frequencies—often 100Hz, 500Hz, or even 1kHz. That means your controller needs a valid command every 2 to 10 milliseconds.

Large Language Models do not operate on this timescale. They operate on Human Timescale.

When you query an LLM, you are dealing with **Time Per Output Token (TPOT)**. Even with the fastest inference providers (Groq, Cerebras, or highly optimized local GGUF running on dual 4090s), you are looking at tens of milliseconds per token. A full JSON response might take 500ms to 2 seconds to generate.

In a physical control loop, 500 milliseconds is an eternity. If your robot is moving and it stops receiving trajectory updates for half a second, one of two things happens:
1.  **Jerk/Stutter:** The arm halts abruptly, straining the gearboxes and potentially causing the payload to slip.
2.  **Drift:** The arm continues on its last known velocity vector (if you did your integration lazily), potentially drifting into a collision.

You cannot close a real-time control loop directly over an LLM API. The latency variance (jitter) is lethal. You need a decoupling layer—a local policy running at 500Hz that executes high-level plans generated strictly and asynchronously by the LLM. But even that high-level plan needs to be perfect.

## The Parsing Problem: "Sure, here is your JSON"

The second horseman of the robotics apocalypse is **Chatter**.

LLMs are trained on human conversation. They are eager to please. They want to be polite. When you ask a function to `get_joint_angles()`, the probabilistic nature of the model means there is always a non-zero chance it prefixes the answer with conversation.

> **User:** Calculate inverse kinematics for target (x,y,z).
> **Model:** Certainly! Based on the standard Denavit-Hartenberg parameters for your 6-DOF arm, the calculation suggests... `<JSON>`

If you are piping this output into a Python script using standard string manipulation or regex, you are fighting a losing battle.
-   What if the model puts the JSON in markdown code blocks (\`\`\`json)?
-   What if it uses single quotes instead of double quotes (invalid JSON)?
-   What if it hallucinates a new field `comment: "This angle looks a bit tight"` inside your numeric array?

In software-only agents, a parsing error usually just means an exception and a retry loops. In robotics, a parsing error during a dynamic maneuver means the system enters an undefined state while the physics engine is still running.

I have seen scripts that try to use Regex to "find the first bracket." This is fragile code. It relies on the model *statistically* adhering to a format, rather than *structurally* guaranteeing it. In safety-critical systems, "statistically likely to work" is synonymous with "negligent."

## The Determinism Illusion

We tell ourselves that setting `temperature=0` makes the model deterministic. It effectively maximizes the probability of the most likely token, but across different versions of the API, underlying CUDA kernel optimizations, or floating-point non-determinism in widely distributed inference clusters, you are never guaranteed bit-wise identical outputs for the same input.

For a poem, this doesn't matter. For a robot that needs to thread a needle or pour a chemical, a 1% variance in the output format or content can be catastrophic.

## The Solution Teaser: Constrained Decoding & Strict Schemas

If we want to build robots that use LLMs for reasoning but don't break things, we need to treat LLMs not as chatbots, but as **Stochastic Semantic Engines** that must be constrained by **Strict Syntax Barriers**.

We cannot rely on "prompt engineering" to beg the model to be nice. "Please output only JSON" is a request. We need enforcement.

The solution lies in **Constrained Decoding** (using tools like `instructor`, `guidance`, or grammar-based sampling in `llama.cpp`) paired with rigorous **Data Schemas** (like Pydantic).

By forcing the LLM's token generation process to strictly adhere to a schema, we solve the parsing problem entirely. The model *cannot* output "Sure!", because the grammar of the response is forced, at the logit level, to start with `{`. It *cannot* output a string where a float is expected, because the sampler masks out any token that isn't a digit.

### The New Architecture

1.  **Strict Schemas:** Define your robot's capabilities as rigid Pydantic models. Reachy isn't just "an arm"; it is a class `ReachyLeftArm` with `joint_angles: List[float]` constrained to exactly 7 values between -3.14 and 3.14.
2.  **Constrained Generation:** Use middleware that injects these schemas into the inference process. If the model wants to hallucinate a value outside the physical limits of the servo, the generation is blocked or re-prompted automatically before it ever hits your control loop.
3.  **Asynchronous Planning:** The LLM generates the *goal*, validated by the schema. The *path* is handled by deterministic, high-frequency solvers (IK, RRT*) locally.

In the next few posts, we are going to build this. We will stop writing prompts that beg for JSON, and start writing code that demands it. We will build a Reachy control layer that is immune to "chatter" and robust to latency.


