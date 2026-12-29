; MILADY MADNESS: what every bank with race art can do (races 2 to 6).
; The art of a race needs more than 256 tiles. A sorted list says at which camera
; position a place in tile memory changes, always for a tile that is off the screen.
; It works in both directions, so scrolling back is as free as before.
.macro MM_RACE_BANK first_course, race_a, race_b
    jmp mm_row
    jmp mm_tiles
    jmp mm_stream

; Copies map row zp_name_key into the scroll buffer.
mm_row:
    ldx zp_course
    lda zp_name_key
    ldy #0
    sty zp_src_hi
    .repeat 5
    asl a
    rol zp_src_hi
    .endrepeat
    clc
    adc mm_map_lo - first_course,x
    sta zp_src_lo
    lda zp_src_hi
    adc mm_map_hi - first_course,x
    sta zp_src_hi
    ldy #31
@tile:
    lda (zp_src_lo),y
    sta ram_scroll_row,y
    dey
    bpl @tile
    rts

; Sends the 256 tiles the start of the race needs. Only while the picture is off.
mm_tiles:
    ldx zp_course
    lda mm_first_swap_lo - first_course,x
    sta mm_swap
    lda mm_first_swap_hi - first_course,x
    sta mm_swap + 1
    lda mm_first_lo - first_course,x
    sta zp_local0
    lda mm_first_hi - first_course,x
    sta zp_local0 + 1
    lda #0
    sta PPUADDR
    sta PPUADDR
    tay
@tile:
    sty zp_arg0
    inc zp_local0 + 1       ; high halves of the 256 tile numbers
    lda (zp_local0),y
    sta zp_src_hi
    dec zp_local0 + 1
    lda (zp_local0),y
    .repeat 4
    asl a
    rol zp_src_hi
    .endrepeat
    clc
    adc mm_pool_lo - first_course,x
    sta zp_src_lo
    lda zp_src_hi
    adc mm_pool_hi - first_course,x
    sta zp_src_hi
    ldy #0
@byte:
    lda (zp_src_lo),y
    sta PPUDATA
    iny
    cpy #16
    bne @byte
    ldy zp_arg0
    iny
    bne @tile
    rts

; Changes up to zp_arg0 tiles, following the camera. Runs in the vertical blank.
mm_stream:
    lda mm_swap
    sta zp_src_lo
    lda mm_swap + 1
    sta zp_src_hi
@next:
    ldy #0
    lda zp_camera_lo
    cmp (zp_src_lo),y
    iny
    lda zp_camera_hi
    sbc (zp_src_lo),y
    bcc @look_back
    ldx #6                  ; the camera passed this one: new tile
    jsr @send
    lda zp_src_lo
    clc
    adc #8
    sta zp_src_lo
    bcc @count
    inc zp_src_hi
@count:
    dec zp_arg0
    bne @next
@done:
    lda zp_src_lo
    sta mm_swap
    lda zp_src_hi
    sta mm_swap + 1
    rts
@look_back:
    lda zp_src_lo
    sec
    sbc #8
    sta zp_src_lo
    bcs @no_borrow
    dec zp_src_hi
@no_borrow:
    ldy #0
    lda zp_camera_lo
    cmp (zp_src_lo),y
    iny
    lda zp_camera_hi
    sbc (zp_src_lo),y
    bcs @restore
    ldx #4                  ; the camera went back over it: old tile
    jsr @send
    jmp @count
@restore:
    lda zp_src_lo
    clc
    adc #8
    sta zp_src_lo
    bcc @done
    inc zp_src_hi
    bne @done
@send:
    ldy #3
    lda (zp_src_lo),y
    sta PPUADDR
    dey
    lda (zp_src_lo),y
    sta PPUADDR
    txa
    tay
    lda (zp_src_lo),y
    sta zp_local0
    iny
    lda (zp_src_lo),y
    sta zp_local0 + 1
    ldy #0
    .repeat 16
    lda (zp_local0),y
    sta PPUDATA
    iny
    .endrepeat
    rts
.endmacro
.macro MM_RACE_DATA n
.ident(.sprintf("mm_race%d_first", n)):
    .incbin .sprintf("mm/race%d_first_lo.bin", n)
    .incbin .sprintf("mm/race%d_first_hi.bin", n)
.ident(.sprintf("mm_race%d_map", n)):
    .incbin .sprintf("mm/race%d_map.bin", n)
.ident(.sprintf("mm_race%d_tiles", n)):
    .incbin .sprintf("mm/race%d_tiles.bin", n)
.endmacro
