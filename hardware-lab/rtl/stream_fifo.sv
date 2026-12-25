module stream_fifo (
  input logic clk, rst, push, pop,
  input logic [7:0] din,
  output logic ready, valid,
  output logic [7:0] dout
);
  logic [7:0] mem [0:3];
  logic [2:0] wr, rd;
  assign valid = wr != rd;
  assign ready = (wr ^ rd) != 3'd4;
  assign dout = mem[rd[1:0]];
  always_ff @(posedge clk) begin
    if (rst) begin
      wr <= '0;
      rd <= '0;
    end else begin
      if (push && ready) begin
        mem[wr[1:0]] <= din;
        wr <= wr + 1'b1;
      end
      if (valid && pop) rd <= rd + 1'b1;
    end
  end
endmodule
