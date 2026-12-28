/* SPDX-License-Identifier: GPL-3.0-or-later */
SECTIONS {
  .mac_text ALIGN(4096) : { KEEP(*(.mac_text)) }
  .mac_const ALIGN(4096) : { KEEP(*(.mac_const)) }
  .mac_data ALIGN(4096) : { KEEP(*(.mac_data)) }
} INSERT AFTER .text;
