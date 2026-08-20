# Contributing

Issues and pull requests are welcome. Keep changes focused and include evidence appropriate to the layer being changed:

- Python changes: compile the source and validate exported memory dimensions.
- RTL changes: run both population-count and full-network testbenches.
- Hardware changes: state the FPGA part and Vivado version, and attach timing, utilization, and DRC summaries.
- Accuracy changes: state the dataset split, sample count, random seed, and confusion matrix.

Do not commit raw third-party datasets, Vivado build directories, virtual environments, credentials, or machine-specific absolute paths.
