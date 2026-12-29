import re,os,subprocess
HERE=os.path.dirname(os.path.abspath(__file__)).replace('\\','/')+'/'   # run this inside a clone of github.com/virtualonno/marbles, see README
subprocess.run(['git','checkout','-q','--','src','include','link'],check=True)
import shutil
shutil.copytree(HERE+'mm','src/mm',dirs_exist_ok=True);shutil.copy(HERE+'MM.cfg','link/MM.cfg')
def rd(p):return open(p,encoding='utf-8',newline='').read().replace('\r\n','\n')
def wr(p,s):open(p,'w',encoding='utf-8',newline='\n').write(s)
def sub(p,*prs):
    s=rd(p)
    for a,b in prs:
        assert s.count(a)==1,(p,a[:60],s.count(a));s=s.replace(a,b)
    wr(p,s)
def cut(p,a,b,new):
    s=rd(p);i=s.index(a);j=s.index(b,i);wr(p,s[:i]+new+s[j:])
# --- marble
p='src/bank1/marble/marble_patterns.s'
cut(p,'marble_plane_a:\n','marble_frame_sources:','; MILADY MADNESS: the Remilia smiley (made by work/mm/ball.py).\nmarble_plane_a:\n    .incbin "mm/ball_a.bin"\nmarble_plane_b:\n    .incbin "mm/ball_b.bin"\n\n')
n=list(range(24))+list(range(43,53))
cut(p,'marble_frame_00:\n','rotation_lookup:\n',''.join(f'marble_frame_{k:02d}: .incbin "mm/ball_faces.bin", {i*32}, 32\n' for i,k in enumerate(n))+'\n')
s=rd(p);i=s.index('rotation_lookup:\n');j=s.index('.assert * - rotation_lookup',i);wr(p,s[:i]+'rotation_lookup:\n    .incbin "mm/ball_roll.bin"\n    '+s[j:])
# --- race 1 map: rows and tiles live in bank 4, colours stay here
p='src/bank2/practice_rows.s'
cut(p,'practice_nt_rows_lo:','practice_attr_rows:','; MILADY MADNESS: the rows of race 1 are in bank 4.\npractice_nt_rows_lo:\npractice_nt_rows_hi:\n')
cut(p,'practice_attr_row_00:\n','practice_sprite_rows_lo:',''.join(f'practice_attr_row_{i:02d}: .incbin "mm/race1_colours.bin", {i*8}, 8\n' for i in range(20))+'\n')
sub('src/bank2/scroll_decoder.s',('''    sta zp_name_key
    tay
    lda (zp_row_lo_table),y''','''    sta zp_name_key
    ldy zp_course
    bne @old_course
    lda #<export_mm_race_row
    ldy #BANK_MM
    jsr bank_call_bank2
    jmp merge_course_attributes
@old_course:
    tay
    lda (zp_row_lo_table),y'''))
s=rd('src/bank3/course_patterns_back.s');i=s.index('course_chr_00:');wr('src/bank3/course_patterns_back.s',s[:i]+'course_chr_00: ; MILADY MADNESS: race 1 tiles are in bank 4\n    .byte 0\n')
sub('src/bank3/course_unpack.s',('''    lda zp_course
    asl a
    tay
    lda course_chr_sources,y''','''    lda zp_course
    bne @old_course
    lda #<export_mm_race_tiles
    ldy #BANK_MM
    jmp bank_call_bank3
@old_course:
    asl a
    tay
    lda course_chr_sources,y'''))
