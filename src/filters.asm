bits 64

section .text

global invert_pixels_asm
global increase_brightness_asm
global decrease_brightness_asm

; ========================================
; Negative Filter
; ========================================

invert_pixels_asm:

    pcmpeqb xmm0, xmm0

.simd_loop:

    cmp rdx, 16
    jb .scalar_loop

    movdqu xmm1, [rcx]
    pxor xmm1, xmm0
    movdqu [rcx], xmm1

    add rcx, 16
    sub rdx, 16

    jmp .simd_loop

.scalar_loop:

    test rdx, rdx
    jz .done

    not byte [rcx]

    inc rcx
    dec rdx

    jmp .scalar_loop

.done:

    ret


; ========================================
; Increase Brightness
; ========================================

increase_brightness_asm:

    ; Broadcast brightness amount to 16 bytes
    movzx eax, r8b
    imul eax, eax, 0x01010101
    movd xmm0, eax
    pshufd xmm0, xmm0, 0

.simd_loop:

    cmp rdx, 16
    jb .scalar_loop

    movdqu xmm1, [rcx]

    ; Unsigned saturated addition
    paddusb xmm1, xmm0

    movdqu [rcx], xmm1

    add rcx, 16
    sub rdx, 16

    jmp .simd_loop

.scalar_loop:

    test rdx, rdx
    jz .done

    add byte [rcx], r8b
    jnc .next

    mov byte [rcx], 255

.next:

    inc rcx
    dec rdx

    jmp .scalar_loop

.done:

    ret


; ========================================
; Decrease Brightness
; ========================================

decrease_brightness_asm:

    ; Broadcast brightness amount to 16 bytes
    movzx eax, r8b
    imul eax, eax, 0x01010101
    movd xmm0, eax
    pshufd xmm0, xmm0, 0

.simd_loop:

    cmp rdx, 16
    jb .scalar_loop

    movdqu xmm1, [rcx]

    ; Unsigned saturated subtraction
    psubusb xmm1, xmm0

    movdqu [rcx], xmm1

    add rcx, 16
    sub rdx, 16

    jmp .simd_loop

.scalar_loop:

    test rdx, rdx
    jz .done

    sub byte [rcx], r8b
    jnc .next

    mov byte [rcx], 0

.next:

    inc rcx
    dec rdx

    jmp .scalar_loop

.done:

    ret