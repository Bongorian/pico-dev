# SPDX-License-Identifier: BSD-3-Clause
# Copyright (c) Juergen Buchmueller, Mike Balfour, Howie Cohen,
# Olivier Galibert, and Aaron Giles.
# The unsigned half of the MAME uPD775x step table and state changes.
# See LICENSES/MAME-uPD775x-BSD-3-Clause.txt.

STEP_MAGNITUDES = (
    (0, 0, 1, 2, 3, 5, 7, 10),
    (0, 1, 2, 3, 4, 6, 8, 13),
    (0, 1, 2, 4, 5, 7, 10, 15),
    (0, 1, 3, 4, 6, 9, 13, 19),
    (0, 2, 3, 5, 8, 11, 15, 23),
    (0, 2, 4, 7, 10, 14, 19, 29),
    (0, 3, 5, 8, 12, 16, 22, 33),
    (1, 4, 7, 10, 15, 20, 29, 43),
    (1, 4, 8, 13, 18, 25, 35, 53),
    (1, 6, 10, 16, 22, 31, 43, 64),
    (2, 7, 12, 19, 27, 37, 51, 76),
    (2, 9, 16, 24, 34, 46, 64, 96),
    (3, 11, 19, 29, 41, 57, 79, 117),
    (4, 13, 24, 36, 50, 69, 96, 143),
    (4, 16, 29, 44, 62, 85, 118, 175),
    (6, 20, 36, 54, 76, 104, 144, 214),
)

STATE_CHANGES = (-1, -1, 0, 0, 1, 2, 2, 3)
