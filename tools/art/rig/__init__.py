"""Rigged vector characters reduced to pixel art (docs/PIPELINES.md "Rig tool").

skeleton  bones with fixed lengths, poses (rotations, IK targets)
render    8x cel rendering (tubes, ellipsoids, lit planes) into an index map
reduce    S x S blocks -> output pixels (majority / average-snap)
cleanup   orphans, selective outline, jaggies, feature stamps, hand edits
edits     per-frame hand-edit files; edit.py dumps and diffs frames
sheet     process sheets: hi-res, reduced, cleaned, final
armature  3D head landmark armatures (wolfhead, humanhead) for turned heads
"""
