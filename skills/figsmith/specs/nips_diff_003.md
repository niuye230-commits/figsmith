# Spec `nips_diff_003`: Iterative Denoising / Flow-Matching Generative Pipeline

- **Venue / Fit**: NeurIPS / ICLR full text-width (`1440 x 640`, aspect ~2.25:1)
- **Domains**: `machine-learning`, `generative-models`, `diffusion`, `flow-matching`

## 1. Functional Role
Generative trajectory diagram (`pipeline_overview`, `training_protocol`)
visualizing bidirectional forward corruption (`x_0 -> x_t -> x_T`) vs. reverse
conditional denoising / ODE velocity integration (`x_T -> x_0`) with external
conditioning injection (`c`, `t`).

## 2. Layout Skeleton
- **Dual-Track Horizontal Timeline**:
  - Central progression strip showing 4–5 discrete state cards along time axis
    (`x_0` clean data -> `x_t` noisy latent -> `x_T ~ N(0, I)` Gaussian noise).
  - Upper curved or orthogonal dashed track = Forward Corruption `q(x_t | x_{t-1})`.
  - Lower solid emphasized track = Reverse Learned Trajectory `p_theta` / velocity field `v_theta(x_t, t, c)`.
- **Conditioning Hub**: Compact centered module underneath the reverse step
  injecting timestep `t` and prompt/class condition `c` into the denoiser backbone.

## 3. Color Palette & Typography
- **Primary**: `#1E3A8A` (clean data & reverse denoising backbone), `#64748B` (forward noise process)
- **Accent**: `#D97706` (learned denoiser / novel guidance or distillation module)
- **Neutral**: `#FFFFFF` canvas, `#F1F5F9` conditioning zone, `#0F172A` ink.
- **Typography**: `Arial` (`Bold` 18px labels, `Italic` 16–18px trajectory symbols
  `x_0`, `x_t`, `x_T`, `eps_theta` with true subscripts).

## 4. Core Visual Primitives
- `state-progression-strip`: Aligned square thumbnails/latent grids from structured to noisy
- `bidirectional-arcs`: Clean opposing upper (dashed) and lower (solid) trajectory arrows
- `conditioning-injector`: Vertical side-entry arrows carrying `t` and `c` into the denoiser
- `time-axis-bar`: Subtle bottom arrow marking `t = 0` to `t = T`
- `distribution-curve-icon`: Minimalist vector Gaussian bell curve beside `x_T`
