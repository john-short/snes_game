; ---------------------------------------------------------------------------
; The Codex's sea chart (stage sub-op 18 `chart`): see below. (stub)
; ---------------------------------------------------------------------------
StChart:
 .ai16
 jsl ScrFetchL
 rts

ChartReset:
 php
 AI16
 stz hw_chart
 plp
 rtl
