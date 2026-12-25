module tb;
  logic clk=0, rst, push, ready, valid, pop;
  logic [7:0] din, dout;
  stream_fifo dut(.*);
  always #5 clk = !clk;
  byte unsigned q[$];
  bit held;
  int sends=0, receives=0, stalls=0;
  initial begin
    rst=1; push=0; pop=0; din=0;
    for(int i=0;i<1030;i++) begin
      @(negedge clk);
      rst=(i==500);
      if(rst || !held) begin
        push=!rst && i<1020 && (i<10 || $urandom_range(1)==1);
        din=8'(i);
      end
      pop=i>=1020 || (i>=10 && $urandom_range(1)==1);
      @(posedge clk);
      held=!rst && push && !ready;
      if(rst) q.delete();
      else begin
        if(ready !== (q.size()<4) || valid !== (q.size()!=0)) $fatal(1,"flags cycle %0d",i);
        if(valid && dout !== q[0]) $fatal(1,"payload cycle %0d",i);
        if(valid && !pop) stalls++;
        if(valid && pop) begin void'(q.pop_front()); receives++; end
        if(push && ready) begin q.push_back(din); sends++; end
      end
    end
    if(q.size()!=0 || receives<250 || stalls<10) $fatal;
    $display("PASS sends=%0d receives=%0d stalls=%0d",sends,receives,stalls);
    $finish;
  end
endmodule
