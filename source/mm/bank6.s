; MILADY MADNESS, bank 6: races 4 and 5
.scope mm_bank6
    MM_RACE_BANK 3, 4, 5
mm_map_lo: .byte <(mm_race4_map), <(mm_race5_map)
mm_map_hi: .byte >(mm_race4_map), >(mm_race5_map)
mm_pool_lo: .byte <(mm_race4_tiles), <(mm_race5_tiles)
mm_pool_hi: .byte >(mm_race4_tiles), >(mm_race5_tiles)
mm_first_lo: .byte <(mm_race4_first), <(mm_race5_first)
mm_first_hi: .byte >(mm_race4_first), >(mm_race5_first)
mm_first_swap_lo: .byte <(mm_race4_swaps + 8), <(mm_race5_swaps + 2600)
mm_first_swap_hi: .byte >(mm_race4_swaps + 8), >(mm_race5_swaps + 2600)
    MM_RACE_DATA 4
.include "mm/race4_swaps.s"
    MM_RACE_DATA 5
.include "mm/race5_swaps.s"
.endscope