s=rd('include/constants.inc');assert 'BANK_AUDIO' in s
s=re.sub(r'(\n    BANK_AUDIO[^\n]*)',r'\1\n    BANK_MM ; MILADY MADNESS: first of the four new banks',s,count=1);wr('include/constants.inc',s)
wr('src/mm/bank4.s','''; MILADY MADNESS, bank 4: everything new that did not fit the old cartridge.
export_mm_race_row:   jmp mm_race_row
export_mm_race_tiles: jmp mm_race_tiles
export_mm_title:      jmp mm_title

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
    rts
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

mm_race1_map:   .incbin "mm/race1_map.bin"
mm_race1_tiles: .incbin "mm/race1_tiles.bin"
''')
s=rd('src/marblemadness.s');k='; Hardware ABI invariants';assert s.count(k)==1
s=s.replace(k,'.segment "BANK4"\n.include "mm/bank4.s"\n'+''.join(f'.segment "BANK{b}_TAIL"\n    BANK_TRAMPOLINE {b}\n' for b in(4,5,6,7))+'\n'+k);wr('src/marblemadness.s',s)
s=rd('link/USA.cfg')
s=s.replace('}\nSEGMENTS',''.join(f'    PRG{b}: file = %O, start = $8000, size = $8000, type = ro, fill = yes, fillval = $FF;\n' for b in(4,5,6,7))+'}\nSEGMENTS')
i=s.rindex('}');s=s[:i]+''.join(f'    BANK{b}:      load = PRG{b}, type = ro, optional = yes;\n    BANK{b}_TAIL: load = PRG{b}, type = ro, start = $FF69;\n' for b in(4,5,6,7))+'}\n';wr('link/MM.cfg',s)
# --- colours: sky behind everything in race 1, smiley yellow, pink for player 2
sub('src/bank0/video/score_and_palette.s',('''    pal4 NES_BLACK, NES_DK_GRAY, NES_LT_GRAY, NES_DK_RED
    pal4 NES_BLACK, NES_DK_GRAY, NES_LT_GRAY, NES_YELLOW
    pal4 NES_BLACK, NES_DK_GRAY, NES_DK_RED,  NES_YELLOW
    pal4 NES_BLACK, NES_BLACK,   NES_BLACK,   NES_BLACK
    pal4 NES_BLACK, NES_LT_GRAY, NES_YELLOW,  NES_DK_RED
    pal4 NES_BLACK, NES_SALMON,  NES_RED,     NES_DK_RED
''','''    pal4 NES_PALE_CYAN, NES_BLACK, NES_WHITE,   NES_DK_GRAY
    pal4 NES_PALE_CYAN, NES_BLACK, NES_WHITE,   NES_LT_GRAY
    pal4 NES_PALE_CYAN, NES_BLACK, NES_DK_GRAY, NES_LT_GRAY
    pal4 NES_PALE_CYAN, NES_BLACK, NES_BLACK,   NES_BLACK
    pal4 NES_PALE_CYAN, NES_WHITE, NES_PINK,    NES_CRIMSON
    pal4 NES_PALE_CYAN, NES_PALE_PINK, NES_PINK, NES_CRIMSON
'''),('''    pal4 NES_BLACK, NES_PALE_CYAN, NES_COBALT, NES_DK_BLUE
    pal4 NES_BLACK, NES_PINK,    NES_RED,     NES_DK_RED''','''    pal4 NES_BLACK, NES_BLACK,   NES_YELLOW,  NES_ORANGE
    pal4 NES_BLACK, NES_BLACK,   NES_PINK,    NES_CRIMSON'''))
# wall patches of the old colours: no longer needed
p='src/bank2/practice_rows.s';s=rd(p);i=s.index('practice_sprite_row_00:');h=s[:i];rest=s[i:]
k=len(re.findall(r'^practice_sprite_row_\d+:',rest,re.M));j=max(m.end() for m in re.finditer(r'sprite_row_end',rest))
assert '\n' not in rest[j:].strip(),rest[j:][:200]
wr(p,h+''.join(m+' sprite_row_end\n' for m in re.findall(r'^practice_sprite_row_\d+:',rest,re.M))+'    .res 32, 0 ; the game reads 27 rows in one go\n')
# --- title: straight to the new picture
sub('src/bank0/boot/reset_scores.s',('jmp show_boot_title_screen','jmp show_title_screen'))
cut('src/bank0/menus/title_menus.s','; Boot title / Atari-Rare copyright splash','; Uploads screen resource $06 or $07','')
sub('src/bank0/menus/title_menus.s',('''    inx
    jsr call_screen_resource
    lda #$14
    sta zp_menu_delay
    lda #NMI_MODE_SELECT''','''    inx
    jsr call_screen_resource
    lda #<export_mm_title
    ldy #BANK_MM
    jsr bank_call
    lda #$14
    sta zp_menu_delay
    lda #NMI_MODE_SELECT'''))
s=rd('src/bank0/overlays/overlay_upload.s')
for a,b in(('$21','$15'),('$27','$13')):
    assert s.count('    lda #'+a+'\n')==1,a;s=s.replace('    lda #'+a+'\n','    lda #'+b+'\n')
