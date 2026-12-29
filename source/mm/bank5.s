; MILADY MADNESS, bank 5: races 2 and 3
.scope mm_bank5
    MM_RACE_BANK 1, 2, 3
mm_map_lo: .byte <(mm_race2_map), <(mm_race3_map)
mm_map_hi: .byte >(mm_race2_map), >(mm_race3_map)
mm_pool_lo: .byte <(mm_race2_tiles), <(mm_race3_tiles)
mm_pool_hi: .byte >(mm_race2_tiles), >(mm_race3_tiles)
mm_first_lo: .byte <(mm_race2_first), <(mm_race3_first)
mm_first_hi: .byte >(mm_race2_first), >(mm_race3_first)
mm_first_swap_lo: .byte <(mm_race2_swaps + 8), <(mm_race3_swaps + 8)
mm_first_swap_hi: .byte >(mm_race2_swaps + 8), >(mm_race3_swaps + 8)
    MM_RACE_DATA 2
.include "mm/race2_swaps.s"
    MM_RACE_DATA 3
.include "mm/race3_swaps.s"
.endscope
