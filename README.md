# FPGA Binary Neural Network Accelerator for PCB Defect Classification

[![Verilog](https://img.shields.io/badge/HDL-Verilog-5C2D91)](hardware/rtl)
[![FPGA](https://img.shields.io/badge/FPGA-Basys%203-1F6FEB)](hardware/constraints/basys3.xdc)
[![Python](https://img.shields.io/badge/training-PyTorch-EE4C2C)](software)
[![License: MIT](https://img.shields.io/badge/license-MIT-green.svg)](LICENSE)

An end-to-end binary neural network (BNN) project that takes PCB imagery from annotated data to a synthesizable FPGA classifier. The workflow creates 32 × 32 grayscale patches, trains a three-layer binarized multilayer perceptron in PyTorch, exports one-bit weights, and performs XNOR–popcount inference in Verilog.

The prototype was developed in AMD Vivado and tested through behavioral simulation and an FPGA implementation workflow targeting the Digilent Basys 3. The current proof-of-concept weights produced approximately **60% observed classification accuracy** in the author's tests. That figure is run- and dataset-specific, not a benchmark claim; retraining, class balancing, threshold calibration, and batch-normalization folding are the clearest paths to improvement.

![Vivado synthesized schematic](docs/images/synthesized-schematic.png)

## Highlights

- Complete path from annotated PCB images to FPGA-ready binary memories
- Three fully connected BNN layers: **1024 → 1024 → 256 → 7**
- Multiplication-free XNOR and population-count datapath
- One-neuron-per-cycle layer controllers with `start`/`done` handshaking
- Seven-class one-hot result on board LEDs
- 32 × 32 images delivered through the Basys 3 USB-UART bridge
- Reproducible Vivado project-generation, simulation, and bitstream scripts
- Self-checking RTL testbenches and automated memory-shape validation

## System overview

```mermaid
flowchart LR
    A[Annotated PCB images] --> B[32 x 32 patch extraction]
    B --> C[PyTorch BNN training]
    C --> D[1-bit weight export]
    D --> E[Verilog memory initialization]
    F[32 x 32 test image] --> G[1024-bit binary input]
    G --> H[UART buffer or testbench]
    E --> I[Layer 1<br/>1024 to 1024]
    H --> I
    I --> J[Layer 2<br/>1024 to 256]
    J --> K[Layer 3 argmax<br/>256 to 7]
    K --> L[7-bit one-hot LEDs]
```

For each neuron, the RTL computes `XNOR(input, weights)`, counts the matching bits, and applies a majority threshold. The final layer compares seven popcount scores and emits a one-hot class vector.

| Bit | Class |
|---:|---|
| 0 | clean |
| 1 | missing hole |
| 2 | mouse bite |
| 3 | open circuit |
| 4 | short |
| 5 | spur |
| 6 | spurious copper |

## Repository layout

```text
.
├── hardware/
│   ├── rtl/             # Top level, BNN layers, UART RX, popcount helper
│   ├── tb/              # Behavioral testbenches
│   ├── constraints/     # Basys 3 clock, UART, reset, and LED pins
│   ├── mem/             # Exported weights and sample test images
│   └── scripts/         # Vivado project, simulation, and bitstream Tcl
├── software/
│   ├── bnn_accel/       # Dataset, model, and export library
│   ├── notebooks/       # Exploratory dataset notebook
│   ├── preprocess_dataset.py
│   ├── train_and_export.py
│   ├── image_to_mem.py
│   └── send_image_uart.py
├── data/                # Dataset placement instructions (data not committed)
├── docs/                # Architecture, reproduction notes, and screenshots
└── .github/workflows/   # Source and simulation checks
```

The multi-gigabyte source dataset, generated Vivado caches/runs, and local Python environments are intentionally excluded. They are either third-party data or reproducible build output.

## Quick start: run the supplied RTL test

### Vivado simulator

Use Vivado 2025.2 or a compatible release from the repository root:

```bash
vivado -mode batch -source hardware/scripts/run_simulation.tcl
```

The testbench loads `hardware/mem/test_image.hex`, runs all three layers, and rejects zero or non-one-hot output.

![Vivado behavioral simulation](docs/images/behavioral-simulation.png)

The screenshot records a successful development simulation and its `done` pulse/7-bit result. The current cleaned RTL uses argmax one-hot output, so its exact waveform value can differ from this earlier captured run.

### Icarus Verilog

From `hardware/mem`:

```bash
iverilog -g2012 -DSIMULATION -s tb_BNN -o bnn_sim \
  ../rtl/top_BNN.v ../rtl/mvtu.v ../rtl/uart_rx.v ../rtl/pop.v ../tb/tb_BNN.v
vvp bnn_sim
```

## Rebuild the Basys 3 project

The Tcl flow avoids committing machine-specific Vivado project databases:

```bash
vivado -mode batch -source hardware/scripts/create_project.tcl
vivado -mode batch -source hardware/scripts/build_bitstream.tcl
```

The project targets `xc7a35tcpg236-1`, creates a 100 MHz → 25 MHz Clocking Wizard, adds the RTL/memory/constraint sources, and writes the final bitstream to `build/top_BNN_basys3.bit` after a successful implementation.

Open the generated GUI project at `build/vivado/bnn_accelerator.xpr` if you prefer the graphical workflow. Review timing, utilization, DRC, and pin assignments before programming hardware; a bitstream is deliberately not committed because it is device- and build-specific.

## Train and export new weights

Create a virtual environment and install the Python dependencies:

```bash
python -m venv .venv
# Windows: .venv\Scripts\activate
# Linux/macOS: source .venv/bin/activate
pip install -r software/requirements.txt
```

Place the annotated source data as described in [data/README.md](data/README.md), then run:

```bash
python software/preprocess_dataset.py data/raw data/patches --seed 42
python software/train_and_export.py data/patches --output artifacts --epochs 30
python software/validate_mem_files.py artifacts/hardware_mem
```

Copy the three validated `layer_*_weights.hex` files from `artifacts/hardware_mem/` to `hardware/mem/`, rerun simulation, and rebuild the bitstream. Despite the `.hex` extension retained from the original project, each row is a binary string consumed with Verilog `$readmemb`.

## Test a custom image on the board

Generate both a simulator memory and a correctly ordered 128-byte UART payload:

```bash
python software/image_to_mem.py path/to/32x32.png \
  --mem hardware/mem/test_image.hex --uart-bin artifacts/test_image.bin
```

After programming the FPGA, send the image directly over the USB-UART connection:

```bash
python software/send_image_uart.py COM3 path/to/32x32.png
```

Use the appropriate port for your operating system. The default link is **115200 baud, 8 data bits, no parity, 1 stop bit**. Press the center button to reset if needed; when 128 bytes have arrived, inference starts automatically. `done` is mapped to LED15 and the seven class bits are mapped to LED0–LED6.

## Current results and limitations

- Reported proof-of-concept classification accuracy: approximately **60%**.
- The original experiment did not retain a fixed evaluation manifest or confusion matrix, so the result should be reproduced before comparison with other models.
- The supplied weight files preserve the trained prototype; their software training used batch normalization, while the current RTL uses fixed majority thresholds. Folding batch normalization into per-neuron thresholds should improve software/hardware agreement.
- The fully parallel 1024-bit XNOR/popcount expression can consume substantial LUT resources. Folding the datapath across fewer processing elements is the main route to a smaller accelerator.
- Input is binary grayscale only. More expressive quantization or convolutional layers may improve accuracy at additional hardware cost.

See [docs/ARCHITECTURE.md](docs/ARCHITECTURE.md) for interface and timing details and [docs/REPRODUCIBILITY.md](docs/REPRODUCIBILITY.md) for a verification checklist.

## Roadmap

- Fold BatchNorm parameters into trained per-neuron thresholds
- Add stratified train/validation/test manifests and a confusion matrix
- Parameterize processing-element folding to trade throughput for FPGA area
- Add UART transmit support for returning the numeric class to a host
- Capture post-route utilization, power, timing, and on-board test results from a clean Basys 3 build

## License

Source code is released under the [MIT License](LICENSE). The PCB dataset is not included and remains subject to its own license.

## Author

Developed by **Hemin** as an FPGA/ML co-design project.
