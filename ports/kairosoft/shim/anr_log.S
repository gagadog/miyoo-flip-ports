    .text
    .global w0
    .global w1
    .global w2
    .global w3
    .global w4
w0:
    mov x9, #0
    adrp x10, 0
    add x10, x10, 0
    b common
w1:
    mov x9, #1
    adrp x10, 0
    add x10, x10, 0
    b common
w2:
    mov x9, #2
    adrp x10, 0
    add x10, x10, 0
    b common
w3:
    mov x9, #3
    adrp x10, 0
    add x10, x10, 0
    b common
w4:
    mov x9, #4
    adrp x10, 0
    add x10, x10, 0
    b common
common:
    stp x29, x30, [sp, #-208]!
    stp x19, x20, [sp, #16]
    stp x21, x22, [sp, #32]
    stp x23, x24, [sp, #48]
    stp x25, x26, [sp, #64]
    stp x27, x28, [sp, #80]
    mov x19, x0
    mov x20, x1
    mov x21, x30
    mov x22, x9
    mov x23, x10
    stp x21, x20, [sp, #96]
    mov x0, #2
    adr x1, markers
    lsl x2, x22, #3
    add x1, x1, x2
    mov x2, #3
    mov x8, #64
    svc #0
    mov x0, #2
    add x1, sp, #96
    mov x2, #16
    mov x8, #64
    svc #0
    cbz x22, 9f
    cbz x20, 9f
    ldr w24, [x20, #0x10]
    cmp w24, #20
    b.le 1f
    mov w24, #20
1:
    mov x0, #2
    add x1, x20, #0x14
    lsl x2, x24, #1
    mov x8, #64
    svc #0
9:
    add x26, sp, #128
    mov x25, x29
    mov x27, #0
2:
    cbz x25, 3f
    ldr x10, [x25, #8]
    str x10, [x26, x27, lsl #3]
    ldr x25, [x25]
    add x27, x27, #1
    cmp x27, #8
    b.lo 2b
3:
    mov x0, #2
    add x1, sp, #128
    mov x2, #64
    mov x8, #64
    svc #0
    mov x0, x19
    mov x9, x22
    mov x10, x23
    ldp x27, x28, [sp, #80]
    ldp x25, x26, [sp, #64]
    ldp x23, x24, [sp, #48]
    ldp x21, x22, [sp, #32]
    ldp x19, x20, [sp, #16]
    ldp x29, x30, [sp], #208
    cmp w9, #1
    b.eq k1
    cmp w9, #2
    b.eq k1
    cmp w9, #4
    b.eq k1
    stp x20, x19, [sp, #-32]!
    br x10
k1:
    str x21, [sp, #-48]!
    br x10
markers:
    .ascii "AN0"
    .byte 0, 0, 0, 0, 0
    .ascii "AN1"
    .byte 0, 0, 0, 0, 0
    .ascii "AO2"
    .byte 0, 0, 0, 0, 0
    .ascii "AO3"
    .byte 0, 0, 0, 0, 0
    .ascii "AO4"
    .byte 0, 0, 0, 0, 0
