; Small lookup tables used with abs,y addressing from any bank (DBR = $80).
DirDX: .dw 0, 0, -1, 1
DirDY: .dw 1, -1, 0, 0
DirFrame: .dw 0, 3, 6, 6
StepFrames: .db 1, 0, 2, 0
FlagBits: .db $01, $02, $04, $08, $10, $20, $40, $80
