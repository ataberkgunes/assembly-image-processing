bits 64

section .text

global invert_pixels_asm

invert_pixels_asm:
    test rdx, rdx
    jz .done

.loop:
    not byte [rcx]
    inc rcx
    dec rdx
    jnz .loop

.done:
    ret