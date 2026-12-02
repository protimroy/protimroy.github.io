# Farout LLMs | Protim Roy

Canonical URL: https://www.protimroy.com/farout-llms/
Author/site attribution: Protim Roy

A mechanism-first field guide to unconventional language models, by Protim Roy. Compare recurrence, state spaces, diffusion, memory, and more.

Rendered public text (figures and interactive behavior may be omitted):

Research / Architecture Gallery

# Farout LLMs

A field guide to language models that change how computation, memory, or generation works.

Browse original mechanism diagrams, compare designs, and see what the primary evidence actually supports.

Browse architectures (https://www.protimroy.com/farout-llms/#gallery)Compare two designs (https://www.protimroy.com/farout-llms/#compare)

The catalogue

## Explore the designs

Architecture comparison

## Compare two designs

Pick two architectures to compare how they mix information, what state they keep, and where the evidence stops.

Editorial policy

## What earns a place?

The unit of coverage is the mechanism, not the checkpoint. An entry must change the computation graph, the memory interface, the representation, the arithmetic, or the way the model generates language.

Include means a distinct mechanism with credible language-model evidence. Watch means the idea is materially different but evidence is still narrow or preliminary. Routine scaling, standard expert routing, post-training quantization, and serving-only changes are out of scope.

Diagrams are original, simplified schematics. Parameter and context figures refer to the named experiment or release, and author-reported results are not independent replications. Dates refer to initial papers or technical announcements unless noted.

Catalogue JSON (https://www.protimroy.com/farout-llms/architectures.json) · Reference format inspired by Sebastian Raschka’s LLM Architecture Gallery (https://sebastianraschka.com/llm-architecture-gallery/).

## Public architecture catalogue (curated summaries, not original authorship)

### The Missing Root / Object Workspace
date: 2026-11-25
status: Watch
families: Memory, Hybrid
summary: Turns a text description into an internal object scene, updates it with continuous predictions, and reads the scene to answer in words.
novelty: Unlike an image-token VLM or tool-calling simulator, the LM writes continuous object state natively. The answer-stage visibility mask removes access to earlier prose, allowing a direct test of state use.
mixing: Parallel geometry stream with blockwise object attention
state: Object states persist across scene edits; language still uses a Transformer backbone and its token context.
evidence: At 1.7B plus 4.4% parameters, accuracy on 300 held-out 2D problems is 71%, versus 38% with zeroed object tokens and 36% with randomized tokens.
limits: Synthetic rigid 2D objects and a limited shape library. WikiText-2 perplexity worsens from 16.38 to 18.72. No evidence yet of general-purpose spatial reasoning.
Paper: https://arxiv.org/abs/2611.33841

### Stable Gated DeltaNet-2
date: 2026-11-25
status: Include
families: Recurrent, Hybrid, Memory
summary: Changes the delta update so prior state cannot be amplified by the erase-and-decay operation under the paper’s assumptions. A decay-regulated residual write restores write flexibility.
novelty: GDN-2’s asymmetric erasure can amplify memory even when new writes stop. This design applies the erase gate symmetrically to the two key factors instead of clipping the state after amplification.
mixing: Delta-rule linear attention with symmetric channel-wise erasure
state: Fixed-size matrix state per recurrent layer; the hybrid still retains full-attention KV.
evidence: At about 1.6B parameters, the paper reports +6.80 points on 128K RULER for the pure recurrent model and +0.62 points across nine downstream tasks in the hybrid.
limits: The main quality comparison uses one initialization and data seed. Non-expansive propagation bounds amplification of existing state, not the size or fidelity of arbitrary accumulated writes.
Paper: https://arxiv.org/abs/2611.34051

### State Space Attention
date: 2026-11-25
status: Include
families: Attention, Memory
summary: Learns what context to keep, not just what to read from a growing cache. A scorer revisits earlier retention choices as each new chunk arrives.
novelty: Learned eviction is not new. Unlike a retrieval mask over a full cache or a hybrid with an auxiliary recurrent summary, rescored discrete chunk retention is its only long-range memory and is trained jointly with the reader.
mixing: Exact causal attention within a learned, bounded chunk memory
state: The retained chunks carry exact per-layer K/V. The fixed budget bounds inference storage; discarded chunks cannot be reread.
evidence: At 8K, RULER averages 56.40 versus 14.61 for a 576-token-window Transformer and 76.86 for an 8K-pretrained full-attention Transformer.
limits: Main 400M results are single-seed, with unstable pilot reruns. Perplexity trails full attention, and the reported training implementation is substantially slower per update.
Paper: https://arxiv.org/abs/2611.33625
Code: https://github.com/Ege-Cakar/State-Space-Attention

### Attention Latent Feedback
date: 2026-11-23
status: Include
families: Recurrent, Memory, Attention
summary: A shallow layer can retrieve a representation from a deeper layer of the previous token instead of waiting for the current token to traverse the same depth.
novelty: Final-state feedback and Temporal Residual pass a consolidated signal. ALF exposes a bank of individual deeper sublayer outputs and lets each receiver learn which ones to read.
mixing: Depth attention across adjacent token positions
state: One token’s sublayer outputs, O(layers × width), in addition to the original cache.
evidence: At 4.0B, mean accuracy across 17 tasks rises from 45.1% to 47.0%. Across model sizes, the paper reports 0.022–0.024 nats lower held-out loss than the standard residual.
limits: The reported 1.1% decoding FLOP overhead does not capture additional memory traffic. The two-pass training computation approximates exact autoregressive feedback; evidence is limited to the tested MoE backbones.
Paper: https://arxiv.org/abs/2611.31154
Code: https://github.com/xjxyys/ALF

### LoomFormer / Loom Attention
date: 2026-11-23
status: Include
families: Attention
summary: Makes the connections between attention heads depend on the current token. A head reads compressed earlier outputs before attending to other tokens.
novelty: Unlike attention residuals or mHC’s stream mixing, the learned read occurs at individual heads and produces their queries, keys, and values. It routes across depth, not into the next token’s residual as ALF does.
mixing: Same-token cross-head retrieval plus cross-token attention
state: Fixed-size matrix per token across depth, separate from the sequence KV cache.
evidence: At 2.8B and 300B Pile tokens, the authors report +3.6 and +4.3 points over Pythia-2.8B on ten-task zero- and five-shot averages. The 2.8B run adds about 2% modeled FLOPs.
limits: Measured throughput is lower than matched Transformers despite the small FLOP overhead. Detailed component ablations are at 432M. The matrix stream does not bound the sequence KV cache.
Paper: https://arxiv.org/abs/2611.30634
Code: https://github.com/Caiyun-AI/LoomFormer

### Loop Residuals / LoopRes
date: 2026-11-23
status: Include
families: Recurrent, Attention
summary: Makes past iterations addressable by loop and block. Each shared layer can retrieve information from a bounded history of internal computation.
novelty: Plain Attention Residuals can confuse similar iterates and allow shortcuts over many loops. InfiLoop pools old states into a streaming summary; LoopRes retains individually addressable recent iterates with separate structural keys.
mixing: Loop-addressable attention over residual sources
state: The residual-source window bounds state growth from this mixer as loop count increases; it is not a token KV-compression method.
evidence: At the 2× compute setting, Qwen3-1.7B rises from 43.2 to 55.8 on a seven-task math/code average (29.1% relative). Gains are reported across Qwen3, Qwen3.5 and Llama-3.2 backbones.
limits: Evidence is from supervised fine-tuning on math and code. General helpfulness, open-ended generation and reinforcement-learning behavior remain untested.
Paper: https://arxiv.org/abs/2611.31094
Code: https://github.com/NUS-HPC-AI-Lab/LoopRes

### MemOnce
date: 2026-11-20
status: Include
families: Memory, Token compression, Hybrid, Attention
summary: Stores one compressed representation of history, searches it once, and rebuilds each attention layer’s memory only for selected items.
novelty: Unlike YOCO or LastKV, which share states across depth, MemOnce sparsifies and compresses history across time as well and reconstructs different K/V per layer. Unlike KVPath, it does not persist a chain of per-layer KV deltas.
mixing: Sparse retrieval of compressed latents, decoded into layer-specific K/V
state: Bounded active state; the compressed archive grows with history. Full layer-wise K/V is regenerated only for retrieved material.
evidence: At 4B, the authors report 60.07 mean on five memory tasks, 5.77 points above their full-context Qwen3.5 baseline.
limits: The large-model numbers are adaptations scored with an LLM judge, not from-scratch results. Pretraining stops at 1B; old content can still grow the archive and depend on successful retrieval.
Paper: https://arxiv.org/abs/2611.27973

### Temporal Residual
date: 2026-11-23
status: Include
families: Recurrent, Memory
summary: Adds a second residual stream that survives from one token to the next. The retrofit starts as the original model and learns how strongly each sublayer should read or write the carried state.
novelty: Unlike Recycler or temporal middle-layer recurrence, feedback is not injected into the original residual alone. Unlike Latent Lattice, a shared carry passes through the network rather than maintaining independent per-layer time states.
mixing: Original backbone plus a cross-token residual
state: One fixed-width carried vector in addition to the base model’s cache and recurrent states.
evidence: Adds 2,752 parameters to Qwen3.5-4B-Base. After 5B adaptation tokens, AIME 2024/2025 improve by 7/13 points over the same-data baseline; the math advantage persists at matched compute.
limits: One base model; the broader suite’s advantage does not survive compute matching. Parallel training approximates the sequential carry, and lower training-mode loss did not reliably predict decoding accuracy.
Paper: https://arxiv.org/abs/2611.29843

### LimeTree
date: 2026-11-23
status: Watch
families: Graph, Token compression, Memory
summary: Organizes the token sequence as trees and exchanges learned messages across their levels to build language context.
novelty: Rather than choose a sparse mask over token-to-token attention, it makes multiscale tree nodes and learned message passing the main substrate for representing history.
mixing: Tree message passing with multiscale memory
state: A multiscale memory bank; linear memory in sequence length, not fixed-size recurrent state.
evidence: The author reports WikiText-103 perplexity of 19 and full recall on the synthetic KV probe at 16,384 positions after training at 512.
limits: Training explicitly includes synthetic retrieval exercises. Context extrapolation on that probe does not establish equal recall on natural long documents; the two corpora use different configurations.
Paper: https://arxiv.org/abs/2611.30934

### Access-First Global Workspace
date: 2026-11-19
status: Watch
families: Recurrent, Memory
summary: Specialist modules exchange information through a single learned broadcast, then use it to query their own private memories.
novelty: The workspace is the only inter-module route, and the decoder cannot read it directly. That lets interventions distinguish a receiver’s own computation from simply relaying an answer.
mixing: Competitive broadcast and private retrieval
state: Private states plus one shared packet per round; these states reset per generated token.
evidence: A workspace-message swap made models emit the answer predicted by recombination in about 97% of the tested synthetic cases.
limits: A small, purpose-built diagnostic with assigned module roles; it is not a pretrained general-purpose language model.
Paper: https://arxiv.org/abs/2611.26018

### Clover / BD-GDN
date: 2026-11-18
status: Include
families: Diffusion, Hybrid, Memory
summary: A query-specific recurrent prefix read competes with noisy in-block tokens in a shared softmax. Only committed tokens update the recurrent state.
novelty: Changes the Qwen3.6 causal mixer itself: recurrent writes to the clean prefix are separated from bidirectional, jointly normalized reads during denoising.
mixing: Gated DeltaNet state + local bidirectional softmax
state: Fixed-size recurrent history in GDN layers; full-attention layers still retain KV.
evidence: The authors report 73.6 on SWE-bench Verified and 680 tokens/s on one GB300 for an internal replay workload.
limits: No matched ablation isolates the mixer from training and decoding changes. Replay speed is system-level throughput and does not measure task success.
Technical report: https://arxiv.org/abs/2611.24636
Weights: https://huggingface.co/Diffuspace/Clover-35B-A3B-Preview

### Latent Lattice
date: 2026-11-16
status: Include
families: Recurrent, State space, Hybrid, Memory
summary: Gives layers their own latent state across tokens. The state steers queries, cache writes, MLPs, and the readout instead of replacing the sequence mixer.
novelty: A GDN or Mamba state is the mixer’s memory. Here, the carry sits beside the mixer and shapes how that mixer and the rest of the layer compute.
mixing: Backbone mixer conditioned by recurrent companion states
state: Fixed-width state per participating layer in addition to the backbone’s original memory.
evidence: At about 406M parameters and 20B training tokens, the authors report FineWeb-Edu perplexity of 14.40 versus 15.41 for a matched Transformer.
limits: Sub-billion language models and 2K training context. Optional nonlinear top-to-bottom refinement costs extra sweeps; the simpler version keeps the parallel scan.
Paper: https://arxiv.org/abs/2611.21608

### Concertina
date: 2026-11-13
status: Include
families: Recurrent
summary: Folds nearby layers of a pretrained model into repeated blocks, preserving layer-specific behavior with low-rank corrections.
novelty: Relative to static depth-wise adaptation in the Relaxed Recursive Transformer, each token can blend corrections derived from the original adjacent layers.
mixing: Causal attention with token-conditioned step corrections
state: Retains teacher-depth attention computation and KV cache; saves parameter storage.
evidence: The authors report 84% mean recovery relative to Qwen3-4B on eight benchmarks after 22B distillation tokens.
limits: Tested only in the Qwen3 family; folding does not shrink effective depth or the KV cache, and serving latency was not measured.
Paper: https://arxiv.org/abs/2611.18113
Code: https://github.com/myboker/concertina

### NCP / ArchPreview
date: 2026-09-09
status: Include
families: Token compression, Hybrid
summary: Learns and predicts a discrete vocabulary of multi-token concepts. Predicted concepts feed back into token generation.
novelty: Unlike a larger subword vocabulary or a standalone text compressor, the concept alphabet is learned from hidden states and receives its own next-concept target.
mixing: Token and discrete concept streams
state: One concept per four tokens in the preview; the token stream is retained.
evidence: The preview trained on 5.73T tokens and reports +2.45 points on its downstream average over OLMo-3-7B.
limits: The headline comparison is against a smaller model; simultaneous parameter and compute controls are shorter experiments. The preview uses fixed concept length.
Technical report: https://arxiv.org/abs/2609.10715
Earlier ConceptLM paper: https://arxiv.org/abs/2602.08984

### LoGo
date: 2026-08-30
status: Include
families: Attention
summary: Learns which tokens need full-context attention and uses the cheaper sliding window for the rest.
novelty: Where static hybrids allocate global attention by layer or head, LoGo allocates it by query token without approximating full attention for the selected queries.
mixing: Learned local/global query routing
state: Dense KV cache remains; sparsity targets attention computation.
evidence: At 1.5B, the 128K checkpoint reports 65.4 average RULER versus 58.5 for the best static comparator.
limits: No reduction in dense KV storage. Wall-clock gains are sensitive to kernel quality and the proportion of queries routed globally.
Paper: https://arxiv.org/abs/2608.29539

### BitNet b1.58
date: 2024-02-27
status: Include
families: Low-bit
summary: Trains the model natively around projection weights in {−1, 0, +1}.
novelty: Native ternary training changes the arithmetic the model learns to use; it is not an after-the-fact conversion of a dense checkpoint.
mixing: Causal attention with ternary-weight projections
state: Ternary weight storage does not eliminate the attention KV cache.
evidence: The follow-up 2B4T report releases a 2B checkpoint trained on 4T tokens and provides matched-size evaluations and specialized inference implementations.
limits: Not all tensors are ternary. Deployment advantages depend on kernels and hardware; they cannot be inferred from the weight alphabet alone.
Architecture paper: https://arxiv.org/abs/2402.17764
2B4T report: https://arxiv.org/abs/2504.12285

### RWKV-7 Goose
date: 2025-03-18
status: Include
families: Recurrent, Memory
summary: Updates a running matrix memory with input-dependent dynamics rather than revisiting a stored sequence of keys and values.
novelty: Extends the earlier RWKV recurrence from simple retention toward a more expressive delta-style state transition with in-context memory control.
mixing: Dynamic matrix-state recurrence
state: Matrix state per head; no growing token-level KV cache in recurrent inference.
evidence: The paper evaluates a 2.9B model on multilingual and English benchmarks and reports strong results for that scale.
limits: Constant-size state is not perfect recall. Benchmark comparisons do not match all data and training budgets.
Paper: https://arxiv.org/abs/2503.14456
Code: https://github.com/BlinkDL/RWKV-LM

### LLaDA
date: 2025-02-14
status: Include
families: Diffusion
summary: Starts from masked output positions and fills them by repeated denoising rather than committing to a left-to-right generation order.
novelty: Masked diffusion predates LLaDA; this is a from-scratch 8B-scale demonstration of that alternative factorization as a general-purpose LM.
mixing: Bidirectional Transformer denoiser
state: The partly denoised sequence is revisited across passes; no standard append-only AR cache.
evidence: The authors compare the 8B model against self-trained autoregressive baselines over language, code and math tasks.
limits: Parallel predictions do not guarantee lower end-to-end latency; repeated full-sequence work and length choices matter.
Paper: https://arxiv.org/abs/2502.09992
Code: https://github.com/ML-GSAI/LLaDA

### Huginn / Recurrent Depth
date: 2025-02-07
status: Include
families: Recurrent, Attention
summary: Applies a weight-shared block multiple times to token representations so inference can spend more compute without emitting more reasoning tokens.
novelty: It makes recurrent depth a language-model test-time compute knob at multi-billion scale, building on earlier Universal Transformer-style weight sharing.
mixing: Attention inside a shared recurrent core
state: Latent representations update across depth; attention still needs token-level memory.
evidence: The paper reports improvements with additional latent iterations on selected math and reasoning evaluations.
limits: More iterations still cost compute; gains vary by task and are not guaranteed at arbitrary loop counts.
Paper: https://arxiv.org/abs/2502.05171
Checkpoint: https://huggingface.co/tomg-group-umd/huginn-0125

### Byte Latent Transformer
date: 2024-12-13
status: Include
families: Token compression, Hybrid
summary: Groups raw bytes into variable-length patches and runs most compute over those patches rather than a fixed subword vocabulary.
novelty: Compared with fixed-size byte grouping, an entropy-based boundary rule spends more global compute where the bytes are harder to predict.
mixing: Local byte operations + patch-level global attention
state: Global attention operates on patches, so its history grows with patch count rather than byte count.
evidence: The paper reports scaling runs up to 8B parameters and compares quality and compute with tokenized baselines.
limits: Patch rate depends on the text, and the entropy model plus local encode/decode add work. Compression is not a fixed ratio.
Paper: https://arxiv.org/abs/2412.09871
Code: https://github.com/facebookresearch/blt

### Test-Time Training Layers
date: 2024-07-05
status: Include
families: Recurrent, Memory
summary: Makes the recurrent state a small model, updated as that model learns to reconstruct views of the input.
novelty: Compared with conventional fixed-form recurrent updates, the write is a learning step on an internal objective, allowing the hidden state to encode a learned function.
mixing: Fast weights updated by a self-supervised loss
state: Sequence-specific, mutable fast weights; separate from the slow model parameters.
evidence: The paper compares TTT-Linear and TTT-MLP language models with Transformers and Mamba up to 1.3B parameters.
limits: The inner gradient work adds implementation costs; larger fast-weight models were bottlenecked by memory I/O.
Paper: https://arxiv.org/abs/2407.04620

### Mamba
date: 2023-12-01
status: Include
families: State space, Recurrent
summary: Selectively writes, retains and reads information from an SSM state using parameters derived from the current input.
novelty: Unlike earlier time-invariant SSMs, token-dependent transitions let the mixer choose what to remember. A hardware-aware scan recovers parallel training.
mixing: Input-dependent selective state-space transition
state: Fixed-size SSM and convolution state; no growing attention KV cache.
evidence: The original report evaluates language models up to 3B parameters as well as audio and genomics sequence models.
limits: Linear sequence cost does not establish exact retrieval or universal superiority over softmax attention.
Paper: https://arxiv.org/abs/2312.00752
Code: https://github.com/state-spaces/mamba

