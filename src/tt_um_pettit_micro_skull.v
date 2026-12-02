/*
 * Copyright (c) 2026 Ken Pettit
 * SPDX-License-Identifier: Apache-2.0
 *
 * tt_um_pettit_micro_skull - skulls drifting across a VGA display, for the Tiny
 * Tapeout micro tile (151.20 x 66.64 um of gf180mcu; clk, rst_n, ui_in and
 * uo_out only).
 *
 * 640x480 at 60 Hz from a 25.175 MHz clock (25 MHz works on most monitors),
 * white on black, on the TinyVGA Pmod pinout.
 *
 * The picture is a 48x48 skull shown at 4x (192 x 192 pixels).  It is
 * symmetric, so only its half is stored (skull_rom: 24 columns by 48 rows,
 * as logic), and it repeats every 256 pixels and every 256 lines: a pair of
 * 8-bit counters, sx and sy, that wrap by themselves.  A line is
 * 3 x 256 + 32 clocks and a frame 2 x 256 + 13 lines, so the counters wait in
 * the blanking for what is left over, and a little more or less than that
 * moves the picture: once a frame sx waits one clock more (a pixel to the
 * right) or one less (to the left), and sy one line less (a line up) or one
 * more (down).
 */

`default_nettype none

module tt_um_pettit_micro_skull (
    input  wire [7:0] ui_in,    // Dedicated inputs
    output wire [7:0] uo_out,   // Dedicated outputs
    input  wire       clk,      // clock
    input  wire       rst_n     // reset_n - low to reset
);

  wire left   = ui_in[0];     // move to the left (low: to the right)
  wire down   = ui_in[1];     // move down (low: up)
  wire stop_x = ui_in[2];     // no movement left or right
  wire stop_y = ui_in[3];     // no movement up or down
  wire invert = ui_in[4];     // black skulls on white

  // ---------------------------------------------------------------- timing
  // H: 640 visible, 16 front porch, 96 sync, 48 back porch = 800
  // V: 480 visible, 10 front porch,  2 sync, 33 back porch = 525
  reg [9:0] hc, vc;
  reg [7:0] sx, sy;           // where in the 256 x 256 picture

  wire h_31  = &hc[4:0];
  wire h_end = (hc[9:5] == 5'b11000) & h_31;      // 799
  wire v_end = (vc == 10'd524);
  wire vs_n  = ~(vc[9:1] == 9'd245);              // lines 490, 491

  // sx waits for clocks 640..671 of every line, and once a frame for one
  // clock more (the last of the frame) or one less (not for 671 of the last line)
  wire h_wait = ((hc[9:5] == 5'b10100) & ~(left & ~stop_x & h_31 & v_end)) |
                (h_end & v_end & ~left & ~stop_x);
  // sy waits for lines 512..523: one less than what is left over.  Going
  // down it waits for the two lines of the vertical sync as well: one more.
  // Stopped, it waits for line 524 too: exactly what is left over.
  wire v_wait = (vc[9] & ~(v_end & ~stop_y)) | (down & ~stop_y & ~vs_n);

  always @(posedge clk) begin
    if (!rst_n) begin
      hc <= 10'd0;
      vc <= 10'd0;
      sx <= 8'd0;
      sy <= 8'd0;
    end else begin
      hc <= h_end ? 10'd0 : hc + 10'd1;
      if (h_end) vc <= v_end ? 10'd0 : vc + 10'd1;
      if (!h_wait) sx <= sx + 8'd1;
      if (h_end & !v_wait) sy <= sy + 8'd1;
    end
  end

  wire hs_n   = ~((hc[9:4] >= 6'd41) && (hc[9:4] < 6'd47));   // 656 .. 751
  wire active = ~(hc[9] & (hc[8] | hc[7])) &                  // hc < 640
                ~(vc[9] | (&vc[8:5]));                        // vc < 480

  // --------------------------------------------------------------- picture
  // 64 columns of 4 pixels: the middle 48 are the skull, mirrored about
  // their centre, so u counts the columns from the centre line out
  wire [4:0] u = sx[7] ? sx[6:2] : ~sx[6:2];
  wire       in_pic = ~&u[4:3] & ~&sy[7:6];                   // u < 24, row < 48
  wire       bone;

  skull_rom rom (
      .u   (u),
      .v   (sy[7:2]),
      .bone(bone)
  );

  wire white = active & ((in_pic & bone) ^ invert);

  // ---------------------------------------------------------------- output
  // TinyVGA Pmod: uo[0]=R1 [1]=G1 [2]=B1 [3]=VS [4]=R0 [5]=G0 [6]=B0 [7]=HS
  reg hs_r, vs_r, w_r;
  always @(posedge clk) begin
    hs_r <= hs_n;
    vs_r <= vs_n;
    w_r  <= white;
  end
  assign uo_out = {hs_r, w_r, w_r, w_r, vs_r, w_r, w_r, w_r};

  wire _unused = &{ui_in[7:5], 1'b0};

endmodule