wr('src/bank0/overlays/overlay_upload.s',s)
sub('src/bank0/menus/title_menus.s',('    jsr load_menu_graphics\n    lda #$14\n    sta zp_scroll_y','    jsr load_menu_graphics\n    lda #$10\n    sta zp_scroll_y'))
# message boxes in race 1 are black (tile 1), and the C of POLICE gets the text colour
s=rd('src/bank0/overlays/overlay_upload.s');a='''    tax
    lda #$00
@emit_blank_run:''';assert s.count(a)==1
s=s.replace(a,'''    tax
    jsr mm_box_tile
@emit_blank_run:''')
s=s.rstrip()+'''

; MILADY MADNESS: gives the C of POLICE the colour of the other letters (A = zp_overlay).
mm_message_c:
    cmp #OVERLAY_OUT_LEFT
    bcc @pad_only
    ldx #CHR_DESC_INTRO_LETTER_C
    jmp upload_glyphs_and_delay
@pad_only:
    ldx #$B4
    jmp delay_one_pass

; MILADY MADNESS: message boxes in race 1 use the black tile, all others the empty one.
mm_box_tile:
    lda zp_course
    bne @plain_box
    lda zp_overlay
    cmp #OVERLAY_OUT_LEFT
    bcc @plain_box
    lda #$01
    rts
@plain_box:
    lda #$00
    rts
'''
a='''@no_bonus_tiles:
    ldx #$B4
    jmp delay_one_pass''';assert s.count(a)==1
s=s.replace(a,'''@no_bonus_tiles:
    jmp mm_message_c''');wr('src/bank0/overlays/overlay_upload.s',s)
sub('src/bank0/video/score_and_palette.s',('course_colors_a:  .byte NES_DK_GRAY,','course_colors_a:  .byte NES_BLACK,'))
# high score page lettering
s=rd('src/bank3/ppu_blocks.s');i=s.index('ppu_block_24:\n');m=re.search(r'\n[a-z_0-9]+:',s[i+14:]);j=i+14+m.start()+1 if m else len(s)
wr('src/bank3/ppu_blocks.s',s[:i]+'ppu_block_24:\n'+open(HERE+'logo_block.txt').read()+'\n'+s[j:])
s=rd('src/bank2/chr_upload.s');i=s.index('glyph_set_26:\n');m=re.search(r'\n[a-z_0-9]+:',s[i+14:]);j=i+14+m.start()+1 if m else len(s)
print('logo lines',s[i:j].count('chr_1bpp'));wr('src/bank2/chr_upload.s',s[:i]+'glyph_set_26:\n    .incbin "mm/logo_tiles.bin"\n\n'+s[j:])
# --- words
p='src/bank0/overlays/overlay_text.s';s=rd(p)
assert s.count('"OUT OF"')==3 and s.count('"GAME OVER"')==3
s=s.replace('"OUT OF"','"POLICE"').replace('"GAME OVER"','"RAVE OVER"')
i=s.index('caption_game_over:');j=s.index('    MarbleUiAsciiMap',i);s=s[:i]+re.sub(r'(caption_line \$\w\w, )"TIME"',r'\1"RAID"',s[i:j])+s[j:]
s=s.replace('    .charmap $42, $8D ; \'B\'\n    .charmap $44, $8F ; \'D\'\n    .charmap $45, $AA','    .charmap $42, $8D ; \'B\'\n    .charmap $43, $BF ; \'C\'\n    .charmap $44, $8F ; \'D\'\n    .charmap $45, $AA',1)
assert "$43, $BF ; 'C'\n" in s
i=s.index('overlay_intro_practice:');j=s.index('overlay_intro_beginner:')
s=s[:i]+"""overlay_intro_practice:
    nt_attrs8 $00, $FF, $FF, $FF, $FF, $FF, $FF, $00
    overlay_intro_header
    overlay_map_subset "FIRSTAVE", $8B
    nt_blank 9
    .byte "FIRST"
    nt_blank 1
    .byte "RAVE"
    OverlayIntroCommonCharmap
    .byte ":"
    nt_blank 6
    nt_eol
    nt_blank 26
    nt_end
    MarbleUiAsciiMap

"""+s[j:]
wr(p,s)
sub('src/bank2/chr_upload.s',('chr_desc glyph_set_01, $18C0, 7','chr_desc glyph_set_01, $18B0, 8'),('.byte "PRACTIE", 0','.byte "FIRSTAVE", 0'))
def same(p,prs):
    s=rd(p)
    for a,b in prs:
        assert len(a)==len(b) and s.count(f'"{a}"')==1,(a,b,len(a),len(b),s.count(f'"{a}"'));s=s.replace(f'"{a}"',f'"{b}"')
    wr(p,s)
