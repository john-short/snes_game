# Draft scripts (not compiled)

scriptc reads only `assets/scripts/*.evt`, so files here never reach the ROM.
They are written ahead of the build. When a chapter's maps exist, move its file
up one level, fix coordinates and actor slots, and replace the ops marked NEW
with the real ones (or build them). Design for these drafts: docs/CH8_ENDING.md.

- `ch8.evt`: Chapter 8, the Deep Clock (escapement to the crown).
- `ending.evt`: the heart, the Warden's battle text, the ending, the epilogue.
- `credits.txt`: the credits roll data (format in its header; DESIGN.md 6b rules).
