; MILADY MADNESS, bank 4: everything new that did not fit the old cartridge.
export_mm_race_row:   jmp mm_race_row
export_mm_race_tiles: jmp mm_race_tiles
export_mm_title:      jmp mm_title
export_mm_title_ppu:  jmp mm_title_ppu
export_mm_walk:       jmp mm_walk

; Copies map row zp_name_key of race 1 into the scroll buffer.
mm_race_row:
    lda zp_name_key
    ldx #0
    stx zp_src_hi
    .repeat 5
    asl a
    rol zp_src_hi
    .endrepeat
    clc
    adc #<mm_race1_map
    sta zp_src_lo
    lda zp_src_hi
    adc #>mm_race1_map
    sta zp_src_hi
    ldy #31
@tile:
    lda (zp_src_lo),y
    sta ram_scroll_row,y
    dey
    bpl @tile
    rts

; Sends all 256 background tiles of race 1. Only while the picture is off.
mm_race_tiles:
    lda #<mm_race1_tiles
    ldx #>mm_race1_tiles
mm_send_tiles:
    sta zp_src_lo
    stx zp_src_hi
    lda #0
    sta PPUADDR
    sta PPUADDR
    tay
    ldx #16
mm_send_pages:
    lda (zp_src_lo),y
    sta PPUDATA
    iny
    bne mm_send_pages
    inc zp_src_hi
    dex
    bne mm_send_pages
    rts

; Title: the new picture over rows 2 to 17, with its colours. Only while the picture is off.
.macro mm_copy src, dest, count
    .local next
    lda #<(src)
    sta zp_src_lo
    lda #>(src)
    sta zp_src_hi
    lda #>(dest)
    sta PPUADDR
    lda #<(dest)
    sta PPUADDR
    ldy #<(-(count))
    ldx #>((count) + 255)
    jsr mm_copy_run
.endmacro
mm_title:
    mm_copy mm_title_tiles_a - 0, $0270, $700
    mm_copy mm_title_tiles_b, $0A00, $600
    mm_copy mm_title_map, $2040, $200
    mm_copy mm_title_colours - $C0, $23C0, $40
    mm_copy mm_title_palette - $F0, $3F00, $10
    mm_copy mm_walkers - $40, $1010, $3C0
    mm_copy mm_walk_palette - $F0, $3F10, $10
    lda #0
    sta mm_t
    sta mm_t + 1
    sta mm_beat
    sta mm_bar
    rts

; Title clock, in the row buffer only races use.
mm_t    = ram_scroll_row
mm_beat = ram_scroll_row + 2
mm_bar  = ram_scroll_row + 3
mm_x    = ram_scroll_row + 4  ; left edge, low and high
mm_y    = ram_scroll_row + 6
mm_who  = ram_scroll_row + 7
mm_step = ram_scroll_row + 8
mm_tile = ram_scroll_row + 9
mm_attr = ram_scroll_row + 10
mm_cols = ram_scroll_row + 11
mm_rows = ram_scroll_row + 12
mm_cx   = ram_scroll_row + 13
mm_cy   = ram_scroll_row + 15
mm_shut = ram_scroll_row + 16
mm_go   = ram_scroll_row + 17 ; how far they have walked
MM_DROP = 448                 ; four bars of music box, then the beat

; Picture side, inside the blank: the thank-you when they pose, a new sky colour every bar.
mm_title_ppu:
    lda mm_t + 1
    cmp #>MM_DROP
    bne @sky
    lda mm_t
    cmp #<MM_DROP
    bne @sky
    ldx #0
@line:
    lda mm_names,x
    beq @sky
    sta PPUADDR
    inx
    lda mm_names,x
    sta PPUADDR
@letter:
    inx
    lda mm_names,x
    bmi @next_line
    sta PPUDATA
    bpl @letter
@next_line:
    inx
    bne @line
@sky:
    lda mm_beat
    bne @done
    lda mm_bar
    and #3
    bne @done
    lda mm_t + 1
    beq @done
    cmp #>MM_DROP
    bne @new
    lda mm_t
    cmp #<MM_DROP
    bcc @done
@new:
    lda #$3F
    sta PPUADDR
    lda #$05
    sta PPUADDR
    lda mm_bar
    lsr a
    lsr a
    and #7
    tax
    lda mm_skies,x
    sta PPUDATA
@done:
    rts
mm_skies: .byte $2C, $24, $23, $2B, $2C, $25, $22, $2A
.macro mm_name row, col, text
    .byte >($2000 + (row) * 32 + (col)), <($2000 + (row) * 32 + (col))
    .repeat .strlen(text), i
    .byte .strat(text, i) - $40
    .endrepeat
    .byte $80
.endmacro
mm_names:
    mm_name 27, 2, "MADE@FOR@REMILIA@CORPORATION"
    mm_name 29, 8, "SHOUTOUT@TO@ONNO"
    .byte 0

; Sprite side: one step of the clock, then both guests into the sprite list.
mm_walk:
    inc mm_t
    bne @beat
    inc mm_t + 1
@beat:
    ldx mm_beat
    inx
    cpx #28
    bcc @same_beat
    ldx #0
    inc mm_bar
@same_beat:
    stx mm_beat
    lda mm_t + 1              ; after 16 bars go back, the song does too
    cmp #>(MM_DROP + 1793)
    bcc @go
    lda mm_t
    cmp #<(MM_DROP + 1793)
    bcc @go
    sbc #<1792
    sta mm_t
    lda mm_t + 1
    sbc #>1792
    sta mm_t + 1
