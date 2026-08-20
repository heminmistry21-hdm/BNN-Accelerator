# Reproducibility checklist

Use this checklist when publishing a measured result or release:

1. Record the dataset source, version, and license without committing third-party data.
2. Keep a deterministic train/validation/test manifest and random seed.
3. Save `training_metadata.json`, the PyTorch checkpoint, and all three exported memories together.
4. Validate memory row counts and widths with `software/validate_mem_files.py`.
5. Run the behavioral testbench after replacing memories.
6. Confirm software and RTL predictions on the same set of binary images.
7. Build for `xc7a35tcpg236-1`; archive Vivado version, synthesis/implementation reports, and the bitstream in a GitHub Release.
8. Check timing closure, DRC, utilization, and power estimates before programming.
9. Report accuracy with the evaluation sample count and confusion matrix.
10. Label results as simulation-only or verified on physical hardware.

The approximately 60% value in the project README is an observed prototype result supplied by the author. A fixed evaluation manifest and confusion matrix were not preserved with the source material, so it is intentionally presented as provisional.
