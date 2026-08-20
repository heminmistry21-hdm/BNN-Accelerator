# ==============================================================================
# PHYSICAL PIN MAPPING FOR BNN ACCELERATOR (BASYS 3 - xc7a35tcpg236-1)
# ==============================================================================

# 1. System Clock (100 MHz)
set_property -dict { PACKAGE_PIN W5    IOSTANDARD LVCMOS33 } [get_ports { clk }]
create_clock -add -name sys_clk_pin -period 10.00 -waveform {0 5} [get_ports { clk }]

# 2. Reset Button (Mapped to Center Push Button - BTNC)
set_property -dict { PACKAGE_PIN U18   IOSTANDARD LVCMOS33 } [get_ports { rst }]

# 3. UART USB Receive (RX) Pin (Mapped to the built-in USB-UART bridge)
set_property -dict { PACKAGE_PIN B18   IOSTANDARD LVCMOS33 } [get_ports { rx }]

# 4. Neural Network Status ('done' signal mapped to the far-left LED - LED15)
set_property -dict { PACKAGE_PIN L1    IOSTANDARD LVCMOS33 } [get_ports { done }]

# 5. Neural Network Output (7-bit classification mapped to the 7 rightmost LEDs)
set_property -dict { PACKAGE_PIN U16   IOSTANDARD LVCMOS33 } [get_ports { out_classified[0] }]
set_property -dict { PACKAGE_PIN E19   IOSTANDARD LVCMOS33 } [get_ports { out_classified[1] }]
set_property -dict { PACKAGE_PIN U19   IOSTANDARD LVCMOS33 } [get_ports { out_classified[2] }]
set_property -dict { PACKAGE_PIN V19   IOSTANDARD LVCMOS33 } [get_ports { out_classified[3] }]
set_property -dict { PACKAGE_PIN W18   IOSTANDARD LVCMOS33 } [get_ports { out_classified[4] }]
set_property -dict { PACKAGE_PIN U14   IOSTANDARD LVCMOS33 } [get_ports { out_classified[5] }]
set_property -dict { PACKAGE_PIN V14   IOSTANDARD LVCMOS33 } [get_ports { out_classified[6] }]

# ==============================================================================
# VOLTAGE AND CONFIGURATION SETTINGS
# ==============================================================================
set_property CONFIG_VOLTAGE 3.3 [current_design]
set_property CFGBVS VCCO [current_design]
