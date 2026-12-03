# XCU55N (Varium C1100) Bring-up Workspace

**WARNING! This project is not fully long-term production tested and comes
without warranty of any kind, use at your own risk!**

### Overview

This repository collects everything needed to work with the AMD/Xilinx
**Varium C1100** accelerator card using the **traditional Vivado RTL flow**,
without access to the vendor's restricted "lounge" download area, plus a
matching custom heatsink design.

The C1100 is a blockchain-oriented sibling of the Alveo U55C. It carries a
`XCU55N-FSVH2892-2L-E` (ordering part `XCU55N-L2SVH2892E`), an SSI multi-SLR
Virtex UltraScale+ device with on-package HBM attached to SLR0 — 8 GB total
(two 4 GB HBM stacks) at 460 GB/s, versus the U55C's 16 GB. Per DS1003 it
provides 872K LUTs, 5,952 DSP slices, 640 UltraRAM blocks and 24 GTY
transceivers, and its PCIE4C integrated block supports Gen3 x16, Gen4 x8
(compatibility mode), dual Gen4 x8 with host bifurcation, or CCIX. The card
was sold through
restricted channels: its development platform files, master XDC, and UG1526
guide live behind a member-only lounge that requires a corporate email, is
reportedly granted only to confirmed card owners, and has no meaningful
approval SLA. AMD forum threads asking for access routinely went unanswered.

This project works around that by using publicly recoverable material:

1. The official master XDC, preserved in the Apache-2.0 licensed
   [stonux/C1100hww](https://github.com/stonux/C1100hww) project
   (see also its
   [Hackster page](https://www.hackster.io/stonux/hardware-wrapper-for-xilinx-varium-c1100-a578a5)).
2. The Alveo U50 XDC-based flow described in **UG1371**, which is the same
   method UG1526 prescribes for the C1100.
3. Publicly downloadable XRT and deployment platform packages (direct links
   verified to require no authentication).

### Key Facts

| Item | Value |
|---|---|
| FPGA part | `XCU55N-FSVH2892-2L-E` — not listed in the Vivado parts/boards GUI; must be specified via TCL |
| Tool version | Vivado / Vitis **2021.2** only; the C1100 platform never received updates beyond the 2021.2 line |
| Board files | None exist, even inside the lounge — the official flow is XDC-based project creation (per UG1526 / UG1371) |
| Memory | 8 GB HBM on-package (2×4 GB stacks, 460 GB/s), attached to SLR0 |
| Config flash | QSPI, programmed with a `write_cfgmem` MCS; XRT is *not* required for standalone designs |
| JTAG access | Onboard **micro-USB connector for JTAG programming** (UG1525); a maintenance port (JTAG/UART/PMBus/reset, UG1377) is also present |
| Host comms | PCIe Gen3 x16 (or dual Gen4 x8 / CCIX) via XDMA; only needed if the design talks to the host — requires XRT + deployment platform package |
| Power | 75 W max electrical load (TDP 70 W); slot-powered up to 75 W, 6-pin AUX → 150 W, 8-pin AUX → 225 W available (card consumes ≤150 W); HBM performance unaffected by power source |
| Reference card | Alveo U55C documentation applies broadly (same board family; differs in HBM capacity 16 GB vs 8 GB and power envelope) |

### Repository Layout

```text
README.md                        # This file
constraints/
├── c1100_master.xdc             # Official master XDC v1.00 (1365 lines):
│                                #   SYSCLK2/3 100 MHz, PCIe x16 lanes +
│                                #   refclks, 2x QSFP28 (incl. LEDs), NS1/NS2,
│                                #   SYNCE_CLK, PPS, SMBus; 579 commented +
│                                #   161 active pin assignments, 12 clocks
└── c1100_bitstream.xdc          # Bitstream/config constraints MISSING from
                                 #   the master XDC (SPIx4, compression, ...).
                                 #   MUST load AFTER c1100_master.xdc
ref/
└── C1100hww.tar.bz2             # Pristine archive of the source project
                                 #   (git-ignored, kept locally)
heatsink/                        # Custom heatsink design (see heatsink/README.md)
├── heatsink.py                  # CadQuery main model + deliverable export
├── scripts/thermal_*.py         # Fan-fin-thermal-resistance solvers
└── release/                     # Ordered deliverables: fin-less 6061-T6
                                 #   plate STEP + 2.0 mm copper boss DXF
```

### Usage (Standalone RTL Design)

1. Create the project with TCL (the part does not appear in the GUI):

   ```tcl
   create_project c1100_top ./vivado -part XCU55N-FSVH2892-2L-E
   add_files -fileset constrs_1 -norecurse constraints/c1100_master.xdc
   add_files -fileset constrs_1 -norecurse constraints/c1100_bitstream.xdc
   ```

   Keep `c1100_bitstream.xdc` ordered **after** `c1100_master.xdc` in the
   constraint set (see Known Issues #1).

2. Trim `c1100_master.xdc` to the interfaces your design actually uses and
   rename ports to match your top level.

3. Generate the MCS image:

   ```tcl
   write_cfgmem -format MCS -interface SPIx4 -size 256 \
       -loadbit "up 0x0 top.bit" -file top.mcs
   ```

4. Program over the card's onboard micro-USB JTAG connector: Vivado
   Hardware Manager → Add Configuration Memory Device → program the MCS.
   The QSPI part number should be read back from the card to confirm (the
   U55C uses a 256 MB MT25Q; the C1100 is expected to match).

For host-attached designs, additionally configure the XDMA/UltraScale+
PCIe core (pinout and refclks are already in the master XDC) and install
XRT plus the deployment platform package on the host.

### Public Downloads (no authentication, verified 2026-12)

`xilinx.com/bin/public/openDownload?filename=...` URLs 301-redirect to
`download.amd.com/opendownload/xlnx/...` and download anonymously:

- XRT 2021.2 (Ubuntu 20.04):
  `xrt_202120.2.12.427_20.04-amd64-xrt.deb`
  (also available: 18.04, 16.04, RHEL/CentOS 7.8/8.1 RPMs)
- Deployment Target Platform (Ubuntu):
  `xilinx-u55n-gen3x4-xdma-all_2-3349913.deb.tar.gz`
- Deployment Target Platform (RHEL/CentOS):
  `xilinx-u55n-gen3x4-xdma-noarch_2-3349913.rpm.tar.gz`

The Development Target Platform (`xilinx-u55n-...-dev-...`) is served from
`account.amd.com` behind login + export-compliance review and is **not
required** for the traditional flow.

### Known Issues & Pitfalls

1. **MCS `SPI_BUSWIDTH` error** — `ERROR: [Writecfgmem 68-20] SPI_BUSWIDTH
   property is set to "1" on bitfile`. U55C/C1100 specific: if the bitstream
   configuration is not effective in the *last* loaded XDC, write_cfgmem
   ignores it. Keep `c1100_bitstream.xdc` last in the fileset. (AMD forum
   thread `0D52E000071r9Q2SAI`, never officially fixed.)
2. **`libtinfo.so.5` missing** on Ubuntu 22.04+ with Vivado 2021.2
   (AR 76585) — install `libtinfo5` or symlink.
3. **XCU55N absent from the parts list** — expected behavior, not a broken
   install. Specify the part via TCL.
4. **Power connector** (AR 72298) — the auxiliary 8-pin is **PCIe (6+2)**,
   not CPU EPS12V/ATX12V. The keying differs but can be forced; forcing it
   destroys the card. Use only cables labeled PCIe/VGA.
5. **OS ceiling** — 2021.2 officially supports up to Ubuntu 20.04 / RHEL 8.

### References

1. DS1003 — *Varium C1100 Compute Adaptor Data Sheet* (card specs: HBM,
   PCIe, power, thermal)
2. UG1525 — *Varium C1100 Compute Adaptor Installation Guide* (board
   interfaces incl. micro-USB JTAG, QSPI flash programming)
3. UG1371 — *Alveo U50 Data Center Accelerator Card User Guide* (XDC-based
   project flow, applies to C1100 per UG1526)
4. UG1526 — *Varium C1100 Acceleration Deployment Guide* (lounge-restricted)
5. UG1377 — *Alveo Programming Cable User Guide* (maintenance port)
6. AR 72298 — *Do not use EPS12V/ATX12V in place of PCIe auxiliary power*
7. AR 76498 — *Vitis 2021.x Known Issues* (confirms C1100 support = 2021.2)
8. stonux/C1100hww on GitHub / Hackster — source of the master XDC
9. Alveo U55C documentation — hardware reference for the shared board design

### TODO

1. Minimal blinky project skeleton validated through implementation
2. QSPI flash part identification on real hardware
3. XDMA host-attach flow notes (if/when needed)

### License

The master XDC carries the original Xilinx copyright header (Apache-2.0).
The rest of this repository follows the license of the corresponding
sub-project (`heatsink/` retains its own terms).