same('src/bank2/screens.s',[('DISTRIBUTED UNDER LICENSE BY','MILADY MADNESS IS A FAN MOD '),('MILTON BRADLEY COMPANY','OF THE NES GAME. IT IS'),('A SUBSIDIARY OF HASBRO, INC.','  NOT AN OFFICIAL PRODUCT.  '),('LICENSED BY ','ORIGINAL BY '),('NINTENDO OF','ATARI GAMES'),('AMERICA INC.','AND TENGEN. ')])
s=rd('src/bank0/boot/reset_scores.s');i=s.index('initial_high_scores:')
# the list appears once per region; change the names in both
for a,b in zip(['SWEEP ','JULIE ','TESS  ','BARRY ','KEV   ','POPPI ','RACHEL','PAUL  ','ALI   ','SIMON '],['MILADY','ANGEL ','CHEESE','GYARU ','FUMO  ','RAVER ','SMILEY','DOLL  ','PREP  ','DJ    ']):
    assert f'"{a}"' in s,a;s=s.replace(f'"{a}"',f'"{b}"')
wr('src/bank0/boot/reset_scores.s',s)
# maker's signature, as a comment only
print('ok')
# ============ races 2 to 6 ============
import json
I=json.load(open(HERE+'info.json'));RN={2:'beginner',3:'intermediate',4:'aerial',5:'silly',6:'ultimate'}
wr('src/mm/race_bank.s','''; MILADY MADNESS: what every bank with race art can do (races 2 to 6).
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
''')
def bank(b,first,rs):
    t=f'; MILADY MADNESS, bank {b}: race'+('s ' if len(rs)>1 else ' ')+' and '.join(map(str,rs))+f'\n.scope mm_bank{b}\n    MM_RACE_BANK {first}, {rs[0]}, {rs[-1]}\n'
    for nm,f in(('map','mm_race{n}_map'),('pool','mm_race{n}_tiles'),('first','mm_race{n}_first'),('first_swap','mm_race{n}_swaps + {k}')):
        ex=[f.format(n=n,k=8+8*I[str(n)]['done']) for n in rs]
        for h,o in(('lo','<'),('hi','>')):t+=f'mm_{nm}_{h}: .byte '+', '.join(f'{o}({e})' for e in ex)+'\n'
    for n in rs:t+=f'    MM_RACE_DATA {n}\n.include "mm/race{n}_swaps.s"\n'
    wr(f'src/mm/bank{b}.s',t+'.endscope\n')
bank(5,1,[2,3]);bank(6,3,[4,5]);bank(7,5,[6])
sub('src/marblemadness.s',('.segment "BANK5_TAIL"','.include "mm/race_bank.s"\n.segment "BANK5"\n.include "mm/bank5.s"\n.segment "BANK6"\n.include "mm/bank6.s"\n.segment "BANK7"\n.include "mm/bank7.s"\n.segment "BANK5_TAIL"'))
s=rd('include/ram.inc').rstrip('\n');wr('include/ram.inc',s+'\nmm_swap                     = $07FE ; 2 B MILADY MADNESS: next entry of the tile swap list.\n')
# maps, colours and wall patches (bank 2)
for n,nm in RN.items():
    f=I[str(n)];N=f['rows']+40
    p=f'src/bank2/{nm}_rows.s';old=rd(p);lab=[l for l in re.findall(r'^([a-z_0-9]+):',old,re.M) if not re.match(nm+r'_(nt|attr|sprite)_row',l)];assert not lab,(nm,lab)
    wr(p,f'; MILADY MADNESS: the map of race {n} is in its own bank. Here: colours per block, and no wall patches.\n{nm}_nt_rows_lo:\n{nm}_nt_rows_hi:\n{nm}_attr_rows:\n    .repeat {f["attr"]}, i\n    .word {nm}_colours + 8 * i\n    .endrepeat\n    .repeat 8\n    .word {nm}_colours + {8*(f["attr"]-1)}\n    .endrepeat\n{nm}_colours: .incbin "mm/race{n}_colours.bin"\n{nm}_sprite_rows_lo:\n    .repeat {N}\n    .byte <{nm}_no_patches\n    .endrepeat\n{nm}_sprite_rows_hi:\n    .repeat {N}\n    .byte >{nm}_no_patches\n    .endrepeat\n{nm}_no_patches: .res 32, 0\n')
