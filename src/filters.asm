bits 64

section .text

global invert_pixels_asm

invert_pixels_asm:

    ; Create a 128-bit mask containing all ones
    pcmpeqb xmm0, xmm0

.simd_loop:

    ; Check if at least 16 pixels remain
    cmp rdx, 16
    jb .scalar_loop

    ; Load 16 pixels
    movdqu xmm1, [rcx]

    ; Invert all 16 pixels
    pxor xmm1, xmm0

    ; Store processed pixels
    movdqu [rcx], xmm1

    add rcx, 16
    sub rdx, 16

    jmp .simd_loop

.scalar_loop:

    ; Process remaining pixels
    test rdx, rdx
    jz .done

    not byte [rcx]

    inc rcx
    dec rdx

    jmp .scalar_loop

.done:

    ret