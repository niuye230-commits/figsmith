# Spec `cvf_vlm_003`: Vision-Language Multimodal Alignment Pipeline

- **Venue / Fit**: CVPR / ICCV double-column (`1600 x 720`, aspect ~2.22:1)
- **Domains**: `computer-vision`, `multimodal`, `vision-language`

## 1. Functional Role
End-to-end multimodal pipeline (`pipeline_overview`) depicting dual-modality
inputs (image patches + text prompt) projected into a shared token sequence and
processed by an autoregressive or cross-modal LLM decoder.

## 2. Layout Skeleton
- **Primary Flow**: Converging two-branch left-to-right layout:
  - Upper-left branch: Image -> Patchify -> Vision Encoder -> Visual Projector -> visual token strip.
  - Lower-left branch: Text Prompt -> Tokenizer -> text token strip.
  - Center-right trunk: Interleaved `[Visual Tokens | Text Tokens]` entering the
    LLM Backbone -> Task Output / Structured Response on the far right.
- **Trainability Encoding**: Explicitly mark frozen encoders (`Frozen` cool
  slate badge) vs. trainable projector / LoRA adapters (`Trainable` warm accent).

## 3. Color Palette & Typography
- **Primary**: `#1D4ED8` (visual modality tokens & encoder), `#0F766E` (text tokens)
- **Accent (Trainable Novelty)**: `#D95D39` highlight for the proposed visual
  compressor / cross-modal projector.
- **Neutral**: `#F8FAFC` LLM container, `#E2E8F0` frozen modules, `#0F172A` ink.
- **Typography**: `Arial` (`Bold` 18px module titles, monospace-like crisp spacing
  for token pills `<img_1> ... <img_M>` and prompt snippets at 16px).

## 4. Core Visual Primitives
- `real-rgb-crop`: Input image overlaid with subtle patch grid lines
- `token-sequence-strip`: Row of color-coded square/pill tokens (blue = vision, teal = text)
- `frozen-trainable-badges`: Minimalist top-right legend (`Frozen` vs `Trainable`)
- `converging-connectors`: Clean elbow arrows merging upper & lower streams into one sequence
- `chat-output-card`: Crisp rounded card on far right showing grounded text/bbox output