old=rd('src/bank2/beginner_sprites.s');assert set(re.findall(r'^([a-z_0-9]+):',old,re.M))=={'beginner_sprite_rows_lo','beginner_sprite_rows_hi'}
wr('src/bank2/beginner_sprites.s','; MILADY MADNESS: moved to beginner_rows.s\n')
s=rd('src/bank2/scroll_decoder.s');i=s.index('    ldy zp_course\n    bne @old_course');j=s.index('; Writes literal tile A into ram_scroll_row[X]');k=s.index('merge_course_attributes:\n')
assert s[:k].rstrip().split('\n')[-1].startswith(';') or 1
h=s[j:k];c=h.rstrip().split('\n');keep='\n'.join(c[-1:]) if c[-1].startswith(';') else ''
wr('src/bank2/scroll_decoder.s',s[:i]+'''    ldx zp_course
    ldy mm_race_banks_b2,x
    lda #<export_mm_race_row
    jsr bank_call_bank2
    jmp merge_course_attributes
mm_race_banks_b2: .byte BANK_MM, BANK_MM + 1, BANK_MM + 1, BANK_MM + 2, BANK_MM + 2, BANK_MM + 3

'''+keep+'\n'+s[k:])
# tiles at the start (bank 3)
s=rd('src/bank3/course_unpack.s');i=s.index('    lda zp_course\n    bne @old_course');j=s.index('; Eight OamEntry records');s=s[:i]+'''    ldx zp_course
    ldy mm_race_banks_b3,x
    lda #<export_mm_race_tiles
    jmp bank_call_bank3
mm_race_banks_b3: .byte BANK_MM, BANK_MM + 1, BANK_MM + 1, BANK_MM + 2, BANK_MM + 2, BANK_MM + 3

'''+s[j:];s=s[:s.index('course_chr_sources:')];wr('src/bank3/course_unpack.s',s)
s=rd('src/bank3/course_patterns_front.s')
for a,b in(('course_chr_03:','ppu_block_03:'),('course_chr_04:','ppu_block_00:')):
    i=s.index(a);j=s.index(b);s=s[:i]+s[j:]
wr('src/bank3/course_patterns_front.s',s);wr('src/bank3/course_patterns_back.s','; MILADY MADNESS: the tiles of all races are in banks 4 to 7.\n')
# moving floor parts (bank 0), whole frames instead of patches (bank 3)
import glob
for p in glob.glob('src/bank0/**/*.s',recursive=True):
    s=rd(p);t=re.sub(r'rectangle_tiles_\d\d:\n    rect_begin.*?rect_end\n','',s,flags=re.S)
    if p.endswith('rectangle_queue.s'):
        n=iter(I['parts']);t,q=re.subn(r'(rect_item col, .*, )rectangle_tiles_\d\d',lambda m:m[1]+f'(mm_moving_parts + {next(n)})',t);assert q==101
        t=t.rstrip()+'\n\n; MILADY MADNESS: the moving floor parts, repainted.\nmm_moving_parts: .incbin "mm/moving_parts.bin"\n'
    if t!=s:wr(p,t)
s=rd('src/bank3/wave_patches.s');i=s.index('wave_patch_sources:');wr('src/bank3/wave_patches.s',s[:i]+'''; MILADY MADNESS: every wave frame is complete, so there is nothing to patch.
wave_patch_sources: .repeat 46
    .word wave_patch_00
    .endrepeat
wave_patch_00: .byte WAVE_PATCH_END
''')
s=rd('src/bank0/race/race_loop.s')
a='''    lda zp_course
    cmp #COURSE_ULTIMATE
    bne @prepare_next_pattern
    jsr stage_ultimate_pattern_frame
''';assert s.count(a)==1;s=s.replace(a,'')
a='    beq finish_race_upload\n.endif\n    sta zp_arg0';assert s.count(a)==1
s=s.replace(a,'    bne @queued\n    jmp mm_stream_idle\n@queued:\n.endif\n    sta zp_arg0')
a='''    bne drain_rectangle_stack
    ldx #$FF
    txs
''';assert s.count(a)==1;s=s.replace(a,a+'    jsr mm_stream_one\n')
s=s.rstrip()+'''

; MILADY MADNESS: tile swaps of races 2 to 6, three when nothing else is sent, else one.
mm_stream_idle:
    lda #$03
    jsr mm_stream_tiles
    jmp finish_race_upload
mm_stream_one:
    lda #$01
mm_stream_tiles:
    sta zp_arg0
    ldx zp_course
    beq @none
    ldy mm_race_banks,x
    lda #<export_mm_title   ; third entry: the swap routine in banks 5 to 7
    jmp bank_call
@none:
    rts
mm_race_banks: .byte BANK_MM, BANK_MM + 1, BANK_MM + 1, BANK_MM + 2, BANK_MM + 2, BANK_MM + 3
''';wr('src/bank0/race/race_loop.s',s)
# old mid-race tile loads: only the parts for enemies and colours stay
s=rd('src/bank0/video/pattern_schedule.s');i=s.index('.macro PATTERN_SCHEDULE');j=s.index('.endmacro',i);body=s[i:j];G=[[] for _ in range(9)];g=-1
for l in body.split('\n'):
    m=re.search(r'; Group (\d)',l)
    if m:g=int(m[1])
    m=re.search(r'pattern_step col, \$(\w+), \$\w+, (pattern_run_\d+)',l)
    if m and (0x1000<=int(m[1],16)<0x3F00 or m[1]=='3F14'):G[g].append((l,m[2]))
