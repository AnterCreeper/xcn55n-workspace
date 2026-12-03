############################################################################
# Varium C1100 bitstream / configuration constraints
#
# NOT part of the master XDC - must be added manually.
#
# IMPORTANT (adaptivesupport.amd.com thread 0D52E000071r9Q2SAI):
# On U55C / C1100, if the bitstream configuration is not effective in the
# LAST loaded XDC of the constraint set, write_cfgmem fails with:
#   ERROR: [Writecfgmem 68-20] SPI_BUSWIDTH property is set to "1" on bitfile
# Therefore keep this file ordered AFTER c1100_master.xdc in the fileset,
# and make sure no other XDC overrides these properties.
############################################################################

set_property BITSTREAM.CONFIG.SPI_BUSWIDTH 4        [current_design]
set_property CONFIG_MODE SPIx4                      [current_design]
set_property BITSTREAM.CONFIG.SPI_32BIT_ADDR YES    [current_design]
set_property BITSTREAM.CONFIG.CONFIGRATE 85         [current_design]
set_property BITSTREAM.GENERAL.COMPRESS TRUE        [current_design]
set_property BITSTREAM.CONFIG.UNUSEDPINS Pullup     [current_design]
