# Architecture

## Network

The accelerator implements a fully connected `1024 → 1024 → 256 → 7` binary neural network. A 32 × 32 thresholded image becomes a 1024-bit vector. Every stored weight is one bit: `1` represents a positive weight and `0` a negative weight.

For a neuron with `N` inputs:

1. XNOR the input vector and that neuron's weight row.
2. Population-count the `N` matches.
3. Hidden layers output `1` when the count is greater than `N/2`.
4. The output layer chooses the largest of seven scores and emits its one-hot bit.

The hidden-layer majority comparison corresponds to a positive binary dot product because `dot = 2 × popcount − N`.

## Control flow

Each layer has `IDLE`, `THINKING`, and `DONE` states. One output neuron is evaluated per clock cycle. A one-cycle `done` pulse from one layer starts the next. Excluding control overhead, inference needs 1024 + 256 + 7 = 1287 network-clock cycles. At 25 MHz, that core computation is about 51.5 μs; UART transfer of 128 bytes at 115200 baud is slower and therefore dominates end-to-end latency.

## Inputs

`top_BNN.v` has two compile-time interfaces:

- Default hardware mode: `clk`, `rst`, and serial `rx`.
- `SIMULATION` mode: `clk`, `rst`, parallel `in_img[1023:0]`, and `start`.

The hardware Clocking Wizard reduces the Basys 3 100 MHz input to 25 MHz. With `CLKS_PER_BIT=217`, the receiver operates at approximately 115200 baud.

The first received UART byte is stored in `image_buffer[7:0]`. `software/image_to_mem.py` reverses the 128 byte chunks when producing the board payload so that UART inference uses the same pixel ordering as `$readmemb` simulation.

## Outputs

`out_classified[6:0]` is one-hot and follows the class table in the main README. `done` pulses for one network clock when that vector becomes valid. The constraints map the class vector to LED0–LED6 and `done` to LED15.

## Memory files

| File | Rows | Bits per row | Purpose |
|---|---:|---:|---|
| `layer_1_weights.hex` | 1024 | 1024 | Layer 1 weights |
| `layer_2_weights.hex` | 256 | 1024 | Layer 2 weights |
| `layer_3_weights.hex` | 7 | 256 | Layer 3 weights |
| `test_image*.hex` | 1 | 1024 | Simulation inputs |

Files contain `0` and `1` text for `$readmemb`; the historical `.hex` name does not indicate hexadecimal encoding.