keep={r for q in G for _,r in q};s=s[:i]+'.macro PATTERN_SCHEDULE col\n'+''.join(f'    ; Group {k}\n'+''.join(l+'\n' for l,_ in q) for k,q in enumerate(G))+s[j:]
b=[sum(len(q) for q in G[:k]) for k in range(9)]
s=re.sub(r'pattern_group_bases:.*','pattern_group_bases: .byte '+', '.join(map(str,b)),s);s=re.sub(r'pattern_group_steps:.*','pattern_group_steps: .byte '+', '.join(str((len(q)-1)&255) for q in G),s);s=re.sub(r'PATTERN_STEP_COUNT = 211',f'PATTERN_STEP_COUNT = {sum(map(len,G))}',s);s=s.replace('five parallel 211-byte','five parallel')
for (x,y,z),n in(((0x19,0x27,0),3),((0x1C,0x2C,0x21),2)):
    a='    lda #$0D\n    sta PPUADDR\n'+''.join(f'    lda #${v:02X}\n    sta PPUDATA\n' for v in(x,y,z));assert s.count(a)==1
    s=s.replace(a,'    lda #$0D\n    sta PPUADDR\n'+''.join(f'    lda #${v:02X}\n    sta PPUDATA\n' for v in I[str(n)]['pal'][3][1:]))
wr('src/bank0/video/pattern_schedule.s',s)
for p in glob.glob('src/bank0/chr_streams/*.s'):
    s=rd(p);out=[];on=True
    for l in s.split('\n'):
        m=re.match(r'([a-z_0-9]+):',l)
        if m:on=not m[1].startswith('pattern_run_') or m[1] in keep
        if on:out.append(l)
    wr(p,'\n'.join(out))
s=rd('src/bank0/race/scrolling.s')
for l in('    camera_trigger $03A7, 3\n','    camera_trigger $021F, 8\n','    camera_trigger $0220, 6\n'):
    assert s.count(l)==1;s=s.replace(l,'')
wr('src/bank0/race/scrolling.s',s)
# colours
s=rd('src/bank0/video/score_and_palette.s');i=s.index('course_palettes:');h,t=s[:i],s[i:]
for n,nm in RN.items():
    k=t.index('    ; '+nm.capitalize()+'\n');L=t[k:].split('\n');P=I[str(n)]['pal'];hx=lambda q:'    pal4 '+', '.join(f'${v:02X}' for v in q)
    L[1:5]=[hx(P[0]),hx(P[1]),hx(P[2]),hx([P[0][0],15,15,15])];L[5:7]=[re.sub(r'pal4 NES_BLACK',f'pal4 ${P[0][0]:02X}',x) for x in L[5:7]];t=t[:k]+'\n'.join(L)
for q,l in enumerate('abc'):
    m=re.search(rf'course_colors_{l}:  \.byte ([^\n]*)',h);v=m[1].split(', ');v[1:]=[f'${I[str(n)]["pal"][3][q+1]:02X}' for n in RN];h=h.replace(m[0],f'course_colors_{l}:  .byte '+', '.join(v))
wr('src/bank0/video/score_and_palette.s',h+t)
sub('src/bank0/overlays/overlay_upload.s',('''mm_box_tile:
    lda zp_course
    bne @plain_box
''','mm_box_tile:\n'),('message boxes in race 1 use the black tile, all others the empty one','message boxes use the black tile'))
# race 4 is the cheese race
sub('src/bank0/overlays/overlay_text.s',('overlay_intro_footer 8, "AERIL", $8E, "AERIAL", "RACE:+", 5','overlay_intro_footer 8, "CHESE", $8E, "CHEESE", "RAVE:+", 5'))
sub('src/bank2/chr_upload.s',('.byte "AERIL", 0','.byte "CHESE", 0'))
print('races ok')
# --- enemies (pictures made by work/mm/enemies.py)
E='mm/enemies/';MM='src/mm/enemies/'
s=rd('src/bank3/ppu_blocks.s')
for n in json.load(open(MM+'blocks.json')):
    s,k=re.subn(rf'ppu_block_rle ppu_block_{n:02d}, ',f'ppu_block_raw mm_block_{n:02d}, ',s);assert k==1,n