@go:
    ldx #0
    stx mm_who
    lda mm_t
    ldy mm_t + 1
    jsr mm_past
    bcs @pose
    lda mm_t                  ; walking: x moves one dot every four frames from frame 160 on
    sec
    sbc #160
    sta mm_go
    lda mm_t + 1
    sbc #0
    bcs @started
    lda #0
    sta mm_go
@started:
    lsr a
    ror mm_go
    lsr a
    ror mm_go                 ; 0 to 72
    lda mm_t
    lsr a
    lsr a
    lsr a
    and #1
    eor #1
    clc
    adc #83
    sta mm_y
    lda mm_t
    lsr a
    lsr a
    lsr a
    lsr a
    and #1
    sta mm_step
    jmp @both
@pose:
    lda #72
    sta mm_go
    lda #2
    sta mm_step
    lda mm_beat               ; nod on every beat
    cmp #7
    lda #83
    bcs @up
    lda #84
@up:
    sta mm_y
@both:
    lda mm_go                 ; from the left: -36 to 36
    sec
    sbc #36
    sta mm_x
    lda #0
    sbc #0
    sta mm_x + 1
    lda #$60
    sta mm_shut
    ldy #0
    jsr mm_guest
    inc mm_who
    lda #<268                 ; from the right: 268 to 196
    sec
    sbc mm_go
    sta mm_x
    lda #>268
    sbc #0
    sta mm_x + 1
    lda #$B0
    sta mm_shut
    jmp mm_guest

mm_past:                      ; carry set: the beat has dropped (time in Y, A)
    cpy #>MM_DROP
    bne @high
    cmp #<MM_DROP
@high:
    rts

; One guest: 3 by 3 head tiles, 3 by 2 body tiles. Y = place in the sprite list.
mm_guest:
    lda mm_who
    beq @first
    lda #30
@first:
    clc
    adc #1
    sta mm_tile
    lda mm_who
    asl a
    sta mm_attr
    lda mm_y
    sta mm_cy
    lda #0
    sta mm_rows
@row:
    ldx mm_rows
    lda mm_tile
    clc
    adc mm_row_tile,x
    cpx #1
    bne @no_blink
    pha
    lda mm_t
    and #$F8
    cmp mm_shut
    bne @open
    pla
    adc #5                    ; carry is set: 6 tiles further
    bne @no_blink
@open:
    pla
@no_blink:
    cpx #3
    bcc @tile_ok
    ldx mm_step
    clc
    adc mm_step_tile,x
@tile_ok:
    sta zp_arg0
    ldx mm_rows
    lda mm_attr
    cpx #3
    adc #0
    sta zp_arg0 + 1
    lda mm_x
    sta mm_cx + 0
    lda mm_x + 1
    sta mm_cols + 0
    ldx #3
@tile:
    lda mm_cols
    bne @skip
    lda mm_cy
    sta ram_oam,y
    lda zp_arg0
    sta ram_oam + 1,y
    lda zp_arg0 + 1
    sta ram_oam + 2,y
    lda mm_cx
    sta ram_oam + 3,y
    jmp @next
@skip:
    lda #$F8
    sta ram_oam,y
@next:
    iny
    iny
    iny
    iny
    inc zp_arg0
    lda mm_cx
    clc
    adc #8
    sta mm_cx
    bcc @no_carry
    inc mm_cols
@no_carry:
    dex
    bne @tile
    ldx mm_rows
    lda mm_cy
    clc
    adc mm_row_high,x
    sta mm_cy
    inc mm_rows
    lda mm_rows
    cmp #5
    bcs @out
    jmp @row
@out:
    rts
mm_row_tile:  .byte 0, 3, 6, 12, 15
mm_step_tile: .byte 0, 6, 12
mm_row_high:  .byte 8, 8, 7, 8, 8
mm_walkers:   .incbin "mm/walkers.bin"
mm_walk_palette: .byte $0F, $0F, $36, $25, $0F, $0F, $30, $25, $0F, $0F, $36, $2A, $0F, $0F, $30, $28
mm_copy_run:
    lda (zp_src_lo),y
    sta PPUDATA
    iny
    bne mm_copy_run
    inc zp_src_hi
    dex
    bne mm_copy_run
    rts
mm_title_tiles_a: .incbin "mm/title_tiles_a.bin"
mm_title_tiles_b: .incbin "mm/title_tiles_b.bin"
mm_title_map:     .incbin "mm/title_map.bin"
mm_title_colours: .incbin "mm/title_colours.bin"
mm_title_palette: .incbin "mm/title_palette.bin"

; ⠀  ⠀⣠⠶⠾⠟⠃⠀⠀⠀⠀⠀⠀⠈⠙⠳⣆
;     ⣤ ⠁⠀⠀⠀⠀⠀⠀⠀⠀⠀ ⢠ ⣶⣶
; ⠘⠁ ⢶⢾⣯⣍⡁⠀⠀⠀⠀  ⢰ ⣨⣿⢸⠄
; ⣠⢾ ⣾⣿⣿⣷⠀⠀⠀⠀     ⢠ ⣿⡿⡎
; ⠃⢹ ⢿⣿⡟⣹⠀⠀⠀     ⠀⠘ ⣉⣑⠁
;   ⠀⠙ ⣤⠔⠋
mm_race1_map:   .incbin "mm/race1_map.bin"
mm_race1_tiles: .incbin "mm/race1_tiles.bin"
