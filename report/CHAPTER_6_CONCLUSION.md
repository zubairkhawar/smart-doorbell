# Chapter 6 — Conclusion & Future Work

**Word budget:** 250–300 words. **LO:** LO1, LO2, LO3.

## Purpose
Summarise the project's contribution. Be honest about limitations. Propose
concrete, realistic future work.

## Argument map

### §6.1 Summary of findings (~110 words)
- Restate the thesis in one sentence.
- Summarise what you built (one sentence).
- Summarise the benchmark headline result (one sentence with a number).
- Summarise the bias finding (one sentence with a delta value).
- Summarise the ethics contribution (one sentence).

### §6.2 Limitations (~80 words)
- Small package dataset limits generalisation.
- No adversarial robustness testing.
- Simulated edge (laptop CPU) rather than actual Jetson / Coral hardware.
- Sustainability claims are back-of-envelope, not full LCA.
- Bias analysis limited by the size of the stratified test set.

### §6.3 Future work (~90 words)
- **Adversarial patches:** test whether printed patches can fool the doorbell (Thys 2019-style setup).
- **Federated learning:** on-device fine-tuning without ever uploading images.
- **Matter / HomeKit integration:** produce a shipping IoT device.
- **Larger, curated package dataset:** address the current bottleneck.
- **Full LCA:** measure actual energy on a real edge device with `powermetrics` or a USB power meter.
- **Adversarial fairness auditing:** worst-case demographic-group performance rather than average.

## Common pitfalls
- ❌ Introducing new content that should have been in earlier chapters.
- ❌ Vague future-work ("more data", "better models") — be specific.
- ❌ Not restating the thesis explicitly.
- ❌ Word-count overshoot — this chapter has the tightest budget.

## Self-review checklist
- [ ] Word count 250–300 (strict).
- [ ] Thesis restated.
- [ ] Every headline result referenced with a number.
- [ ] Limitations are honest (not "the model was very accurate").
- [ ] Future work items are concrete (name a method, a dataset, or a tool).