wr('src/bank3/ppu_blocks.s',s)
p='src/bank3/audio_tables.s';s=rd(p)
wr(p,s+'\n; MILADY MADNESS: the new enemies, plain pictures\n'+''.join(f'mm_block_{n:02d}: .incbin "{E}block{n:02d}.bin"\n' for n in json.load(open(MM+'blocks.json'))))
def swap(p,l,new):
    s=rd(p);i=s.index(l+':\n');m=re.search(r'\n(?=[a-z_0-9]+:|;|\n)',s[i:]);wr(p,s[:i]+f'{l}:\n    {new}\n'+(s[i+m.end():] if m else ''))
A='src/bank0/chr_streams/actor_and_aerial_chr.s';BF='src/bank0/physics/beginner_forces.s'
for k in list(range(8))+list(range(15,21))+[22]:swap(A,f'actor_pattern_{k:02d}',f'.incbin "{E}sock{k:02d}.bin"')
for k in range(192,202):swap(A,f'pattern_run_{k}',f'.incbin "{E}run{k}.bin"')
for k in range(170,174):swap(BF,f'pattern_run_{k}',f'.incbin "{E}run{k}.bin"')
swap(A,'pattern_run_202','chr_lit $0F, $28, $16, $06')
swap(BF,'pattern_run_174','chr_lit $0F, $30, $0F, $15')
swap('src/bank0/chr_streams/aerial_scroll_chr.s','pattern_run_138','chr_lit $0F, $30, $0F, $28')
for i,k in((0,28),(1,29)):swap('src/bank1/marble/marble_patterns.s',f'marble_frame_{k}',f'.incbin "{E}rival{i}.bin"')
s=rd('src/bank1/marble/marble_patterns.s');a='    .word marble_frame_52, marble_frame_53\n';assert s.count(a)==1
wr('src/bank1/marble/marble_patterns.s',s.replace(a,'    .word marble_frame_52, marble_frame_28 ; MILADY MADNESS: the rolling rival\n'))
s=rd('src/bank0/video/score_and_palette.s');i=s.index('course_palettes:');h,t=s[:i],s[i:]
EN={'Practice':None,'Beginner':('30, $0F, $25','30, $0F, $25'),'Intermediate':('30, $0F, $25','39, $0F, $29'),'Aerial':('30, $0F, $25','30, $0F, $25'),'Silly':('30, $0F, $25','30, $0F, $28'),'Ultimate':('30, $0F, $25','39, $0F, $29')}
for nm,q in EN.items():
    if not q:continue
    k=t.index('    ; '+nm+'\n');L=t[k:].split('\n')
    for r in(0,1):L[5+r]=re.sub(r'pal4 (\S+), .*',lambda m:f'pal4 {m[1]}, ${q[r]}',L[5+r])
    t=t[:k]+'\n'.join(L)
wr('src/bank0/video/score_and_palette.s',h+t)
print('enemies ok')
sub('src/bank2/drawings.s',('''    metasprite_tile $84, $08, $00, $00
    metasprite_tile $85, $08, $08, $00
    metasprite_tile $85, $00, $00, $C0
    metasprite_tile $85, $00, $08, $80
''','''    ; the rival is not mirrored: it has a face
    metasprite_tile $84, $08, $00, $00
    metasprite_tile $85, $08, $08, $00
    metasprite_tile $86, $00, $00, $00
    metasprite_tile $87, $00, $08, $00
'''))
# --- music (made by work/mm/songs.py)
p='src/bank3/ppu_blocks.s'
for n in(4,7,9,20,21,22):
    s=rd(p);m=re.search(rf'\nppu_block_{n:02d}:\n(?:    [^\n]*\n)+',s)
    if m:wr(p,s[:m.start()+1]+s[m.end():])
