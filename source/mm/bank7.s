; MILADY MADNESS, bank 7: race 6
.scope mm_bank7
    MM_RACE_BANK 5, 6, 6
mm_map_lo: .byte <(mm_race6_map)
mm_map_hi: .byte >(mm_race6_map)
mm_pool_lo: .byte <(mm_race6_tiles)
mm_pool_hi: .byte >(mm_race6_tiles)
mm_first_lo: .byte <(mm_race6_first)
mm_first_hi: .byte >(mm_race6_first)
mm_first_swap_lo: .byte <(mm_race6_swaps + 8)
mm_first_swap_hi: .byte >(mm_race6_swaps + 8)
    MM_RACE_DATA 6
.include "mm/race6_swaps.s"
.endscope
