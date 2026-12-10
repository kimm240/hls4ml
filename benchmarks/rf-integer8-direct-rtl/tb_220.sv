`timescale 1ns/1ps
module tb;
    logic clk=0, rst=1, in_we=0, start=0;
    logic [7:0] in_addr=0;
    logic signed [7:0] in_data=0;
    logic done;
    logic [3:0] out_addr=0;
    logic signed [31:0] out_data;
    integer fd, expected_fd, rc, v, sample, i, expected[0:10], cycles;
    rf_integer8_rtl dut(.*);
    always #5 clk = ~clk;
    initial begin
        fd=$fopen("inputs.txt", "r");
        expected_fd=$fopen("expected.txt", "r");
        if (!fd || !expected_fd) $fatal(1, "fixture file missing");
        repeat (4) @(negedge clk);
        rst=0;
        for (sample=0; sample<220; sample=sample+1) begin
            for (i=0; i<256; i=i+1) begin
                rc=$fscanf(fd, "%d", v);
                if (rc!=1) $fatal(1, "missing input sample=%0d index=%0d", sample, i);
                @(negedge clk); in_we=1; in_addr=i; in_data=v;
            end
            for (i=0; i<11; i=i+1) begin
                rc=$fscanf(expected_fd, "%d", expected[i]);
                if (rc!=1) $fatal(1, "missing reference sample=%0d index=%0d", sample, i);
            end
            @(negedge clk); in_we=0; start=1;
            @(negedge clk); start=0; cycles=0;
            while (!done && cycles < 3000000) begin @(negedge clk); cycles=cycles+1; end
            if (!done) $fatal(1, "watchdog sample=%0d cycles=%0d", sample, cycles);
            for (i=0; i<11; i=i+1) begin
                out_addr=i; #1;
                if ($signed(out_data) !== expected[i])
                    $fatal(1, "mismatch sample=%0d output=%0d got=%0d expected=%0d", sample, i, $signed(out_data), expected[i]);
            end
            $display("sample=%0d cycles=%0d outputs=11 matched",sample,cycles);
        end
        $fclose(fd); $fclose(expected_fd);
        $display("TEST_PASS 220 inputs, 2420 integer outputs match validated native reference");
        $finish;
    end
endmodule