wr('src/bank3/music_sequences.s',rd('src/mm/songs.s'))
s=rd('include/constants.inc');s=s.replace('    SEQ_TREMOLO\n','    SEQ_BIT\n').replace('    SEQ_MOD_OFF\n','    SEQ_BIT_END\n');wr('include/constants.inc',s)
s=rd('include/music_macros.inc').replace('SEQ_TREMOLO','SEQ_BIT').replace('SEQ_MOD_OFF','SEQ_BIT_END');wr('include/music_macros.inc',s)
p='src/bank3/audio_engine.s'
cut(p,'audio_start_tremolo:','audio_disable_level_modulation:','''audio_start_tremolo: ; MILADY MADNESS: plays a small piece inside a bar, then goes on (was tremolo, never used)
    iny
    iny
    tya
    sec
    adc zp_audio_stream
    sta ram_bend_delay,x
    lda zp_audio_stream + 1
    adc #$00
    sta ram_bend_clock,x
    dey
    lda (zp_audio_stream),y
    sta zp_audio_param
    iny
    lda (zp_audio_stream),y
    sta zp_audio_stream + 1
    lda zp_audio_param
    sta zp_audio_stream
    ldy #$00
    jmp audio_fetch_music_event

; MILADY MADNESS: end of a small piece.
''')
s=rd(p);i=s.index('audio_disable_level_modulation:');j=s.index('    jmp audio_fetch_music_event',i)
wr(p,s[:i]+'''audio_disable_level_modulation:
    lda ram_bend_delay,x
    sta zp_audio_stream
    lda ram_bend_clock,x
    sta zp_audio_stream + 1
    ldy #$00
'''+s[j:])
sub(p,('song_dividers:  .byte 1, 2, 3, 3, 3, 3, 3, 3, 2, 2, 2','song_dividers:  .byte 1, 1, 1, 1, 3, 1, 1, 3, 1, 1, 2'))
s=rd('src/bank3/audio_tables.s')
for k,nm in {0:'practice',1:'beginner',2:'intermediate',3:'aerial',4:'silly',5:'ultimate',6:'results',9:'timeout'}.items():
    s,q=re.subn(rf'\.word song_{nm}_pulse1, song_{nm}_pulse2, song_{nm}_tri, song_{nm}_noise','.word '+', '.join(f'mm_song{k}_{v}' for v in range(4)),s);assert q==1,nm
s,q=re.subn(r'\.word 0, 0, 0, 0 +; slot 8 \(unused\)','.word mm_song8_0, mm_song8_1, mm_song8_2, mm_song8_3 ; the title',s);assert q==1
wr('src/bank3/audio_tables.s',s)
print('music ok')
# --- title: two guests walk in and pose on the beat (pictures: work/mm/walkers.py)
p='src/mm/bank4.s'
sub(p,('export_mm_title:      jmp mm_title\n','export_mm_title:      jmp mm_title\nexport_mm_title_ppu:  jmp mm_title_ppu\nexport_mm_walk:       jmp mm_walk\n'),
('    mm_copy mm_title_palette - $F0, $3F00, $10\n    rts\n','''    mm_copy mm_title_palette - $F0, $3F00, $10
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
'''))
p='src/bank0/menus/title_menus.s'
s=rd(p);i=s.index('player_select_frame:');a='    jsr restore_scroll_and_mask\n    jsr poll_joypads\n';j=s.index(a,i)
s=s[:j]+'''    lda #<export_mm_title_ppu
    ldy #BANK_MM
    jsr bank_call
    jsr restore_scroll_and_mask
    lda #<export_mm_walk
    ldy #BANK_MM
    jsr bank_call
    jsr poll_joypads
'''+s[j+len(a):]
i=s.index('show_title_screen:');j=s.index('    lda #$14\n    sta zp_menu_delay\n',i);k=len('    lda #$14\n    sta zp_menu_delay\n')
s=s[:j]+'''    jsr hide_all_sprites
    ldy #SONG_TITLE
    sty ram_race_music_gate
    jsr call_audio_init
    lda #$50
    sta zp_menu_delay
'''+s[j+k:]
a='.ifdef VERSION_EU\n    jsr call_audio_tick\n.endif\n';assert s.count(a)==1;s=s.replace(a,'    jsr call_audio_tick\n')
wr(p,s)
s=rd('include/constants.inc');a='    SONG_TIMEOUT        = 9\n';assert s.count(a)==1;wr('include/constants.inc',s.replace(a,'    SONG_TITLE          = 8\n'+a))
s=rd('src/bank2/screens.s')   # room under the 1984 line
for o,n in (('$2367, screen_resource_08','$2347, screen_resource_08'),('$230B, screen_resource_06','$22EB, screen_resource_06'),('$230B, screen_resource_07','$22EB, screen_resource_07')):
    assert s.count(o)==1;s=s.replace(o,n)
wr('src/bank2/screens.s',s)
print('title ok')
