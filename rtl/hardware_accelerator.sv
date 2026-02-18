// hardware_accelerator.sv - Auto-Reset Version
module hardware_accelerator (
    input  logic        clk,
    input  logic        rst_n,
    input  logic        cs,
    input  logic        wen,
    input  logic [31:0] addr,
    input  logic [31:0] wdata,
    output logic [31:0] rdata
);

    // Memory Arrays
    logic [31:0] mat_A [0:15];
    logic [31:0] mat_B [0:15];
    logic [31:0] mat_C [0:15];

    // Control Signals
    logic start;
    logic done;
    
    // Internal Variables
    integer i, j, k;
    logic signed [31:0] sum; 
    
    // State Machine
    typedef enum logic [1:0] {IDLE, CALC, DONE_STATE} state_t;
    state_t state;

    // 1. CPU Write Interface
    always_ff @(posedge clk or negedge rst_n) begin
        if (!rst_n) begin
            start <= 0;
             // Clear Memory on Reset
            for (int x=0; x<16; x++) begin
                mat_A[x] <= 0;
                mat_B[x] <= 0;
                mat_C[x] <= 0; 
            end
        end else begin
            // Auto-clear start bit when machine starts
            if (state == CALC) 
                start <= 0; 
            
            // CPU Write
            else if (cs && wen) begin
                if (addr == 32'h4000_0000) 
                    start <= wdata[0];
                
                else if (addr >= 32'h4000_0010 && addr < 32'h4000_0050)
                    mat_A[(addr - 32'h4000_0010) >> 2] <= wdata;
                
                else if (addr >= 32'h4000_0050 && addr < 32'h4000_0090)
                    mat_B[(addr - 32'h4000_0050) >> 2] <= wdata;
            end
        end
    end

    // 2. CPU Read Interface
    always_comb begin
        rdata = 32'h0;
        if (cs && !wen) begin
            if (addr == 32'h4000_0004)
                rdata = {31'b0, done};
            
            else if (addr >= 32'h4000_0090 && addr < 32'h4000_00D0)
                rdata = mat_C[(addr - 32'h4000_0090) >> 2];
        end
    end

    // 3. Matrix Logic (The Engine)
    always_ff @(posedge clk or negedge rst_n) begin
        if (!rst_n) begin
            state <= IDLE;
            done <= 0;
            i <= 0; j <= 0; k <= 0;
            sum <= 0;
        end else begin
            case (state)
                IDLE: begin
                    done <= 0;
                    if (start) begin
                        state <= CALC;
                        i <= 0; j <= 0; k <= 0;
                        sum <= 0;
                    end
                end

                CALC: begin
                    if (k == 0) sum = 0;
                    
                    sum = sum + ($signed(mat_A[i*4 + k]) * $signed(mat_B[k*4 + j]));

                    if (k == 3) begin
                        mat_C[i*4 + j] <= sum;
                        k <= 0;
                        if (j == 3) begin
                            j <= 0;
                            if (i == 3) state <= DONE_STATE;
                            else i <= i + 1;
                        end else j <= j + 1;
                    end else k <= k + 1;
                end

                DONE_STATE: begin
                    done <= 1;
                    state <= IDLE; // Automatically go back to ready!
                end
            endcase
        end
    end

endmodule
