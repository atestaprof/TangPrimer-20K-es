module blink (
    input  wire clk,   // Reloj de 27 MHz (módulo Core)
    input  wire rst_n, // Botón de reinicio activo en bajo
    output reg  led    // LED indicador en la Dock
);

    // 27,000,000 Hz / 2 = 13,500,000 ciclos (~0.5 s)
    localparam integer MAX_COUNT = 24'd13_500_000;

    reg [23:0] counter;

    always @(posedge clk or negedge rst_n) begin
        if (!rst_n) begin
            counter <= 24'd0;
            led     <= 1'b1; // Apagado (activo en bajo)
        end else if (counter == MAX_COUNT - 1) begin
            counter <= 24'd0;
            led     <= ~led;
        end else begin
            counter <= counter + 24'd1;
        end
    end

endmodule
