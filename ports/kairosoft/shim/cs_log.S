    .text
    .global cslog
cslog:
    stp x29, x30, [sp, #-48]!
    stp x0, x1, [sp, #16]
    stp x2, x3, [sp, #32]
    mov x0, #2
    adr x1, tag
    mov x2, #2
    mov x8, #64
    svc #0
    ldr w2, [sp, #24]
    str w2, [sp, #8]
    mov x0, #2
    add x1, sp, #8
    mov x2, #4
    mov x8, #64
    svc #0
    mov x0, #2
    adr x1, nl
    mov x2, #1
    mov x8, #64
    svc #0
    ldp x0, x1, [sp, #16]
    ldp x2, x3, [sp, #32]
    ldp x29, x30, [sp], #48
    stp x24, x23, [sp, #-64]!
    b 0
tag:
    .ascii "CS"
nl:
    .byte 10
