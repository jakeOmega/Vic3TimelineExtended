# Banking panel type sizes: play-test list

A Steam Workshop player found the Banking panel's text too small to read. The
panel went up one step in type (2026-10-13). The owner's pass of 2026-10-17
settled it: rows, values, buttons and notes at 17, subheadings and chart titles
at 20 (the `banking_dash_fontsize_*` templates), and the overview at 16, as six
boxed cells two to a row, each with its icon in an inset box beside three
lines. The owner saw the overview in game in the Banking tab at 100% UI scale
while that pass was made (rows 1 and 2 below held there). The rest passed the
offline gate only (`test_banking_layout.py`'s width budget, the GUI lint).
Check these the next time the game is up. Look at both hosts, the journal entry
and the Budget panel's Banking tab, at 100% UI scale and again at the largest
scale you play at.
